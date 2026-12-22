(() => {
  const b = document.getElementById('totop'); if (!b) return;
  const upd = () => b.classList.toggle('on', window.scrollY > 600);
  addEventListener('scroll', upd, {passive: true}); upd();
  b.addEventListener('click', () => {
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    window.scrollTo({top: 0, behavior: reduce ? 'auto' : 'smooth'});
    document.querySelector('.hero h1')?.setAttribute('tabindex', '-1');
    document.querySelector('.hero h1')?.focus({preventScroll: true});
  });
})();
