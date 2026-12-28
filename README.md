# Pandora Targets Visibility

Live page: https://pandora-targets.pages.dev

When can you observe NASA Pandora mission targets from your site? Enter a location and date to get rise, meridian transit and set times, hours observable in darkness, an altitude chart, possible exoplanet transits for the night, a sortable table with Gaia G magnitudes, and a calendar (.ics) export for a chosen date range.

A single static page (`public/index.html`, no libraries) plus `public/targets.json`. Hosted on Cloudflare Pages (free tier).

## Deploy

```
npx wrangler pages deploy public --project-name pandora-targets --branch main
```

## Rebuilding the target list

Run in this order: `build_targets.py`, `add_new_targets.py`, `add_schedule_1214.py`, `add_schedule_1221.py`, `apply_vsx_names.py`, `build_ephemeris.py` (writes the archive's values, unchanged, to `ephemeris_archive.json`), `apply_ephemeris_overrides.py` (applies the hand-checked ephemeris corrections and writes `public/ephemeris.json` and `public/ephemeris_changes.json`, which the page's Ephemeris corrections pop-up lists), `apply_gaia_g.py`, `fetch_vsx.py`, `apply_v_mags.py` (V magnitude with source: target list, VSX, Gaia synthetic, or converted from G and BP-RP; also flags targets that are not in VSX). Then `apply_exofop.py` (TESS Objects of Interest from ExoFOP-TESS, shown as a TOI badge; cached in `exofop_raw.json`, `--refresh` refetches). Then `make_nina_csv.py` regenerates `Pandora_Targets_NINA.csv` for the NINA variable-star plugin.

`apply_gaia_g.py` reads Gaia DR3 G magnitudes from a local StarFix catalog (`%AppData%\StarFix\gaia_catalog`).

`spike/` holds an unreleased in-browser port of VariLab's Transforms (colour-term fit from calibrated FITS frames and Gaia).

Gaia data: ESA/Gaia/DPAC, Gaia DR3.

## Weekly Pandora schedule ("Pandora observing" badges)

`public/schedule.json` holds Pandora's main-target visits, read from the team's weekly "Schedule - Visibility Check" chart. The chart PNG is not committed (`PAN-*.png` is ignored).

1. Save the chart PNG in this folder (keep its `PAN-...-VF-yyyymmdd-EX-yyyymmdd-Rnnn...` file name).
2. Write its row labels, top to bottom, exactly as on the chart, to `schedule_labels/<png name>.txt` (one per line, e.g. `0001 / GJ_3470b`).
3. `powershell -ExecutionPolicy Bypass -File read_schedule_chart.ps1 -Png <png>` measures every row (main target / occultation override / non-main is taken from the row colour) and writes `schedule_labels/<png name>.json`.
4. `python add_schedule_week.py schedule_labels/<png name>.json` adds the week's main visits to `public/schedule.json` (an older revision of the same week is replaced; main targets not on the page are reported and skipped).
5. Redeploy.

The page marks a target "Pandora observing" when one of its visits overlaps sunset-to-sunrise on the chosen night, and "simultaneous" when that visit overlaps time it is above the minimum altitude in the dark window.
