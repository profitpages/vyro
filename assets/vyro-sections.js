/* Vyro sections: mode picker, scroll story, feature hotspots, before/after, colour showcase, feature tabs,
   compatibility checker, build your setup, video spotlight. No dependencies; each is a custom element so the
   theme editor's section re-renders re-initialise them. */
(() => {
  const define = (name, cls) => { if (!customElements.get(name)) customElements.define(name, cls); };
  const reduceMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches || document.body.classList.contains('no-motion');

  /* Radio-group helper: arrow keys / Home / End move the choice; returns a select(i, focus) function. */
  function radioGroup(items, onSelect, attr = 'aria-checked') {
    const select = (i, focus) => {
      items.forEach((el, k) => {
        el.setAttribute(attr, String(k === i));
        el.tabIndex = k === i ? 0 : -1;
      });
      if (focus) items[i].focus();
      onSelect(i);
    };
    items.forEach((el, i) => {
      el.addEventListener('click', () => select(i, false));
      el.addEventListener('keydown', (e) => {
        const step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
        if (step) { e.preventDefault(); select((i + step + items.length) % items.length, true); }
        else if (e.key === 'Home' || e.key === 'End') { e.preventDefault(); select(e.key === 'Home' ? 0 : items.length - 1, true); }
      });
    });
    return select;
  }

  /* Mode picker: cards swap an optional picture. */
  define('mode-picker', class extends HTMLElement {
    connectedCallback() {
      const cards = [...this.querySelectorAll('[data-mode]')];
      const frames = [...this.querySelectorAll('[data-mode-frame]')];
      radioGroup(cards, (i) => {
        const want = String(cards[i].dataset.mode);
        if (frames.some((f) => f.dataset.modeFrame === want)) frames.forEach((f) => { f.hidden = f.dataset.modeFrame !== want; });
      });
    }
  });

  /* Scroll story: the chapter nearest the middle of the screen picks the picture. Measured on scroll rather than
     with an IntersectionObserver rootMargin, which browsers ignore inside cross-origin frames (the theme editor). */
  define('scroll-story', class extends HTMLElement {
    connectedCallback() {
      this.panels = [...this.querySelectorAll('[data-story-panel]')];
      this.pics = [...this.querySelectorAll('[data-story-pic]')];
      if (this.panels.length < 2) return;
      this.ticking = false;
      this.onScroll = () => {
        if (this.ticking) return;
        this.ticking = true;
        requestAnimationFrame(() => { this.ticking = false; this.pick(); });
      };
      window.addEventListener('scroll', this.onScroll, { passive: true });
      window.addEventListener('resize', this.onScroll);
      this.pick();
    }
    disconnectedCallback() {
      window.removeEventListener('scroll', this.onScroll);
      window.removeEventListener('resize', this.onScroll);
    }
    pick() {
      const mid = window.innerHeight / 2;
      let best = this.panels[0], dist = Infinity;
      this.panels.forEach((p) => {
        const r = p.getBoundingClientRect();
        const d = Math.abs(r.top + r.height / 2 - mid);
        if (d < dist) { dist = d; best = p; }
      });
      this.show(best.dataset.storyPanel);
    }
    show(i) {
      this.panels.forEach((p) => p.classList.toggle('is-active', p.dataset.storyPanel === i));
      this.pics.forEach((p) => p.classList.toggle('is-active', p.dataset.storyPic === i));
    }
  });

  /* Feature hotspots: one card open at a time; Escape or a click elsewhere closes it. */
  define('feature-hotspots', class extends HTMLElement {
    connectedCallback() {
      this.dots = [...this.querySelectorAll('[data-spot]')];
      this.dots.forEach((dot) => dot.addEventListener('click', (e) => {
        e.stopPropagation();
        const open = dot.getAttribute('aria-expanded') !== 'true';
        this.closeAll();
        if (open) { dot.setAttribute('aria-expanded', 'true'); document.getElementById(dot.getAttribute('aria-controls')).hidden = false; }
      }));
      this.onDoc = () => this.closeAll();
      this.onKey = (e) => { if (e.key === 'Escape') this.closeAll(); };
      document.addEventListener('click', this.onDoc);
      document.addEventListener('keydown', this.onKey);
    }
    disconnectedCallback() {
      document.removeEventListener('click', this.onDoc);
      document.removeEventListener('keydown', this.onKey);
    }
    closeAll() {
      this.dots.forEach((d) => { d.setAttribute('aria-expanded', 'false'); const c = document.getElementById(d.getAttribute('aria-controls')); if (c) c.hidden = true; });
    }
  });

  /* Before / after: the range input drives --pos. */
  define('image-compare', class extends HTMLElement {
    connectedCallback() {
      const range = this.querySelector('[data-compare-range]');
      if (!range) return;
      const set = () => this.style.setProperty('--pos', `${range.value}%`);
      range.addEventListener('input', set);
      set();
    }
  });

  /* Colour showcase: swatches swap the picture and the finish name. */
  define('colour-showcase', class extends HTMLElement {
    connectedCallback() {
      const swatches = [...this.querySelectorAll('[data-finish]')];
      const pics = [...this.querySelectorAll('[data-finish-pic]')];
      const label = this.querySelector('[data-finish-label]');
      radioGroup(swatches, (i) => {
        pics.forEach((p) => { p.hidden = p.dataset.finishPic !== String(i); });
        if (label) label.textContent = swatches[i].dataset.finishName || '';
      });
    }
  });

  /* Feature tabs: WAI-ARIA tabs. */
  define('feature-tabs', class extends HTMLElement {
    connectedCallback() {
      const tabs = [...this.querySelectorAll('[role="tab"]')];
      const panels = [...this.querySelectorAll('[data-tab-panel]')];
      radioGroup(tabs, (i) => panels.forEach((p, k) => { p.toggleAttribute('data-hidden', k !== i); }), 'aria-selected');
    }
  });

  /* Compatibility checker: the select shows one result card. */
  define('compat-checker', class extends HTMLElement {
    connectedCallback() {
      const select = this.querySelector('[data-compat-select]');
      const results = [...this.querySelectorAll('[data-compat-result]')];
      select?.addEventListener('change', () => results.forEach((r) => { r.hidden = r.dataset.compatResult !== select.value; }));
    }
  });

  /* Build your setup: running total of the ticked products (real prices from the page). */
  define('setup-builder', class extends HTMLElement {
    connectedCallback() {
      this.checks = [...this.querySelectorAll('input[type="checkbox"][data-setup-price]')];
      this.total = this.querySelector('[data-setup-total]');
      this.add = this.querySelector('[data-setup-add]');
      this.checks.forEach((c) => c.addEventListener('change', () => this.update()));
      this.update();
    }
    update() {
      const cents = this.checks.filter((c) => c.checked).reduce((sum, c) => sum + Number(c.dataset.setupPrice || 0), 0);
      if (this.total) {
        const fmt = window.VyroFormatMoney;
        this.total.textContent = fmt ? fmt(cents, this.total.dataset.moneyFormat) : (cents / 100).toFixed(2);
      }
      if (this.add) this.add.disabled = !this.checks.some((c) => c.checked);
    }
  });

  /* Video spotlight: plays muted on its own only when motion is allowed; the pill always toggles it. */
  define('video-spotlight', class extends HTMLElement {
    connectedCallback() {
      this.video = this.querySelector('video');
      this.btn = this.querySelector('[data-video-toggle]');
      if (!this.video || !this.btn) return;
      this.video.muted = true;
      this.btn.addEventListener('click', () => (this.video.paused ? this.play() : this.pause()));
      if (!reduceMotion() && 'IntersectionObserver' in window) {
        this.io = new IntersectionObserver(([e]) => { if (e.isIntersecting) this.play(); else this.video.pause(); }, { threshold: .25 });
        this.io.observe(this);
      }
    }
    disconnectedCallback() { this.io?.disconnect(); }
    play() {
      const p = this.video.play();
      if (p && p.catch) p.catch(() => {});
      this.sync(true);
    }
    pause() { this.video.pause(); this.io?.disconnect(); this.sync(false); }
    sync(playing) {
      this.btn.setAttribute('aria-pressed', String(playing));
      this.btn.setAttribute('aria-label', playing ? this.btn.dataset.labelPause : this.btn.dataset.labelPlay);
    }
  });
})();

/* Vyro testimonials (split layout): one quote at a time. Arrows, swipe and the arrow keys move the track;
   "next" on the last quote goes back to the first. */
(() => {
  if (customElements.get('testi-slider')) return;
  class TestiSlider extends HTMLElement {
    connectedCallback() {
      if (this.dataset.ready) return;
      this.dataset.ready = '1';
      const root = this.closest('.testi__split');
      const smooth = () => (window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth');
      const step = (dir) => {
        const w = this.clientWidth;
        if (dir > 0 && this.scrollLeft + w >= this.scrollWidth - 4) return this.scrollTo({ left: 0, behavior: smooth() });
        if (dir < 0 && this.scrollLeft <= 4) return this.scrollTo({ left: this.scrollWidth, behavior: smooth() });
        this.scrollBy({ left: dir * w, behavior: smooth() });
      };
      root?.querySelector('[data-testi-prev]')?.addEventListener('click', () => step(-1));
      root?.querySelector('[data-testi-next]')?.addEventListener('click', () => step(1));
      this.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowLeft') { e.preventDefault(); step(-1); }
        if (e.key === 'ArrowRight') { e.preventDefault(); step(1); }
      });
    }
  }
  customElements.define('testi-slider', TestiSlider);
})();
