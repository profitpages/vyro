"""Vyro step 5: homepage, product and collection templates + header/footer group settings, in Canva order
(copy from the Canva "Vyro Athletics" pages, made brand-neutral; no invented ratings, counts or quotes).
The other templates come from the Volta backbone unchanged. Settings and select values are checked against each
section's schema; preset names are resolved through locales/en.default.schema.json (schemas use t: keys).
After running, re-run the store builder's add-ons kit (quantity breaks + bundle blocks in templates/product.json)."""
import json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
EN = json.load(open('locales/en.default.schema.json', encoding='utf-8'))


def en(v):
    if isinstance(v, str) and v.startswith('t:'):
        node = EN
        for k in v[2:].split('.'):
            node = node.get(k, {}) if isinstance(node, dict) else {}
        return node if isinstance(node, str) else v
    return v


def schema(name):
    t = open(f'sections/{name}.liquid', encoding='utf-8').read()
    return json.loads(t[t.index('{% schema %}') + 12:t.index('{% endschema %}')])


def sec(name, preset=None, settings=None, blocks=None, disabled=False):
    sc = schema(name)
    pr = None
    if sc.get('presets'):
        pr = next((p for p in sc['presets'] if en(p['name']) == preset), None) if preset else sc['presets'][0]
        assert pr is not None, (name, preset, [en(p['name']) for p in sc['presets']])
    st = dict(pr.get('settings', {})) if pr else {}
    st.update(settings or {})
    st = {k: v for k, v in st.items() if v is not None}
    defs = {x['id']: x for x in sc.get('settings', []) if 'id' in x}
    bad = set(st) - set(defs)
    assert not bad, (name, bad)
    for k, v in st.items():
        d = defs[k]
        if d.get('type') == 'select': assert v in [o['value'] for o in d['options']], (name, k, v)
        if d.get('type') == 'range':
            assert d['min'] <= v <= d['max'], (name, k, v)
            assert (v - d['min']) % d.get('step', 1) == 0, (name, k, v, 'step', d.get('step'))
        if d.get('type') == 'richtext' and isinstance(v, str) and v and not v.lstrip().startswith('<'):
            st[k] = f'<p>{v}</p>'
    if name in ('featured-products', 'product-recommendations', 'main-collection') and 'image_ratio' in st:
        st['image_ratio'] = 'adapt'   # the app's media hardening: cards follow each photo's own shape
    out = {"type": name, "settings": st}
    if disabled: out['disabled'] = True
    bl = blocks if blocks is not None else (pr.get('blocks', []) if pr else [])
    if bl:
        btypes = {b['type']: {x['id']: x for x in b.get('settings', []) if 'id' in x} for b in sc.get('blocks', [])}
        out['blocks'] = {}; out['block_order'] = []
        for i, b in enumerate(bl, 1):
            assert b['type'] in btypes, (name, b['type'])
            bad = set(b.get('settings', {})) - set(btypes[b['type']])
            assert not bad, (name, b['type'], bad)
            for k, v in list(b.get('settings', {}).items()):
                d = btypes[b['type']][k]
                if d.get('type') == 'select': assert v in [o['value'] for o in d['options']], (name, b['type'], k, v)
                if d.get('type') == 'range': assert (v - d['min']) % d.get('step', 1) == 0, (name, b['type'], k, v)
                if d.get('type') == 'richtext' and isinstance(v, str) and v and not v.lstrip().startswith('<'):
                    b['settings'][k] = f'<p>{v}</p>'
            bid = b.get('id') or f"{b['type'].replace('@', '')}_{i}"
            out['blocks'][bid] = {"type": b['type'], "settings": b.get('settings', {})}
            out['block_order'].append(bid)
    return out


def write(path, secs):
    assert len(secs) <= 25, path
    d = {"sections": {k: v for k, v in secs}, "order": [k for k, _ in secs]}
    json.dump(d, open(path, 'w', encoding='utf-8', newline='\n'), indent=2, ensure_ascii=False)


