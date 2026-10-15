"""Vyro step 2 (idempotent): color schemes, fonts and layout defaults from the Canva Vyro Athletics tokens
(black #0D0F10, carbon #1A1E20, bone #F6F7F2, steel #899195, volt lime #C7FF35, ember #FF6536;
Bebas Neue display, Space Grotesk headings, Inter body)."""
import json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))

SCHEMES = {
    # name: bg, text, muted, accent, card, border, button, button_label, secondary_button_label, shadow
    'scheme-1': ('Black', '#0d0f10', '#f6f7f2', '#899195', '#c7ff35', '#1a1e20', '#2a3033', '#c7ff35', '#0d0f10', '#f6f7f2', '#000000'),
    'scheme-2': ('Carbon', '#14181a', '#f6f7f2', '#8f979b', '#c7ff35', '#1d2225', '#2c3337', '#c7ff35', '#0d0f10', '#f6f7f2', '#000000'),
    'scheme-3': ('Graphite', '#1a1e20', '#f6f7f2', '#9aa2a6', '#c7ff35', '#22282b', '#323a3e', '#c7ff35', '#0d0f10', '#f6f7f2', '#000000'),
    'scheme-4': ('Bone', '#f6f7f2', '#0d0f10', '#5b6266', '#0d0f10', '#ffffff', '#d5dbd7', '#0d0f10', '#c7ff35', '#0d0f10', '#0d0f10'),
    'scheme-5': ('Volt', '#c7ff35', '#0d0f10', '#2f3a12', '#0d0f10', '#d6ff6e', '#0d0f10', '#0d0f10', '#c7ff35', '#0d0f10', '#0d0f10'),
    'scheme-6': ('Forest', '#101513', '#f6f7f2', '#8b948f', '#c7ff35', '#18201c', '#26302b', '#c7ff35', '#0d0f10', '#f6f7f2', '#000000'),
}
keys = ['background', 'text', 'muted', 'accent', 'card', 'border', 'button', 'button_label', 'secondary_button_label', 'shadow']
defaults = {
    'logo_width': 150, 'wordmark_style': 'spaced', 'wordmark_font': 'heading', 'wordmark_icon': 'initial',
    'type_heading_font': 'space_grotesk_n7', 'type_body_font': 'inter_n4', 'type_display_font': 'bebas_neue_n4',
    'heading_scale': 100, 'body_scale': 100, 'title_case': 'uppercase', 'heading_case': 'uppercase',
    'page_width': 1280, 'section_spacing': 96, 'radius_card': 14, 'radius_image': 14, 'radius_button': 8, 'button_weight': '700',
    'animations_enable': True, 'reveal_enable': True, 'parallax_enable': False, 'shadow_intensity': 40,
    'card_style': 'bordered', 'card_ratio': 'square', 'card_quick_add': 'below', 'card_button': 'solid', 'card_show_type': False,
    'card_show_rating': True, 'card_show_excerpt': False, 'card_details_link': False, 'card_media_tone': 'card',
    'free_shipping_threshold': 100, 'cart_reassurance': 'Secure checkout · Easy returns', 'cart_gift_label': 'This order is a gift',
    'color_action': '#d8ff6a', 'color_action_label': '#0d0f10', 'color_accent_button': '#f6f7f2', 'color_accent_button_label': '#0d0f10',
    'color_linen': '#1a1e20', 'color_blush': '#1b2219', 'color_champagne': '#2a3033', 'color_stars': '#c7ff35',
    'color_sale': '#ff6536', 'color_sale_text': '#0d0f10', 'color_badge_new': '#c7ff35', 'color_low_stock': '#ff6536',
    'search_suggestions': 'Best sellers, New arrivals, Training, Recovery',
    'swatch_enable': True,
    'swatch_map': '\n'.join([
        'Volt Lime: #c7ff35', 'Volt: #c7ff35', 'Lime: #c7ff35', 'Obsidian: #1a1e20', 'Black: #0d0f10', 'Carbon: #1a1e20',
        'Graphite: #3a4044', 'Steel: #899195', 'Grey: #8e959a', 'Gray: #8e959a', 'Bone: #f6f7f2', 'White: #f6f7f2',
        'Ember: #ff6536', 'Orange: #ff6536', 'Red: #d63a2f', 'Navy: #1f2a3c', 'Blue: #2f6fd1', 'Olive: #5a6b3a',
        'Green: #3f8f4f', 'Sand: #d8ccb4', 'Pink: #f2a1b8', 'Purple: #7b5fb3', 'Yellow: #f5d23b']),
}
labels = {'color_action': 'Button hover', 'color_linen': 'Image backdrop', 'color_blush': 'Soft tint',
          'color_champagne': 'Hairline', 'color_accent_button': 'Light button', 'color_accent_button_label': 'Light button label',
          'color_badge_new': '"New" label', 'color_stars': 'Star rating'}
