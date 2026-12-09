# Pandora Targets Visibility

Live page: https://pandora-targets.pages.dev

When can you observe NASA Pandora mission targets from your site? Enter a location and date to get rise, meridian transit and set times, hours observable in darkness, an altitude chart, possible exoplanet transits for the night, a sortable table with Gaia G magnitudes, and a calendar (.ics) export for a chosen date range.

A single static page (`public/index.html`, no libraries) plus `public/targets.json`. Hosted on Cloudflare Pages (free tier).

## Deploy

```
npx wrangler pages deploy public --project-name pandora-targets --branch main
```

## Rebuilding the target list

Run in this order: `build_targets.py`, `add_new_targets.py`, `add_schedule_1214.py`, `apply_vsx_names.py`, `build_ephemeris.py`, `apply_gaia_g.py`, `fetch_vsx.py`, `apply_v_mags.py` (V magnitude with source: target list, VSX, Gaia synthetic, or converted from G and BP-RP; also flags targets that are not in VSX). Then `make_nina_csv.py` regenerates `Pandora_Targets_NINA.csv` for the NINA variable-star plugin.

`apply_gaia_g.py` reads Gaia DR3 G magnitudes from a local StarFix catalog (`%AppData%\StarFix\gaia_catalog`).

`spike/` holds an unreleased in-browser port of VariLab's Transforms (colour-term fit from calibrated FITS frames and Gaia).

Gaia data: ESA/Gaia/DPAC, Gaia DR3.
