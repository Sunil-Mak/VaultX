(() => {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    // 1. scroll progress bar
    const bar = document.body.appendChild(document.createElement('div'));
    bar.className = 'scroll-bar';
    addEventListener('scroll', () => {
        const max = document.documentElement.scrollHeight - innerHeight;
        bar.style.width = (max > 0 ? scrollY / max * 100 : 0) + '%';
    }, { passive: true });

    // 2. reveal on scroll, one after another
    const io = new IntersectionObserver(list => list.forEach(x => {
        if (!x.isIntersecting) return;
        x.target.classList.add('show');
        io.unobserve(x.target);
    }), { threshold: 0.15 });
    document.querySelectorAll('.feature-card, .security-item, .stat-card, .step-card, .cta-container')
        .forEach((el, i) => {
            el.classList.add('reveal');
            el.style.transitionDelay = (i % 4) * 0.12 + 's';
            io.observe(el);
        });

    // 3. network particles in hero
    const hero = document.querySelector('#home');
    const c = hero.appendChild(document.createElement('canvas'));
    c.className = 'net';
    const g = c.getContext('2d');
    const resize = () => { c.width = hero.clientWidth; c.height = hero.clientHeight; };
    addEventListener('resize', resize);
    resize();
    const dots = Array.from({ length: innerWidth < 768 ? 30 : 70 }, () => ({
        x: Math.random() * c.width, y: Math.random() * c.height,
        dx: Math.random() * 0.6 - 0.3, dy: Math.random() * 0.6 - 0.3
    }));
    (function draw() {
        g.clearRect(0, 0, c.width, c.height);
        dots.forEach((a, i) => {
            a.x += a.dx; a.y += a.dy;
            if (a.x < 0 || a.x > c.width) a.dx *= -1;
            if (a.y < 0 || a.y > c.height) a.dy *= -1;
            g.fillStyle = 'rgba(56,189,248,.6)';
            g.fillRect(a.x, a.y, 2, 2);
            dots.slice(i + 1).forEach(b => {
                const d = Math.hypot(a.x - b.x, a.y - b.y);
                if (d > 130) return;
                g.strokeStyle = `rgba(56,189,248,${0.25 * (1 - d / 130)})`;
                g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); g.stroke();
            });
        });
        requestAnimationFrame(draw);
    })();
})();