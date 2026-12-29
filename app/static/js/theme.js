(() => {
    const root = document.documentElement;
    let saved;
    try { saved = localStorage.getItem('theme'); } catch {}
    root.dataset.theme = saved || 'dark';   // set early, no flash

    document.addEventListener('DOMContentLoaded', () => {
        const icon = document.querySelector('.icon-btn .fa-moon');
        if (!icon) return;
        const btn = icon.closest('button');
        const paint = () => {
            const light = root.dataset.theme === 'light';
            icon.classList.toggle('fa-sun', light);
            icon.classList.toggle('fa-moon', !light);
            btn.title = light ? 'Switch to dark' : 'Switch to light';
        };
        btn.addEventListener('click', () => {
            root.dataset.theme = root.dataset.theme === 'light' ? 'dark' : 'light';
            try { localStorage.setItem('theme', root.dataset.theme); } catch {}
            paint();
        });
        paint();
    });
})();