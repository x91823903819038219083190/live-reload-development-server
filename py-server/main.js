(function(){
  // smooth scroll for TOC
  document.querySelectorAll('nav.toc a').forEach(a=>{
    a.addEventListener('click', (e)=>{
      e.preventDefault();
      const id = a.getAttribute('href').slice(1);
      const el = document.getElementById(id);
      if(el) el.scrollIntoView({behavior:'smooth', block:'start'});
    });
  });

  const themeBtn = document.getElementById('theme-icon-btn');
  const themeIcon = document.getElementById('theme-icon');

  function setIconForTheme(theme){
    if(theme === 'dark'){
      themeIcon.innerHTML = `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z" fill="currentColor"/></svg>`;
    } else {
      themeIcon.innerHTML = `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M6.76 4.84l-1.8-1.79L3.17 4.84l1.79 1.79 1.8-1.79zM1 13h3v-2H1v2zm10 9h2v-3h-2v3zM18.24 19.16l1.79 1.79 1.79-1.79-1.79-1.79-1.79 1.79zM20 11v2h3v-2h-3zM4.22 19.78L6 18l-1.79-1.79-1.99 1.99 1 1.58zM12 6a6 6 0 100 12A6 6 0 0012 6z" fill="currentColor"/></svg>`;
    }
  }

  function toggleTheme(){
    const body = document.body;
    const current = body.getAttribute('data-theme');
    const next = current === 'dark' ? 'light' : 'dark';
    body.setAttribute('data-theme', next);
    setIconForTheme(next);
  }

  if(themeBtn) themeBtn.addEventListener('click', toggleTheme);
  setIconForTheme(document.body.getAttribute('data-theme') || 'dark');
})();
