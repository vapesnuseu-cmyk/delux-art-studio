# Delux Art Studio SVG brand book

In the release checkout, open `brandbook-source/archive/index.html`. When the downloaded kit is extracted, open `index.html` to read the 15 illustrated pages. Use the navigation buttons, arrow keys or chapter list. `Delux-Art-Studio-Brandbook.svg` contains the entire book in one vertical SVG. Each file in `pages/` is also a self-contained, editable SVG.

## Artwork

For the high-detail transparent vector master, use `assets/logos/delux-art-transparent.svg`. The book illustrations use a lighter vector derivative. For the original photographic shading and lettering on a transparent ground, use `photographic-master/delux-art-transparent-master.png` at its native 1254 × 1254 size.

- `assets/logos/` contains the full illustrated brand mark, its transparent cutout, an editable small-format text signature, and a compact browser icon traced from the supplied artwork. The transparent version retains the bust, gold circle, brushes, palette, plaque and Cyrillic lettering.
- `assets/media/` contains vector studies of the 26 supplied studio images and the additional founder portrait. The website uses optimized photographic copies. Vector tracing approximates photographic tones and fine details.
- `templates/` contains editable SVG artwork for a social post, an A5 price sheet, and a 90 × 50 mm founder business card. Original photography and prices come from studio materials. Layout and typography rules are proposed production guidance.
- `tools/` contains the page builder, offline reader and packaging script, and visual QA script.

The two Interior L price sheets show different amounts. Both appear in the book. Verify the current amount, currency and billing basis with the studio before printing promotional material.

In the release checkout, run the scripts in `brandbook-source/tools/`. They write the reader, pages, complete SVG and downloadable ZIP into `dist/brandbook/`. The standalone kit retains its own artwork and page-building tools.
