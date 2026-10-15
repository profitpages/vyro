"""Vyro step 4 (idempotent): extend inherited sections for the Canva Vyro pages.
- shop-the-look: optional hotspots, a volt "Shop the look — <real total>" button that adds every product (items[]),
  and the Vyro stylesheet.
- featured-product: up to three numbered callout labels over the photo ("01 / Responsive cushioning").
- collection-tabs: "Bento" layout (first card large) and pill tabs.
- testimonials: "Split" layout — heading, line and arrows on the left; one quote card at a time on the right.
- social-gallery: heading alignment + an outlined button instead of the text link.
- trust-bar: "Cards" style (rounded carbon cards, icon beside the title) for the product page.
New labels are plain English; key them afterwards with store-builder's scripts/theme-schema-i18n.mjs."""
import os, re, json
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def edit(path, fn):
    t = open(path, encoding='utf-8').read()
    t2 = fn(t)
    if t2 != t:
        open(path, 'w', encoding='utf-8', newline='\n').write(t2)
        print('patched', path)


def schema(t, fn):
    m = re.search(r'({%-?\s*schema\s*-?%})(.*?)({%-?\s*endschema\s*-?%})', t, re.S)
    j = json.loads(m.group(2))
    fn(j)
    return t[:m.start(2)] + '\n' + json.dumps(j, indent=2, ensure_ascii=False) + '\n' + t[m.end(2):]


def add_settings(j, after_id, new):
    ids = {s.get('id') for s in j['settings']}
    at = next((i for i, s in enumerate(j['settings']) if s.get('id') == after_id), len(j['settings']) - 1) + 1
    for s in reversed(new):
        if s.get('id') not in ids:
            j['settings'].insert(at, s)


def once(t, marker, old, new):
    if marker in t:
        return t
    assert old in t, f'anchor not found: {old[:60]}'
    return t.replace(old, new, 1)


# ---------- shop-the-look ----------
def stl(t):
    t = once(t, 'section-vyro-plus.css', "{{ 'section-features.css' | asset_url | stylesheet_tag }}\n",
             "{{ 'section-features.css' | asset_url | stylesheet_tag }}\n{{ 'section-vyro-plus.css' | asset_url | stylesheet_tag }}\n")
    t = once(t, 'look_total', "  assign arts = 'chair,table,lamp,vase,rug,cushion' | split: ','\n",
             "  assign arts = 'chair,table,lamp,vase,rug,cushion' | split: ','\n"
             "  assign look_total = 0\n  assign look_ready = 0\n  for block in section.blocks\n"
             "    assign lp = block.settings.product\n    if lp != blank and lp.available\n"
             "      assign look_total = look_total | plus: lp.selected_or_first_available_variant.price\n"
             "      assign look_ready = look_ready | plus: 1\n    endif\n  endfor\n")
    t = once(t, 'look--no-spots', "{% unless s.show_list %} look--no-list{% endunless %}",
             "{% unless s.show_list %} look--no-list{% endunless %}{% unless s.show_spots %} look--no-spots{% endunless %}")
    t = once(t, 'look__addall', "        {%- render 'button', label: s.button_label, url: s.button_link, style: 'outline' -%}\n",
             "        {%- if s.add_all and look_ready > 1 -%}\n"
             "          {%- assign look_form = 'lookall-' | append: section.id -%}\n"
             "          <form id=\"{{ look_form }}\" action=\"{{ routes.cart_add_url }}\" method=\"post\" class=\"look__addall\" data-product-form>\n"
             "            {%- assign n = 0 -%}\n"
             "            {%- for block in section.blocks -%}\n"
             "              {%- assign lp = block.settings.product -%}\n"
             "              {%- if lp != blank and lp.available -%}\n"
             "                <input type=\"hidden\" name=\"items[{{ n }}][id]\" value=\"{{ lp.selected_or_first_available_variant.id }}\">\n"
             "                <input type=\"hidden\" name=\"items[{{ n }}][quantity]\" value=\"1\">\n"
             "                {%- assign n = n | plus: 1 -%}\n"
             "              {%- endif -%}\n"
             "            {%- endfor -%}\n"
             "            <button class=\"btn look__addall-btn\" type=\"submit\" name=\"add\"><span>{{ s.add_all_label | escape }}{% if s.add_all_total %} — {{ look_total | money }}{% endif %}</span></button>\n"
             "            <p class=\"look__error\" role=\"alert\" data-form-error hidden></p>\n"
             "          </form>\n"
             "        {%- endif -%}\n"
             "        {%- render 'button', label: s.button_label, url: s.button_link, style: 'outline' -%}\n")
    def sch(j):
        add_settings(j, 'show_list', [
            {'type': 'checkbox', 'id': 'show_spots', 'label': 'Show hotspots on the photo', 'default': True},
            {'type': 'checkbox', 'id': 'add_all', 'label': 'Show an "add the whole look" button', 'default': True,
             'info': 'Adds every available product to the cart in one tap, at their real prices.'},
            {'type': 'text', 'id': 'add_all_label', 'label': 'Add-all button label', 'default': 'Shop the look'},
            {'type': 'checkbox', 'id': 'add_all_total', 'label': 'Show the total on the button', 'default': True}])
    return schema(t, sch)
