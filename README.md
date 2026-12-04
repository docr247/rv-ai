# RV.AI

Source for the RV.AI course website: **https://docr247.github.io/rv-ai/**

A free, structured path into AI. 14 modules, 179 topics and 471 episodes, each taught through up to seven tracks: theory, maths by hand, simulation, code from scratch, frameworks, hardware and projects.

## How the site is built

- `data/curriculum.json` holds every module, topic and track. It's the single source of truth.
- `data/published.json` maps episode numbers to YouTube video IDs once they're live.
- `scripts/generate.py` builds the module pages, the home page module grid and the navigation from that data.
- `docs/episodes/ep-NNN.md` are the hand-written notes pages for each episode.
- Every push to `main` runs `.github/workflows/deploy.yml`, which generates the pages, builds the site with MkDocs Material and publishes it to GitHub Pages.

## Run it locally

```bash
pip install -r requirements.txt
python scripts/generate.py
mkdocs serve
```