DISPLAY = {'type': 'font_picker', 'id': 'type_display_font', 'label': 'Display font', 'default': 'bebas_neue_n4',
           'info': 'Large condensed headlines: hero, collection banner and manifesto.'}

sp = 'config/settings_schema.json'
d = json.load(open(sp, encoding='utf-8'))
d[0]['theme_name'] = 'Vyro'
d[0]['theme_author'] = 'Profit Pages'
d[0]['theme_version'] = '1.0.0'
for g in d:
    if 'settings' not in g: continue
    ids = {s.get('id') for s in g['settings']}
    out = []
    for s in g['settings']:
        i = s.get('id')
        if s.get('type') == 'color_scheme_group':
            defs = {x['id']: x for x in s['definition']}
            for k, v in zip(keys, SCHEMES['scheme-1'][1:]): defs[k]['default'] = v
        if i == 'card_ratio':
            s['options'] = [{'value': 'square', 'label': 'Square (Vyro)'}, {'value': 'portrait', 'label': 'Portrait 4:5'},
                            {'value': 'portrait34', 'label': 'Portrait 3:4'}, {'value': 'classic', 'label': 'Classic (4:4.75)'}, {'value': 'tall', 'label': 'Tall 2:3'}]
        if i == 'wordmark_style':
            s['options'] = [{'value': 'plain', 'label': 'Bold'}, {'value': 'spaced', 'label': 'Letter-spaced capitals (Vyro)'}]
        if i == 'card_media_tone':
            s['options'] = [{'value': 'mist', 'label': 'Image backdrop colour'}, {'value': 'card', 'label': 'Card colour (Vyro)'}, {'value': 'none', 'label': 'None'}]
        if i == 'radius_button': s['info'] = '8 = Vyro. 40 = pill. 0 = square.'
        if i in defaults: s['default'] = defaults[i]
        if i in labels: s['label'] = labels[i]
        out.append(s)
        if i == 'type_body_font' and 'type_display_font' not in ids:
            out.append(dict(DISPLAY))
    g['settings'] = out
json.dump(d, open(sp, 'w', encoding='utf-8', newline='\n'), indent=2, ensure_ascii=False)

dp = 'config/settings_data.json'
data = json.load(open(dp, encoding='utf-8'))
cur = data.setdefault('current', {})
cur.update(defaults)
cur.update({'social_instagram': 'https://instagram.com', 'social_youtube': 'https://youtube.com', 'social_x': ''})
cur['color_schemes'] = {sid: {'settings': {**dict(zip(keys, v[1:])), 'background_gradient': ''}} for sid, v in SCHEMES.items()}
json.dump(data, open(dp, 'w', encoding='utf-8', newline='\n'), indent=2, ensure_ascii=False)

# Display font: load it and expose --font-display (falls back to the heading font).
p = 'snippets/theme-styles.liquid'
t = open(p, encoding='utf-8').read()
if 'type_display_font' not in t:
    t = t.replace("  assign heading_weight = settings.type_heading_font.weight\n",
                  "  assign heading_weight = settings.type_heading_font.weight\n"
                  "  assign display_font = settings.type_display_font | default: settings.type_heading_font\n"
                  "  assign display_family = display_font.family | append: ', ' | append: display_font.fallback_families\n", 1)
    t = t.replace("{{ settings.type_body_font | font_url | preload_tag: as: 'font', type: 'font/woff2', crossorigin: true }}\n",
                  "{{ settings.type_body_font | font_url | preload_tag: as: 'font', type: 'font/woff2', crossorigin: true }}\n"
                  "{{ display_font | font_url | preload_tag: as: 'font', type: 'font/woff2', crossorigin: true }}\n", 1)
    t = t.replace("  {{ settings.type_body_font | font_face: font_display: 'swap' }}\n",
                  "  {{ settings.type_body_font | font_face: font_display: 'swap' }}\n  {{ display_font | font_face: font_display: 'swap' }}\n", 1)
    t = t.replace("    --font-heading-weight: {{ heading_weight }};\n",
                  "    --font-heading-weight: {{ heading_weight }};\n    --font-display: {{ display_family }};\n    --font-display-weight: {{ display_font.weight }};\n", 1)
    assert t.count('display_font') >= 4, 'theme-styles anchors changed'
    open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('ok')