edit('sections/shop-the-look.liquid', stl)


# ---------- featured-product: callout labels ----------
def fp(t):
    t = once(t, 'spotlight__callout', "            {%- if s.sticker != blank -%}<span class=\"spotlight__sticker\">{{ s.sticker | escape }}</span>{%- endif -%}\n",
             "            {%- if s.sticker != blank -%}<span class=\"spotlight__sticker\">{{ s.sticker | escape }}</span>{%- endif -%}\n"
             "            {%- for n in (1..3) -%}\n"
             "              {%- assign ck = 'callout_' | append: n -%}\n"
             "              {%- if s[ck] != blank -%}<span class=\"spotlight__callout spotlight__callout--{{ n }}\">{{ s[ck] | escape }}</span>{%- endif -%}\n"
             "            {%- endfor -%}\n")
    t = once(t, 'section-vyro-plus.css', "{{ 'section-extras.css' | asset_url | stylesheet_tag }}\n",
             "{{ 'section-extras.css' | asset_url | stylesheet_tag }}\n{{ 'section-vyro-plus.css' | asset_url | stylesheet_tag }}\n")
    def sch(j):
        add_settings(j, 'sticker', [
            {'type': 'header', 'content': 'Callouts on the photo'},
            {'type': 'text', 'id': 'callout_1', 'label': 'Callout 1 (top left)', 'default': '01 / Responsive cushioning'},
            {'type': 'text', 'id': 'callout_2', 'label': 'Callout 2 (right)', 'default': '02 / Locked-in fit'},
            {'type': 'text', 'id': 'callout_3', 'label': 'Callout 3 (bottom left)', 'default': '03 / High-traction sole'}])
    return schema(t, sch)
edit('sections/featured-product.liquid', fp)


# ---------- collection-tabs: bento + pills ----------
def ctabs(t):
    t = once(t, 'ctabs--', '<tab-set class="ctabs">', '<tab-set class="ctabs ctabs--{{ s.layout | default: \'grid\' }}">')
    t = once(t, 'section-vyro-plus.css', "{{ 'section-features.css' | asset_url | stylesheet_tag }}\n",
             "{{ 'section-features.css' | asset_url | stylesheet_tag }}\n{{ 'section-vyro-plus.css' | asset_url | stylesheet_tag }}\n")
    t = once(t, 'ctabs__text', "          {%- if s.heading != blank -%}<h2 class=\"h2\">{{ s.heading | escape }}</h2>{%- endif -%}\n        </div>\n",
             "          {%- if s.heading != blank -%}<h2 class=\"h2\">{{ s.heading | escape }}</h2>{%- endif -%}\n        </div>\n"
             "        {%- if s.text != blank -%}<p class=\"sec-head__text ctabs__text\">{{ s.text | escape }}</p>{%- endif -%}\n")
    def sch(j):
        add_settings(j, 'heading', [
            {'type': 'text', 'id': 'text', 'label': 'Text'},
            {'type': 'select', 'id': 'layout', 'label': 'Layout', 'default': 'grid', 'options': [
                {'value': 'grid', 'label': 'Even grid'}, {'value': 'bento', 'label': 'Bento: first product large'}]}])
    return schema(t, sch)