ALL = '/collections/all'
BEST = '/collections/all?sort_by=best-selling'
NEW = '/collections/all?sort_by=created-descending'
P = lambda t: f'<p>{t}</p>'
item = lambda icon, t, x='': {"type": "item", "settings": {"icon": icon, "title": t, "text": x, "link": ""}}
tile = lambda t: {"type": "collection", "settings": {"title": t}}
col = lambda icon, t, x: {"type": "column", "settings": {"icon": icon, "title": t, "text": x}}
quote = lambda q, a, d: {"type": "testimonial", "settings": {"stars": 5, "quote": q, "author": a, "detail": d}}
photo = lambda: {"type": "photo", "settings": {}}
spot = lambda: {"type": "hotspot", "settings": {}}

# ---------- HOME ----------
write('templates/index.json', [
    ("hero", sec('vyro-hero', 'Vyro hero', settings={"button_link": ALL, "button_2_link": "/collections"})),
    ("trust", sec('trust-bar', settings={"show_icons": True, "style": "strip", "caps": True, "full_width": False, "color_scheme": "scheme-3"}, blocks=[
        item("award", "Performance-tested", "Made to meet the moment"), item("truck", "Fast shipping", "Less waiting. More moving."),
        item("return", "Easy returns", "Changed your mind? No stress."), item("lock", "Secure checkout", "Pay your way, safely.")])),
    ("categories", sec('collection-grid', settings={"kicker": "Find your edge / 02", "heading": "Built for your every move.",
        "text": "Purpose-built pieces for the pursuit, the recovery, and everything in between.", "heading_align": "left", "link_label": "",
        "label_position": "overlay", "tile_link_label": "Explore", "ratio": "portrait", "columns": 4, "columns_mobile": "2", "show_count": False,
        "color_scheme": "scheme-1"}, blocks=[tile("Men"), tile("Women"), tile("Training gear"), tile("Recovery")])),
    ("essentials", sec('featured-products', settings={"kicker": "The essentials / 03", "heading": "Gear that goes further.", "heading_align": "left",
        "text": "Your next session starts here. Meet the pieces designed to keep up.", "link_label": "", "link": ALL, "limit": 4, "columns": 4,
        "layout": "grid", "card_style": "bordered", "image_ratio": "square", "card_button": "solid", "quick_add_position": "below",
        "show_rating": True, "show_excerpt": False, "show_badges": False, "media_tone": "card", "color_scheme": "scheme-2"})),
    ("banner", sec('vyro-hero', 'Vyro banner', settings={"button_link": ALL})),
    ("best_sellers", sec('featured-products', settings={"kicker": "The front runners / 05", "heading": "Best sellers.", "heading_align": "left", "text": "",
        "link_label": "", "link": BEST, "limit": 8, "columns": 4, "layout": "carousel", "card_style": "bordered", "image_ratio": "square",
        "card_button": "link", "quick_add_position": "below", "show_rating": True, "show_badges": True, "show_excerpt": False,
        "media_tone": "card", "color_scheme": "scheme-1"})),
    ("standard", sec('icon-columns', settings={"style": "cards", "align": "left", "bordered": False, "kicker": "Our standard / 06",
        "heading": "Every detail earns its place.", "color_scheme": "scheme-2"}, blocks=[
        col("gauge", "Engineered performance", "Considered construction that moves with you when the pace picks up."),
        col("wind", "Breathable materials", "Lightweight fabrics designed for airflow through every session."),
        col("shield-check", "Durable construction", "Hard-wearing details built to show up, day after day."),
        col("award", "Athlete-approved quality", "Designed around real movement and refined through real feedback.")])),
    ("spotlight", sec('featured-product', settings={"kicker": "Product spotlight / 07", "heading": "", "show_description": True, "color_scheme": "scheme-1"})),
    ("look", sec('shop-the-look', settings={"kicker": "Run ready / Edit 01", "heading": "The look. The moment.",
        "text": P("Tap the markers to explore a training look made to move."), "show_list": True, "show_spots": True, "add_all": True,
        "add_all_label": "Shop the look", "add_all_total": True, "frame": "soft", "image_right": False, "button_label": "",
        "color_scheme": "scheme-2"}, blocks=[spot(), spot(), spot()])),
    ("arrivals", sec('collection-tabs', settings={"kicker": "Fresh energy / 09", "heading": "New arrivals.", "text": "The next evolution of your everyday kit.",
        "layout": "bento", "limit": 4, "columns": 3, "card_style": "bordered", "link_label": "Shop all", "color_scheme": "scheme-1"}, blocks=[
        {"type": "collection", "settings": {"label": "All"}}, {"type": "collection", "settings": {"label": "Men"}},
        {"type": "collection", "settings": {"label": "Women"}}, {"type": "collection", "settings": {"label": "Equipment"}}])),
    ("community", sec('social-gallery', settings={"kicker": "The people who move / 10", "heading": "This is your element.",
        "text": "Every athlete. Every starting line.", "heading_align": "left", "layout": "mosaic", "link_label": "Follow the movement",
        "link_style": "button", "columns": 6, "color_scheme": "scheme-2"}, blocks=[photo() for _ in range(6)])),
    ("voices", sec('testimonials', settings={"layout": "split", "kicker": "Voices of the movement / 11", "heading": "Proven in motion.",
        "text": "Honest words from customers who put the work in.", "color_scheme": "scheme-1"}, blocks=[
        quote("Paste a real customer review here: what they bought and how it held up.", "Customer name", "Verified buyer"),
        quote("Add a second genuine review. One or two sentences reads best.", "Customer name", "Verified buyer")], disabled=True)),
    ("newsletter", sec('newsletter', settings={"layout": "split", "field_style": "box", "kicker": "The next chapter starts here / 12",
        "heading": "Join the movement.", "text": P("New drops, training inspiration, and more."), "placeholder": "Your email address",
        "button_label": "Join now", "consent": "", "color_scheme": "scheme-2"})),
])

