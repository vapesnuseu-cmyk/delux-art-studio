# Delux Art Studio

Russian and English studio websites built from Delux Art Studio's artwork, photographs, price cards and opening diaries. The studio, founder, gallery, contacts, catalogue, 15 priced offerings and blog have their own pages. The booking form is a demonstration. It never submits or stores visitor details.

## Open locally

From this directory, start the local preview and open `http://127.0.0.1:8138/` in a browser. The preview server supports seeking in the video and audio players.

```powershell
python serve_delux.py --port 8138
```

## Edit and rebuild

Install the build dependencies with `python -m pip install -r requirements.txt`. Run `python build_delux.py` and `python verify_site.py` after editing templates, translations, media or prices. The initial local preview serves Russian at `/` and English at `/en/`. Every visitor page links to its counterpart.

The homepage pairs the studio's six-photo room album with a separate founder profile. Kamila's dedicated page includes her original portrait and first-person story. Removed room photographs remain in the media library. The website pairs artwork cutouts with access to the original studio photographs.

The original opening diary and the five Telegram videos have their own watch pages, unaltered Russian soundtracks, standalone audio, Russian and English captions, and timed downloadable transcripts. Their editorial records live in `media-source/video-transcript.json` and `media-source/diaries/`. Historical offers are marked in the relevant articles. The original source documents and brand book are in Russian.

The studio confirmed all prices are in Russian rubles. The supplied interior painting price cards disagree on the L price. Its product page shows both amounts and asks visitors to confirm with the studio. It has no numeric structured offer until the studio confirms one price.

## Search and publication

The build produces static HTML with unique titles and descriptions, directory-style canonicals, reciprocal language links and page-specific structured data. It writes one XML sitemap covering both languages, studio images and watch pages. The generated Vercel config redirects older HTML URLs and scopes search exclusions to the brand book and utility downloads. The brand book is also excluded from the sitemap.

After deployment, check the public homepage, a deep product link, the corresponding English URL, `/robots.txt` and `/sitemap.xml` without signing in. Check that old `index.html` URLs redirect permanently and that visitor HTML has no exclusion header. Submit the production sitemap in verified Google Search Console and Yandex Webmaster accounts if available. Indexing and ranking are measured by those services after crawling.

## Brand book

Open `dist/brandbook/index.html` for the illustrated guide. The same directory contains 15 independent SVG pages, the complete book, the vector logos, the studio media library, three editable templates and the downloadable SVG kit. The book generators and reusable production prompt are in `brandbook-source/`.