edit('sections/collection-tabs.liquid', ctabs)


# ---------- testimonials: split slider ----------
SPLIT = """    {%- if s.layout == 'split' -%}
      <div class="testi__split">
        <div class="testi__side" data-reveal>
          {%- if s.kicker != blank -%}<p class="kicker">{{ s.kicker | escape }}</p>{%- endif -%}
          {%- if s.heading != blank -%}<h2 class="h2">{{ s.heading | escape }}</h2>{%- endif -%}
          {%- if s.text != blank -%}<p class="testi__lead">{{ s.text | escape }}</p>{%- endif -%}
          {%- if section.blocks.size > 1 -%}
            <div class="testi__nav">
              <button class="circle-btn" type="button" data-testi-prev aria-label="{{ 'general.previous' | t }}">{% render 'icon', name: 'arrow-left', size: 18 %}</button>
              <button class="circle-btn" type="button" data-testi-next aria-label="{{ 'general.next' | t }}">{% render 'icon', name: 'arrow-right', size: 18 %}</button>
            </div>
          {%- endif -%}
        </div>
        <testi-slider class="testi__track" tabindex="0" aria-roledescription="carousel" aria-label="{{ s.heading | escape }}">
          {%- for block in section.blocks -%}
            {%- assign b = block.settings -%}
            <figure class="testi__card" {{ block.shopify_attributes }}>
              {%- if b.stars > 0 -%}<span class="quote__stars" aria-label="{{ 'products.rating' | t: rating: b.stars, max: 5 }}">{%- for i in (1..b.stars) -%}★{%- endfor -%}</span>{%- endif -%}
              <blockquote class="testi__card-quote">“{{ b.quote | escape }}”</blockquote>
              <figcaption class="testi__by">
                {%- if b.avatar != blank -%}{{ b.avatar | image_url: width: 96 | image_tag: loading: 'lazy', alt: '', width: 40, height: 40, class: 'quote__avatar' }}{%- endif -%}
                <span><strong>{{ b.author | escape }}</strong>{%- if b.detail != blank -%}<span>{{ b.detail | escape }}</span>{%- endif -%}</span>
              </figcaption>
            </figure>
          {%- endfor -%}
        </testi-slider>
      </div>
    {%- elsif s.layout == 'single' -%}"""
def testi(t):
    t = once(t, "s.layout == 'split'", "    {%- if s.layout == 'single' -%}", SPLIT)
    t = once(t, 'section-vyro-plus.css', "{{ 'section-core.css' | asset_url | stylesheet_tag }}\n",
             "{{ 'section-core.css' | asset_url | stylesheet_tag }}\n{{ 'section-vyro-plus.css' | asset_url | stylesheet_tag }}\n")
    def sch(j):
        for s in j['settings']:
            if s.get('id') == 'layout' and not any(o['value'] == 'split' for o in s['options']):
                s['options'].append({'value': 'split', 'label': 'Split: heading left, one quote at a time (Vyro)'})
    return schema(t, sch)
edit('sections/testimonials.liquid', testi)


