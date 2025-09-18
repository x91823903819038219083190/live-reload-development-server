# server.py
import os
import socket
import threading
import base64
import hashlib
import time
from http.server import HTTPServer, SimpleHTTPRequestHandler

# === Colors for terminal output ===
RED = "\033[91m"
GREEN = "\033[92m"
BLUE = "\033[94m"
YELLOW = "\033[93m"
RESET = "\033[0m"

HOST = "localhost"
HTTP_PORT = 8080
WS_PORT = 8765


def file_snapshots(base_dir="."):
    snaps = {}
    for root, dirs, files in os.walk(base_dir):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for f in files:
            if f.startswith("."):
                continue
            path = os.path.join(root, f)
            try:
                snaps[path] = os.path.getmtime(path)
            except OSError:
                pass
    return snaps


class LiveReloadHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def do_GET(self):
        if self.path.endswith(".html") or self.path == "/":
            path = self.translate_path(self.path)
            if os.path.isdir(path):
                path = os.path.join(path, "index.html")
            try:
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
                reload_snippet = f"""
                <script>
                (function(){{
                  function showToast(text, color="#333") {{
                    let el = document.createElement("div");
                    el.textContent = text;
                    el.style.position = "fixed";
                    el.style.bottom = "10px";
                    el.style.right = "10px";
                    el.style.padding = "6px 10px";
                    el.style.background = color;
                    el.style.color = "white";
                    el.style.fontSize = "14px";
                    el.style.borderRadius = "6px";
                    el.style.opacity = "0.9";
                    el.style.zIndex = "9999";
                    document.body.appendChild(el);
                    setTimeout(() => {{
                      el.style.transition = "opacity 0.5s";
                      el.style.opacity = "0";
                      setTimeout(() => el.remove(), 500);
                    }}, 1000);
                  }}
                  const ws = new WebSocket("ws://{HOST}:{WS_PORT}");
                  ws.onmessage = (event) => {{
                    try {{
                      const msg = JSON.parse(event.data);
                      if(msg.type === "reload") {{
                        showToast("Reloading…", "#444");
                        location.reload();
                      }} else if(msg.type === "css") {{
                        showToast("CSS updated", "#2c7");
                        const links = document.querySelectorAll('link[rel="stylesheet"]');
                        links.forEach(link => {{
                          if(link.href.includes(msg.file)) {{
                            const newLink = link.cloneNode();
                            newLink.href = link.href.split("?")[0] + "?v=" + Date.now();
                            newLink.onload = () => link.remove();
                            link.parentNode.insertBefore(newLink, link.nextSibling);
                          }}
                        }});
                      }}
                    }} catch(e){{ console.error("WS error", e); }}
                  }};
                }})();
                </script>
                """
                if "</body>" in content:
                    content = content.replace("</body>", reload_snippet + "</body>")
                else:
                    content += reload_snippet
                encoded = content.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)
                return
            except FileNotFoundError:
                print(f"{RED}404 Not Found:{RESET} {self.path}")
                self.send_error(404, "File not found")
                return
        return super().do_GET()


clients = []


def handle_ws(conn):
    try:
        data = conn.recv(1024).decode("utf-8")
        key = None
        for line in data.split("\r\n"):
            if line.lower().startswith("sec-websocket-key"):
                key = line.split(":")[1].strip()
                break
        if not key:
            conn.close()
            return
        magic = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
        accept = base64.b64encode(
            hashlib.sha1((key + magic).encode("utf-8")).digest()
        ).decode("utf-8")
        response = (
            "HTTP/1.1 101 Switching Protocols\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Accept: {accept}\r\n\r\n"
        )
        conn.send(response.encode("utf-8"))
        clients.append(conn)
        print(f"{YELLOW}New WebSocket client connected{RESET}")
        while True:
            if not conn.recv(1024):
                break
    except:
        pass
    finally:
        if conn in clients:
            clients.remove(conn)
        conn.close()
        print(f"{RED}WebSocket client disconnected{RESET}")


def ws_server():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind((HOST, WS_PORT))
    sock.listen(5)
    print(f"{BLUE}WebSocket listening on ws://{HOST}:{WS_PORT}{RESET}")
    while True:
        conn, _ = sock.accept()
        threading.Thread(target=handle_ws, args=(conn,), daemon=True).start()


def build_frame(msg: str) -> bytes:
    data = msg.encode("utf-8")
    length = len(data)
    if length <= 125:
        header = bytes([0x81, length])
    elif length <= 65535:
        header = bytes([0x81, 126]) + length.to_bytes(2, "big")
    else:
        header = bytes([0x81, 127]) + length.to_bytes(8, "big")
    return header + data


def send_message(msg: str):
    frame = build_frame(msg)
    for c in clients:
        try:
            c.send(frame)
        except:
            pass


def file_watcher():
    last_snap = file_snapshots(".")
    while True:
        time.sleep(1)
        new_snap = file_snapshots(".")
        for path, mtime in new_snap.items():
            if path not in last_snap or new_snap[path] != last_snap[path]:
                rel = os.path.relpath(path, ".")
                if rel.endswith(".css"):
                    print(f"{GREEN}CSS updated:{RESET} {rel}")
                    send_message(f'{{"type":"css","file":"{rel}"}}')
                elif rel.endswith(".html") or rel.endswith(".js"):
                    print(f"{BLUE}Reload needed:{RESET} {rel}")
                    send_message('{"type":"reload"}')
        last_snap = new_snap


if __name__ == "__main__":
    threading.Thread(target=ws_server, daemon=True).start()
    threading.Thread(target=file_watcher, daemon=True).start()
    server = HTTPServer((HOST, HTTP_PORT), LiveReloadHandler)
    print(f"{GREEN}Serving HTTP on http://{HOST}:{HTTP_PORT}{RESET}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print(f"\n{RED}Shutting down...{RESET}")
        server.server_close()
