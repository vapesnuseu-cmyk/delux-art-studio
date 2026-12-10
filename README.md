# Delux Art Studio

A Russian-language studio website built from the supplied Delux Art Studio identity artwork, photographs and price cards. The homepage, catalog and 15 individual product pages work locally. The private preview has no payment processor or booking backend. Visitors can call the studio or open its Instagram profile.

## Open locally

Open `dist/index.html`, or serve the finished site from this directory.

```powershell
python -m http.server 8138 --bind 127.0.0.1 --directory dist
```

## Edit and rebuild

Run `python build_delux.py` from this directory after editing the Python templates, style sheets or interaction script. No third-party Python packages are needed for the build. The optimized WebP images remain in `dist/media`. Their original names and descriptions are listed in `delux_media.json`.

The two supplied interior painting price cards disagree on the L price. Its product page shows both amounts and directs visitors to the studio for confirmation. Pricing is shown in the same units as the source cards.

## Brand book

Open `dist/brandbook/index.html` for the illustrated guide. The same directory contains 15 independent SVG pages, the complete book, the vector logos, the studio media library, three editable templates and the downloadable SVG kit. The book generators and reusable production prompt are in `brandbook-source/`.