# ---------- PRODUCT ----------
main_blocks = [
    {"type": "kicker", "settings": {"source": "type", "text": "", "show_save": False}},
    {"type": "title", "settings": {"show_vendor": False}},
    {"type": "rating"},
    {"type": "description", "settings": {"text": "", "words": 25}},
    {"type": "price", "settings": {"show_stock": False, "show_rating": False}},
    {"type": "divider"},
    {"type": "variant_picker", "settings": {"label_prefix": "", "size_guide_option": "Size", "size_guide_label": "Size guide", "size_guide_title": "Size guide",
        "size_guide_text": P("Between sizes? Choose the larger one, or contact us and we'll help you find your fit.")}},
    {"type": "buy_buttons", "settings": {"show_qty": True, "inline_qty": True, "show_buy_now": True, "show_wishlist": False, "qty_note": ""}},
    {"type": "inventory", "settings": {"show_in_stock": True, "in_stock_text": "", "threshold": 5}},
]
hs = lambda x, y, t, d: {"type": "spot", "settings": {"x": x, "y": y, "title": t, "text": d}}
fig = lambda icon, v, l: {"type": "figure", "settings": {"icon": icon, "value": v, "label": l}}
row = lambda h, src: {"type": "row", "settings": {"heading": h, "source": src, "open": False}}
write('templates/product.json', [
    ("main", sec('main-product', settings={"show_breadcrumb": True, "thumbs_position": "below", "lifestyle_first": False, "enable_zoom": True,
        "zoom_hint": "Zoom", "stage_chip": "01 / Product view", "stage_caption": "", "show_float": False, "show_badge": False,
        "show_wishlist": False, "sticky_bar": True, "color_scheme": "scheme-1"}, blocks=main_blocks)),
    ("trust", sec('trust-bar', settings={"show_icons": True, "style": "cards", "caps": False, "full_width": False, "color_scheme": "scheme-1"}, blocks=[
        item("truck", "Tracked shipping"), item("return", "Easy returns"), item("lock", "Secure checkout"), item("gauge", "Performance tested")])),
    ("story", sec('image-with-text', settings={"layout": "split", "image_side": "left", "use_product_image": False, "image_ratio": "fill",
        "placeholder_art": "room", "min_height": 520, "kicker": "05 / The story", "kicker_plain": False, "heading": "Engineered for explosive movement.",
        "use_product_story": True, "text": P("A stable platform when you plant. Responsive propulsion when you push. All-session comfort for the last rep, the next set, and everything beyond."),
        "button_label": "Built to go beyond", "button_link": ALL, "button_style": "link", "color_scheme": "scheme-1", "section_scheme": "scheme-1"})),
    ("anatomy", sec('feature-hotspots', settings={"ratio": "1.78", "kicker": "06 / Product anatomy", "heading": "Every detail has a purpose.", "text": "",
        "heading_align": "left", "show_list": False, "color_scheme": "scheme-1"}, blocks=[
        hs(46, 72, "Energy-return foam", "Responsive cushioning supports quick transitions and repeated impact."),
        hs(62, 36, "Locked-in upper", "A secure, adaptive hold through lateral moves."),
        hs(84, 42, "Breathable mesh", "Airflow where the work heats up."),
        hs(27, 82, "High-traction sole", "Grip built for mixed training surfaces.")])),
    ("specs", sec('key-specs', settings={"source": "specs", "limit": 4, "kicker": "07 / Product specifications", "heading": "Made to perform.", "text": "",
        "color_scheme": "scheme-1"}, blocks=[fig("none", "8 mm", "Heel-to-toe drop"), fig("none", "312 g", "Approx. weight"),
        fig("none", "High", "Rebound response"), fig("none", "360°", "All-surface traction")])),
    ("materials", sec('icon-columns', settings={"style": "cards", "align": "left", "bordered": False, "kicker": "08 / Materials + technology",
        "heading": "Intentionally engineered.", "color_scheme": "scheme-1"}, blocks=[
        col("wind", "Engineered mesh", "Airflow where the work heats up."), col("zap", "Responsive foam", "Spring in every transition."),
        col("shield-check", "Heel cage", "A secure feel through lateral moves."), col("move", "Rubber outsole", "Grip built for mixed training.")])),
    ("size", sec('size-chart', settings={"kicker": "09 / Size + fit"}, disabled=True)),
    ("details", sec('product-details', settings={"kicker": "10 / The details", "heading": "The full breakdown.", "color_scheme": "scheme-1"}, blocks=[
        row("Description", "description"), row("Materials", "materials"), row("Care instructions", "care"), row("Shipping & returns", "shipping")])),
    ("look", sec('shop-the-look', settings={"kicker": "11 / The uniform", "heading": "Shop the complete look.", "text": "", "show_list": True,
        "show_spots": False, "add_all": True, "add_all_label": "Shop the look — add all", "add_all_total": False, "frame": "soft", "image_right": False,
        "button_label": "", "color_scheme": "scheme-1"}, blocks=[spot(), spot(), spot()])),
    ("reviews", sec('reviews', settings={"kicker": "12 / Community tested", "heading": "The verdict is in.", "write_label": "Write a review", "color_scheme": "scheme-1"})),
    ("recommendations", sec('product-recommendations', settings={"intent": "related", "kicker": "13 / Keep moving", "heading": "You may also like.", "limit": 8,
        "columns": 4, "layout": "carousel", "card_style": "bordered", "image_ratio": "square", "card_button": "outline", "show_quick_add": True,
        "show_excerpt": False, "media_tone": "card", "color_scheme": "scheme-1"})),
    ("recent", sec('recently-viewed', settings={"kicker": "14 / Recently viewed", "heading": "Keep your momentum.", "link_label": "", "color_scheme": "scheme-1"})),
    ("newsletter", sec('newsletter', settings={"layout": "split", "field_style": "box", "kicker": "15 / Stay in the loop", "heading": "Join the movement.",
        "text": P("New drops, training stories, and the drive to go further."), "placeholder": "you@example.com", "button_label": "Join",
        "consent": "", "color_scheme": "scheme-1"})),
])