# ---------- social-gallery: heading alignment + outlined button ----------
def social(t):
    t = once(t, 's.heading_align', "{%- render 'section-heading', kicker: s.kicker, title: s.heading, text: s.text, align: 'center' -%}",
             "{%- render 'section-heading', kicker: s.kicker, title: s.heading, text: s.text, align: s.heading_align -%}")
    t = once(t, 'social-grid__button', "    {%- if s.link_label != blank -%}<div class=\"section-link\">",
             "    {%- if s.link_label != blank and s.link_style == 'button' -%}<div class=\"section-link social-grid__button\"><a class=\"btn btn--outline\" href=\"{{ profile | default: '#' }}\"{% if profile != blank %} target=\"_blank\" rel=\"noopener\"{% endif %}>{{ s.link_label | escape }} <span class=\"v-arrow\" aria-hidden=\"true\">↗</span></a></div>\n"
             "    {%- elsif s.link_label != blank -%}<div class=\"section-link\">")
    def sch(j):
        add_settings(j, 'text', [
            {'type': 'select', 'id': 'heading_align', 'label': 'Heading alignment', 'default': 'left', 'options': [
                {'value': 'left', 'label': 'Left'}, {'value': 'center', 'label': 'Centre'}]}])
        add_settings(j, 'link_label', [
            {'type': 'select', 'id': 'link_style', 'label': 'Link style', 'default': 'button', 'options': [
                {'value': 'button', 'label': 'Outlined button'}, {'value': 'link', 'label': 'Text link'}]}])
    return schema(t, sch)
edit('sections/social-gallery.liquid', social)


# ---------- trust-bar: cards style ----------
def trust(t):
    t = once(t, 'trust-strip--', '{% if s.full_width %} trust-strip--full{% endif %}',
             '{% if s.full_width %} trust-strip--full{% endif %} trust-strip--{{ s.style | default: \'strip\' }}')
    t = once(t, 'section-vyro-plus.css', "{{ 'section-core.css' | asset_url | stylesheet_tag }}\n",
             "{{ 'section-core.css' | asset_url | stylesheet_tag }}\n{{ 'section-vyro-plus.css' | asset_url | stylesheet_tag }}\n")
    def sch(j):
        add_settings(j, 'show_icons', [
            {'type': 'select', 'id': 'style', 'label': 'Style', 'default': 'strip', 'options': [
                {'value': 'strip', 'label': 'Strip with dividers'}, {'value': 'cards', 'label': 'Rounded cards'}, {'value': 'inline', 'label': 'Compact: icon over a capital title'}]}])
    return schema(t, sch)
edit('sections/trust-bar.liquid', trust)
# ---------- testimonials slider script ----------
JS = """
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
"""
edit('assets/vyro-sections.js', lambda t: t if 'testi-slider' in t else t.rstrip() + '\n' + JS)


# ---------- full markup rewrites (schema kept, so the keyed editor labels stay) ----------
HERE = os.path.dirname(os.path.abspath(__file__))


def remarkup(path, src, marker):
    def fn(t):
        if marker in t:
            return t
        i = t.index('{% schema %}')
        return open(os.path.join(HERE, src), encoding='utf-8').read().rstrip() + '\n\n' + t[i:]
    edit(path, fn)


remarkup('sections/collection-banner.liquid', 'markup_cban.liquid', 'vcban--vyro')
def cban(j):
    add_settings(j, 'image', [
        {'type': 'image_picker', 'id': 'image_2', 'label': 'Second photo (tilted card)', 'info': "Optional. Else the collection's second product photo."},
        {'type': 'checkbox', 'id': 'show_second', 'label': 'Show a second photo', 'default': True}])
    add_settings(j, 'height', [{'type': 'checkbox', 'id': 'lines', 'label': 'Speed lines', 'default': True}])
    for x in j['settings']:
        if x.get('id') == 'color_scheme': x['default'] = 'scheme-1'
edit('sections/collection-banner.liquid', lambda t: schema(t, cban))

remarkup('sections/community-wall.liquid', 'markup_cwall.liquid', 'cwall--captions')
def cw(j):
    blk = j['blocks'][0]
    if not any(x.get('id') == 'caption' for x in blk['settings']):
        blk['settings'].insert(1, {'type': 'text', 'id': 'caption', 'label': 'Caption', 'info': 'A short line under the photo.'})
    for x in blk['settings']:
        if x.get('id') == 'handle':
            x.pop('default', None)
    for x in j['settings']:
        if x.get('id') == 'kicker' and x.get('default') == '@lunaflex':
            x['default'] = 'Join the community'
edit('sections/community-wall.liquid', lambda t: schema(t, cw))

print('ok')
