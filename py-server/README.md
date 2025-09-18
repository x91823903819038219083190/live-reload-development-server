# Live Reload Development Server

> A lightweight Python server with hot-reload for HTML, CSS, and JS
A lightweight development server built with **Python** that serves static files over HTTP and provides **live reload** functionality via WebSockets.  

Whenever you edit files in the project folder:
- **CSS** changes are hot-swapped (no full page reload needed).
- **HTML** or **JavaScript** changes trigger an automatic reload in the browser.  

The repo also contains a simple documentation site (`index.html`, `style.css`, `main.js`) that explains the server step by step in a **README-style web page**.

---

## Features

- 📂 Serve static files with [`http.server`](https://docs.python.org/3/library/http.server.html)  
- 🔄 Injects a **live reload snippet** into HTML files  
- 🛰️ Simple **WebSocket handshake & broadcast** implementation  
- 👀 Watches the filesystem for changes (`.html`, `.js`, `.css`)  
- 🎨 Dark & light mode toggle in the docs site  
- 📑 Documentation site styled like Markdown for easy reading  

---

## Quick Start

Run the server (depending on your system you may need `python3` instead of `python`):

```bash
# On Windows
python server.py

# On macOS/Linux
python3 server.py
```

Then open [http://localhost:8080](http://localhost:8080) in your browser.  
Edit files in the project folder — the browser will reload automatically.

---

## Repository Structure

```
.
├── server.py       # Python live reload server
├── index.html      # Documentation site (step-by-step guide)
├── style.css       # Styles for the docs site
├── main.js         # JS for dark/light mode toggle
├── README.md       # This file
└── LICENSE.txt     # MIT License
```

---

## How it Works

1. **File Snapshots** – Tracks modification times of files.  
2. **Custom HTTP Handler** – Serves `.html` files and injects a reload script.  
3. **WebSocket Server** – Accepts browser connections to send reload/update signals.  
4. **File Watcher** – Detects changes in `.css`, `.html`, or `.js` and triggers reload.  
5. **Broadcast Updates** – Sends `reload` or `css` messages to connected clients.  
6. **Documentation Site** – Provides a step-by-step explanation with code snippets.  

---

## Notes & Improvements

- ⚠️ Incoming WebSocket frames are not parsed (only disconnect detection).  
- 🧩 `json.dumps()` could replace manual string building for safety.  
- 🗑️ Deleted files are not tracked.  
- ⚡ For large projects, use [`watchdog`](https://pypi.org/project/watchdog/) or inotify.  
- 🔒 Safe for localhost; be cautious if exposed publicly.  

---

## Attribution

All code in this repository (both `server.py` and the static site files) was **generated with ChatGPT (OpenAI)** and organized into this project structure for demonstration purposes.  

---

## Generated with AI

This project was created using **AI-assisted generation**.  
The explanations, documentation, and code were written and structured with the help of **ChatGPT (OpenAI)** to demonstrate how modern AI tools can speed up prototyping and learning.  

--- 

## License

This project is licensed under the **MIT License**. See the [LICENSE.txt](LICENSE.txt) file for details.
