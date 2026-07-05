# nepal-geography

An interactive political-geography atlas of Nepal: all 7 provinces, 77 districts and 753
local levels (metropolitan/sub-metropolitan cities, municipalities, rural municipalities)
drawn to their real administrative borders, with ward lists, and province/district-level
area, population, ethnic/caste, language and political-context notes.

Open **`nepal-map.html`** directly in a browser — it's fully self-contained.

## How it's built

- `data/provinces.geojson`, `data/districts.geojson`, `data/municipalities.geojson` —
  simplified administrative boundaries (post-2015 federal structure), built from open
  boundary datasets and lightly simplified with mapshaper.
- `data/provinces_data.json`, `data/districts_data.json` — area, 2021 census population,
  ethnic/caste composition, languages and short political-context notes per province and
  district. District population figures were cross-checked against Nepal's official 2021
  census national total.
- `src/build_map.py` — projects the geometry to SVG paths, computes centroids/bounding
  boxes, and joins the geojson with the province/district reference data into
  `data/map_data.json`.
- `src/template.html` — the page itself (vanilla JS/SVG, no external dependencies or
  network requests at runtime).
- `src/assemble.py` — inlines `data/map_data.json` into `src/template.html` to produce
  `nepal-map.html`.

To rebuild after editing any of the source data:

```
python3 src/build_map.py
python3 src/assemble.py
```

## Known limitations

Ward-level boundaries and ward-by-ward demographic data are not published anywhere as
open data in Nepal, so wards are shown as a plain numbered list rather than invented
shapes or statistics. Ethnic/cultural figures at the province and district level are a
study aid, not an official record — verify specific figures against the National
Statistics Office and Election Commission of Nepal before relying on them publicly.
