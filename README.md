# Vyro: Shopify OS 2.0 theme (dark athletic performance look)

Built from the Canva site `vyro-athletics-shopify-homepage`: the homepage, the product page (`/page-2`) and the collection page (`/page-3`). The Canva source and screenshots are in `_design-source/`. The backbone is forked from Volta's store-builder copy (Haven → Paw & Parcel → Sunkissed → Luna → Volta lineage), with Luna's fitness sections brought back.

**The look:**
- **Colours:** near-black #0d0f10 and carbon #14181a / #1a1e20 bands, bone #f6f7f2 type, steel #899195 copy, hairline #2a3033, one volt-lime accent #c7ff35 for eyebrows, stars, tags and solid buttons, ember #ff6536 for sale.
- **Type:** Bebas Neue for big condensed headlines (*Theme settings › Typography › Display font*), Space Grotesk bold capitals for section titles and labels, Inter for copy.
- **Shapes:** 14px hairline cards, 8px buttons, faint diagonal speed lines on hero bands.
- **Logo:** the shop name in letter-spaced capitals after a volt first letter (*Theme settings › Logo*). Upload a logo image to replace it.

## Pages (Canva order)
**Home:** Vyro hero (full-bleed photo, status pill, two buttons) · trust strip · category tiles · essentials grid · Vyro banner · best-seller carousel · standard cards · product spotlight with callouts · shop the look (hotspots + add the whole look at its real total) · new arrivals (bento + pill tabs) · community mosaic · testimonials (split slider, starts hidden: paste real quotes first) · newsletter.

**Product:** framed photo stage with thumbs below · capital title, stars, price, swatches, size boxes, add to cart · trust cards · story · product anatomy hotspots · key spec cards (`custom.specs`) · materials cards · size chart (starts hidden: enter your own sizes) · details accordion · complete the look · reviews · recommendations · recently viewed · newsletter.

**Collection:** Vyro collection banner (huge title, framed photo + tilted second photo) · compact trust row · category tiles with product counts · product grid · "every rep counts" band · people's picks carousel · compare table · manifesto · community wall · recently viewed · newsletter.

## New and changed sections
| Section | What it does |
|---|---|
| `vyro-hero` | Full-bleed photo hero (or split layout) with status pill, eyebrow, condensed headline, two buttons; also a shorter banner preset |
| `manifesto` | Huge two-line condensed statement (second line in the accent), text and button on a dark band |
| `size-chart` | Size table with unit tabs (US / UK / EU …) and sizes as columns, measurement rows, fit tag; tabs work without JavaScript |
| `shop-the-look` | Optional hotspots, and a button that adds every product of the look at its real total (`items[]`) |
| `featured-product` | Up to three numbered callout labels on the photo |
| `collection-tabs` | Bento layout (first product large) with pill tabs |
| `testimonials` | Split layout: heading and arrows left, one quote card at a time |
| `trust-bar` | Strip, rounded cards or compact row |
| `collection-banner`, `community-wall` | Rebuilt as the Canva versions |

Styles: `assets/vyro.css` (skin), `assets/vyro-harmony.css` (inherited sections, loaded last), `assets/section-vyro-plus.css` (new sections), `assets/section-vyro-fit.css` (Luna's fitness sections).

## Development
Every step is an idempotent script in `_design-source/tools/`:
- `rebrand.py`: Volta → Vyro, and Luna's fitness sections + their CSS
- `foundation.py`: colour schemes, fonts (incl. the display font) and theme settings
- `patch_product.py` (+ `product-layer.css`): the product-page layer
- `patch_sections.py` (+ `markup_*.liquid`): section extensions and rebuilt markup
- `gen_templates.py`: homepage, product and collection templates (checks every setting against the schemas)

After `gen_templates.py`, re-run the store builder's add-ons kit (`node scripts/theme-addons/apply.cjs ../vyro-athletics-theme vyro`) and product-blocks kit (`node scripts/theme-addons/product-blocks/apply.cjs ../vyro-athletics-theme vyro`).

## Keeping in step with the store builder

The store builder's copy (`store-builder/themes/vyro/src`) is the live version. It has these, applied there:
- the hardening passes
- the theme editor in nine languages (`t:` keys, `locales/*.schema.json`)
- the add-ons kits in `scripts/theme-addons`, including the product-information blocks

After changing files here:
1. Commit, then import the theme: `node scripts/import-theme.mjs vyro ../vyro-athletics-theme`
2. Key and translate any new editor labels:
   - `node scripts/theme-schema-i18n.mjs vyro`
   - `railway run node scripts/i18n-translate.mjs schema`
3. Copy `themes/vyro/src` back here, so the two stay identical.

Never import an older checkout of this repo: it would undo the fixes made in the app.
