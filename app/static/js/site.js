(() => {
    if (localStorage.getItem('effects') === 'off') return;
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const add = (tag, cls) => {
        const el = document.body.appendChild(document.createElement(tag));
        el.className = cls;
        return el;
    };

    // scroll progress bar
    const bar = add('div', 'scroll-bar');
    addEventListener('scroll', () => {
        const max = document.documentElement.scrollHeight - innerHeight;
        bar.style.width = (max > 0 ? scrollY / max * 100 : 0) + '%';
    }, { passive: true });

    // cards: fade in on scroll, tilt under cursor
    const cards = document.querySelectorAll('.feature-card, .security-item, .stat-card, .step-card, ' +
        '.dashboard-card, .detail-card, .info-card, .auth-card, .vault-card, .identity-card');
    const io = new IntersectionObserver(list => list.forEach(x => {
        if (!x.isIntersecting) return;
        x.target.classList.add('show');
        io.unobserve(x.target);
    }), { threshold: 0.05 });
    const mouse = matchMedia('(hover: hover)').matches;
    cards.forEach(el => {
        if (!el.matches('.vault-card')) { el.classList.add('reveal'); io.observe(el); }
        if (!mouse || el.matches('.auth-card') || el.offsetWidth > 450) return;   // keep forms still
        el.addEventListener('mousemove', e => {
            const r = el.getBoundingClientRect();
            const rx = (0.5 - (e.clientY - r.top) / r.height) * 8;
            const ry = ((e.clientX - r.left) / r.width - 0.5) * 8;
            el.style.transform = `perspective(800px) rotateX(${rx}deg) rotateY(${ry}deg)`;
        });
        el.addEventListener('mouseleave', () => el.style.transform = '');
    });

    // cursor glow
    if (mouse) {
        const glow = add('div', 'cursor-glow');
        addEventListener('mousemove', e => {
            glow.style.left = e.clientX + 'px';
            glow.style.top = e.clientY + 'px';
        });
    }

    // network particles over whole window
    const c = add('canvas', 'net');
    const g = c.getContext('2d');
    const resize = () => { c.width = innerWidth; c.height = innerHeight; };
    addEventListener('resize', resize);
    resize();
    const dots = Array.from({ length: innerWidth < 768 ? 25 : 60 }, () => ({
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