# ---------- COLLECTION ----------
write('templates/collection.json', [
    ("banner", sec('collection-banner', settings={"kicker": "The new standard", "heading": "Training essentials", "use_description": True,
        "show_breadcrumb": True, "text": P("Engineered layers for every rep, run, and recovery."), "note": "", "button_label": "Shop the drop",
        "button_link": "#MainContent", "height": 560, "image_fit": "cover", "show_second": True, "lines": True,
        "color_scheme": "scheme-1", "section_scheme": "scheme-1"})),
    ("trust", sec('trust-bar', settings={"show_icons": True, "style": "inline", "caps": True, "full_width": False, "color_scheme": "scheme-3"}, blocks=[
        item("sparkle", "Performance tested"), item("truck", "Tracked shipping"), item("return", "Easy returns"), item("star", "Athlete approved")])),
    ("categories", sec('collection-grid', settings={"kicker": "01 / The collection", "heading": "Find your edge.", "text": "Built for every way you move.",
        "heading_align": "left", "link_label": "", "label_position": "overlay", "tile_link_label": "Shop category", "ratio": "portrait", "columns": 4,
        "columns_mobile": "2", "show_count": True, "color_scheme": "scheme-1"}, blocks=[tile("Men"), tile("Women"), tile("Training gear"), tile("Recovery")])),
    ("grid", sec('main-collection', settings={"heading": "The lineup", "filter_layout": "drawer", "columns": 4, "columns_mobile": "2", "card_style": "plain",
        "image_ratio": "portrait", "quick_add_position": "overlay", "card_button": "solid", "details_link": False, "show_excerpt": True,
        "media_tone": "card", "per_page": 12, "load_more": True, "show_density": False, "open_filters": 2, "color_scheme": "scheme-2"}, blocks=[])),
    ("story", sec('image-with-text', settings={"layout": "split", "image_side": "left", "image_ratio": "fill", "placeholder_art": "room", "min_height": 440,
        "kicker": "Beyond the limit", "kicker_plain": False, "heading": "Every rep counts.",
        "text": P("Purpose-built performance gear for the moments that ask for more."), "use_product_story": False,
        "button_label": "Discover performance", "button_link": ALL, "button_style": "solid", "color_scheme": "scheme-3", "section_scheme": "scheme-3"})),
    ("picks", sec('featured-products', settings={"kicker": "The people's picks", "heading": "Built. Tested. Loved.", "heading_align": "left", "text": "",
        "link_label": "", "link": BEST, "limit": 8, "columns": 4, "layout": "carousel", "card_style": "plain", "image_ratio": "portrait",
        "card_button": "link", "show_quick_add": False, "show_rating": True, "show_badges": True, "show_excerpt": False, "media_tone": "card",
        "color_scheme": "scheme-3"})),
    ("compare", sec('spec-compare', settings={"layout": "cols", "kicker": "The right fit", "heading": "Compare the edge.",
        "text": P("Pick up to four products in the theme editor; their real prices and details fill the table."),
        "rows": "Use case\nSupport level\nWeight\nKey technology", "show_price": True, "color_scheme": "scheme-1"})),
    ("manifesto", sec('manifesto', settings={"button_link": "/pages/about"})),
    ("community", sec('community-wall', settings={"kicker": "Join the community", "heading": "The movement is yours.", "button_label": "Follow the movement",
        "color_scheme": "scheme-1"}, blocks=[photo() for _ in range(4)])),
    ("recent", sec('recently-viewed', settings={"kicker": "Keep exploring", "heading": "Recently viewed.", "link_label": "", "color_scheme": "scheme-3"})),
    ("newsletter", sec('newsletter', settings={"layout": "split", "field_style": "box", "kicker": "Your next move starts here", "heading": "Join the movement.",
        "text": P("Product drops, training notes, and more."), "placeholder": "you@example.com", "button_label": "Join", "consent": "",
        "color_scheme": "scheme-1"})),
])

# ---------- Header & footer groups (keep the backbone's structure, Vyro settings) ----------
hg = json.load(open('sections/header-group.json', encoding='utf-8'))
hg['sections']['header']['settings'].update({"nav_style": "caps", "color_scheme": "scheme-1", "menu_scheme": "scheme-2", "sheet_note": ""})
hg['sections']['announcement']['settings'].update({"color_scheme": "scheme-5", "caps": True})
hg['sections']['announcement']['blocks']['a1']['settings']['text'] = 'New drops every week'
json.dump(hg, open('sections/header-group.json', 'w', encoding='utf-8', newline='\n'), indent=2, ensure_ascii=False)
fg = json.load(open('sections/footer-group.json', encoding='utf-8'))
fg['sections']['footer']['settings'].update({"color_scheme": "scheme-2", "blurb": "<p>Built to go beyond.</p>"})
json.dump(fg, open('sections/footer-group.json', 'w', encoding='utf-8', newline='\n'), indent=2, ensure_ascii=False)
print('templates ok')
