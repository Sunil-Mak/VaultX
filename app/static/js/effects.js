if (matchMedia('(hover: hover) and (prefers-reduced-motion: no-preference)').matches) {
    // cursor position relative to element
    const pos = (e, el) => {
        const r = el.getBoundingClientRect();
        return { x: e.clientX - r.left, y: e.clientY - r.top, w: r.width, h: r.height };
    };

    // 1. glow in hero
    const hero = document.querySelector('#home');
    const glow = document.createElement('div');
    glow.className = 'cursor-glow';
    hero.appendChild(glow);

    // 2. tilt vault
    const vault = document.querySelector('.hero-image');

    hero.addEventListener('mousemove', e => {
        const p = pos(e, hero);
        glow.style.left = p.x + 'px';
        glow.style.top = p.y + 'px';
        const rx = (0.5 - p.y / p.h) * 12;
        const ry = (p.x / p.w - 0.5) * 12;
        vault.style.transform = `perspective(900px) rotateX(${rx}deg) rotateY(${ry}deg)`;
    });
    hero.addEventListener('mouseleave', () => vault.style.transform = '');

    // 3. spotlight on feature cards
    document.querySelectorAll('.feature-card').forEach(card => {
        card.addEventListener('mousemove', e => {
            const p = pos(e, card);
            card.style.setProperty('--x', p.x + 'px');
            card.style.setProperty('--y', p.y + 'px');
        });
    });
}