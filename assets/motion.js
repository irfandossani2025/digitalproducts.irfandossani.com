(() => {
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  const hero = document.querySelector('[data-motion-hero]');
  const replay = hero?.querySelector('[data-motion-replay]');
  let finish, observer;
  function runHero() {
    if (!hero || preference.matches) return;
    hero.removeAttribute('data-motion-active');
    clearTimeout(finish);
    requestAnimationFrame(() => requestAnimationFrame(() => {
      if (preference.matches) return;
      hero.setAttribute('data-motion-active','');
      finish = setTimeout(() => hero.removeAttribute('data-motion-active'), 1150);
    }));
  }
  function installScroll() {
    observer?.disconnect();
    if (preference.matches || !('IntersectionObserver' in window)) return;
    observer = new IntersectionObserver((entries, o) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        entry.target.setAttribute('data-scroll-motion','');
        o.unobserve(entry.target);
      }
    }, {threshold:.14});
    // Keep the full search grid stationary; animate only the curated entry points.
    document.querySelectorAll('body .section-head, .category-grid, .callout, body .story-tile')
      .forEach(el => { if (!el.hasAttribute('data-scroll-motion')) observer.observe(el); });
  }
  function update() {
    if (replay) replay.hidden = preference.matches;
    if (preference.matches) {
      hero?.removeAttribute('data-motion-active');
      clearTimeout(finish);
    }
    installScroll();
  }
  replay?.addEventListener('click',runHero);
  preference.addEventListener?.('change',update);
  update();
  runHero();
})();
