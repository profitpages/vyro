/* Vyro product extras — loaded only on product pages (deferred).
   Estimated delivery date range, 3D model viewer + AR ("View in your room"), sample-request variant sync,
   and the "Complete the look" bundle (adds checked items in one request). */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  /* ---------- Estimated delivery: today + N business days ---------- */
  const addBusinessDays = (date, days) => {
    const d = new Date(date);
    let n = Number(days) || 0;
    while (n > 0) { d.setDate(d.getDate() + 1); if (d.getDay() !== 0 && d.getDay() !== 6) n -= 1; }
    return d;
  };
  $$('[data-delivery-estimate]').forEach((el) => {
    const locale = document.documentElement.lang || undefined;
    const fmt = new Intl.DateTimeFormat(locale, { weekday: 'short', month: 'short', day: 'numeric' });
    const now = new Date();
    const from = fmt.format(addBusinessDays(now, el.dataset.min));
    const to = fmt.format(addBusinessDays(now, el.dataset.max));
    el.textContent = (el.dataset.template || '[from] – [to]').replace('[from]', from).replace('[to]', to);
  });

  /* ---------- Sample request: keep the chosen option on the sample line ---------- */
  const sampleOption = $('[data-sample-option]');
  if (sampleOption) {
    document.addEventListener('change', (e) => {
      const picker = e.target.closest('[data-variant-picker]');
      if (!picker) return;
      sampleOption.value = $$('input:checked', picker).map((i) => i.value).join(' / ');
    });
  }

  /* ---------- 3D models + AR ---------- */
  const models = $$('[data-product-models]');
  const hasModelViewer = $('model-viewer');
  if ((models.length || hasModelViewer) && window.Shopify && Shopify.loadFeatures) {
    const setupXR = () => {
      if (!window.ShopifyXR) { document.addEventListener('shopify_xr_initialized', setupXR, { once: true }); return; }
      models.forEach((m) => { try { window.ShopifyXR.addModels(JSON.parse(m.textContent)); } catch (err) { /* ignore */ } m.remove(); });
      window.ShopifyXR.setupXRElements();
    };
    const features = [{ name: 'model-viewer-ui', version: '1.0', onLoad: (errors) => {
      if (errors) return;
      $$('model-viewer').forEach((mv) => { if (!mv.dataset.ui && window.Shopify.ModelViewerUI) { mv.dataset.ui = '1'; new window.Shopify.ModelViewerUI(mv); } });
    } }];
    if (models.length) features.push({ name: 'shopify-xr', version: '1.0', onLoad: (errors) => { if (!errors) setupXR(); } });
    Shopify.loadFeatures(features);
  }

  /* ---------- Complete the look bundle ---------- */
  class LookBundle extends HTMLElement {
    connectedCallback() {
      this.btn = $('[data-bundle-add]', this);
      this.total = $('[data-bundle-total]', this);
      this.count = $('[data-bundle-count]', this);
      this.err = $('[data-bundle-error]', this);
      this.addEventListener('change', (e) => { if (e.target.matches('[data-bundle-item]')) this.sync(); });
      this.btn?.addEventListener('click', () => this.add());
      this.sync();
    }
    checked() { return $$('[data-bundle-item]:checked', this); }
    sync() {
      const items = this.checked();
      const cents = items.reduce((sum, i) => sum + Number(i.dataset.price || 0), 0);
      if (this.total) this.total.textContent = window.VyroFormatMoney ? window.VyroFormatMoney(cents) : (cents / 100).toFixed(2);
      if (this.count) this.count.textContent = String(items.length);
      if (this.btn) this.btn.disabled = items.length === 0;
      $$('[data-bundle-card]', this).forEach((c) => c.classList.toggle('is-off', !$('[data-bundle-item]', c)?.checked));
    }
    async add() {
      const items = this.checked().map((i) => ({ id: Number(i.value), quantity: 1 }));
      if (!items.length || !window.VyroCart) return;
      this.btn.classList.add('is-loading');
      if (this.err) this.err.hidden = true;
      try { await window.VyroCart.addItems(items); window.VyroCart.afterAdd(); this.btn.classList.add('is-added'); setTimeout(() => this.btn.classList.remove('is-added'), 1800); }
      catch (ex) { if (this.err) { this.err.textContent = ex.message; this.err.hidden = false; } }
      finally { this.btn.classList.remove('is-loading'); }
    }
  }
  if (!customElements.get('look-bundle')) customElements.define('look-bundle', LookBundle);
})();
