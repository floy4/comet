# Project page — COMET / Ladder

Static site for **"Learning to Generalize across Visual Domains for Vision-Language-Action
Models"** (COMET + the Ladder benchmark).

## Layout

```
index.html          the whole page (single file: markup + inlined CSS + one small script)
assets/img/         figures rasterised from the paper's PDFs (paper/figs/*.pdf)
assets/charts/      the two result charts, redrawn for the dark theme
prepare_assets.py   regenerates assets/img and copies/derives the video files
make_charts.py      regenerates assets/charts (English labels, deck palette)
_videos_pending/    real-robot clips, not published yet (see "Videos" below)
```

## Design

The page follows the visual language of the demo deck
(`comet/multimodal/COMET_V13_editable.pptx`): deep-navy ground, teal for COMET, blue for
in-domain, amber for out-of-domain, mono uppercase section labels in the `01 / NAME` form,
and action-style headings. Paper figures keep their white ground and sit on it as plates;
the two result charts are redrawn with a transparent background so they sit directly on the
page.

## Regenerating assets

```bash
python3 prepare_assets.py    # figures -> assets/img, videos + posters -> assets/video
python3 make_charts.py       # assets/charts/*.png
```

Both scripts read from `../paper/figs` and `../multimodal`, so run them from this folder.

## Videos (pending)

The three real-robot clips in `_videos_pending/` are 720p but still 28–33 MB each, which is
too heavy for a page. They need a CRF re-encode (ffmpeg) before they go into `assets/video/`
and the `<video>` block is restored in the "Real world" section of `index.html`.

## Deploying to GitHub Pages

```bash
cd <this folder>
git init && git add -A && git commit -m "COMET project page"
gh repo create comet --public --source=. --remote=origin --push
gh api -X POST repos/:owner/:repo/pages -f source[branch]=main -f source[path]=/   # or enable in Settings → Pages
```

The page is then served from `https://<user>.github.io/comet/`.

## Before the paper goes public

- `Paper` / `Code` / `Dataset` buttons are disabled placeholders — replace them with real links.
- The BibTeX block at the end of `index.html` is a draft; sync it with the camera-ready entry.
- The contact address and the author name/affiliation are placeholders.
