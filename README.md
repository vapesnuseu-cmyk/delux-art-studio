# Delux Art Studio

A Russian-language studio website built from the supplied Delux Art Studio artwork, photographs, price cards and video diary. The studio, founder, gallery, contacts, catalog, 15 individual offerings and blog have their own pages. The booking form is a demonstration. It never submits or stores visitor details.

## Open locally

From this directory, start the local preview and open `http://127.0.0.1:8138/` in a browser. The preview server supports seeking in the video and audio players.

```powershell
python serve_delux.py --port 8138
```

## Edit and rebuild

Run `python build_delux.py` from this directory after editing the Python templates, style sheets or interaction script. No third-party Python packages are needed for the build. The optimized WebP images remain in `dist/media`. Their original names and descriptions are listed in `delux_media.json`.

The opening diary at `dist/blog/dnevnik-podgotovki-studii/index.html` includes the studio's video, its original audio as a separate M4A, Russian captions and a timed transcript. Its source text is in `media-source/video-transcript.json` and the playable files are in `dist/media/blog-video/`. Dated public social profile observations and their sources are in `social-source/facts.json` and `dist/blog/istochniki/index.html`.

The two supplied interior painting price cards disagree on the L price. Its product page shows both amounts and directs visitors to the studio for confirmation. Pricing is shown in the same units as the source cards.

## Brand book

Open `dist/brandbook/index.html` for the illustrated guide. The same directory contains 15 independent SVG pages, the complete book, the vector logos, the studio media library, three editable templates and the downloadable SVG kit. The book generators and reusable production prompt are in `brandbook-source/`.
