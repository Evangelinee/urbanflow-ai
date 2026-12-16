# Phase 5 · Weighted regression and constrained scenario comparison complete on synthetic data. Phases 4 and 5 await merge.

# Phase 4 · 90 paired runs complete. Two off-site SUMO flags retained for review. Historical notes follow.

## Phase 3B · Awaiting review

Phase 3A merged via #6. Nine SUMO runs completed 10,706 synthetic trips. 25 local tests passed. Visualization and queue comparison are ready. Field observations and parking scenarios remain pending.

## Phase 3 · SUMO pilot awaiting review

Phase 2 merged via PR #5. Three deterministic synthetic runs completed 3,242 trips across six straight routes. All 24 tests passed locally. See README for assumptions and calibration gaps. Phase 4 pending approval.

# Phase 2 · Directed road network

Phase 1 merged. Phase 2 static network audited on feature/road-network. 21,708 nodes, 35,658 directed edges, 45,816 transitions and 22 undirected components. 148 of 165 regional restrictions matched. See README for exclusions. Review before merging or simulating. Earlier reports below are historical.

# Revised Phase 1 · Fujairah City

16 December 2026 · feature/fujairah-city-annotation · Awaiting review

Checkpoint checkpoint/waterfront-f841359 preserves the unmerged waterfront implementation at f841359. This stacked branch adds a separate city atlas and leaves the prior source, notebooks and data available. The sections below are historical records.

- Verified 229 ordered references and identical tags for version 14. The OSM place polygon covers 65.054 km². It intersects 0.801 km² of the former rectangle.
- Produced ten landscape reference and thematic maps, five portraits, 20 GeoJSON layers with corresponding CSV inventories, the measurement summary and a standalone viewer.
- Counted 3,951 clipped road ways, 8,584 segments, 639.824 km, 2,902 building features, 175 parking areas and 226 parking aisles. There are 44 tagged rings and 3 separate mini-roundabouts, 2,976 inferred T nodes, 552 four-arm nodes, 60 signal nodes and 375 crossing nodes.
- The roadside review rule returns 147, 312 and 485 points at 10, 25 and 50 m. The broader screen returns 606, 832 and 1,090. These are spatial hypotheses only.
- Local run from cache took 11.31 seconds, including 2.96 seconds for analysis. Peak process RSS was 418.6 MiB. All 18 tests passed. The Chromium check exercised 27 layer controls, presets, selection, zoom and thresholds. Hosted Colab execution remains unverified.
- Study coverage, data gaps and sources are in [GEOSPATIAL_METHODOLOGY.md](GEOSPATIAL_METHODOLOGY.md). Location labels alone do not prove district inclusion. Some port and coastal land falls outside the place polygon.
- Next decision is owner review. No merge, 3D regeneration, traffic simulation, infrastructure optimisation or DNN work is authorised by this documentation.

---

# UrbanFlow AI · Project status

Updated 16 December 2026 · Branch `feature/osm-annotation` · Awaiting owner approval

## Phase 0 · Preserved

The baseline is GitHub commit [9cf3d7b](https://github.com/Evangelinee/urbanflow-ai/commit/9cf3d7ba4586d2f92bd1bd4dd5dfb2c39f315ab2). The original city renderer, notebook, OSM snapshot, terrain and geometry code are unchanged. The historical notes below retain the old miniature project numbering. This document adopts the new phase sequence for geospatial analysis.

## Phase 1 · Automated geospatial annotation

Completed on the feature branch. Run `python -m annotation.atlas` to create the maps. See [README.md](README.md) for the method and [CHANGELOG.md](CHANGELOG.md) for changes.

| Result | Interpretation |
|---|---|
| 1.408 km² | Waterfront project rectangle. No claim of administrative coverage. |
| 194 footprints, 197 road centrelines, nine parking polygons | Features in the saved OSM snapshot and matching supplemental response. |
| Two roundabouts | Nine tagged ways form two closed rings. |
| 131 T-shaped junctions | Geometric classification of shared nodes. Not a tagged inventory or a count of distinct named intersections. |
| 36 candidate nodes | Subset within 25 m of a mapped parking polygon. No measured roadside parking, accident or congestion data. |
| Six 2200 × 1580 PNGs, ten GeoJSON layers, an offline HTML map and summary | Saved in output/annotation after a run. Runtime exports remain excluded from Git. |

The original 199 figure uses widened roads. The two additional ways are residential 195072610 and 219870837. Their modelled edges extend into the crop without a centreline segment inside. None of the 197 ways is tagged primary. The 29 trunk and six trunk_link ways use gold.

**Validation.** Fourteen local unit tests passed, including the existing nine. All GeoJSON shapes passed validity and bounds checks. All 17 layer switches, the OSM and combined presets, feature inspection, zoom and fit were tested in Chromium. The notebook restoration and computation cells reproduced the files byte for byte locally. A hosted Google Colab session remains unverified.

**Pending.** Review the geography and candidate rule, then obtain explicit approval before merging. Keep future phases on separate feature branches with focused commits. No traffic simulation, DNN, city animation or additional phase was started. The earlier draft status PR remains separate. This branch carries forward its notes to avoid losing the original audit.

---

## Archived baseline audit · original numbering


**16 December 2026 · Phase 1 · Fujairah waterfront**

The working pipeline produces a miniature from mapped features. The original five-second preview and three later Full HD review images exist. **Full HD animation is awaiting visual approval.** There is no traffic simulator or trained model in this version.

[Baseline commit](https://github.com/Evangelinee/urbanflow-ai/commit/9cf3d7ba4586d2f92bd1bd4dd5dfb2c39f315ab2) · [Checkpoint branch](https://github.com/Evangelinee/urbanflow-ai/tree/checkpoint/phase-1-fujairah-9cf3d7b) · [Site on OpenStreetMap](https://www.openstreetmap.org/#map=16/25.1305/56.3561)

### What is complete

| Stage | Evidence and scope |
|---|---|
| Phase 1 geography | A cached OSM extract, local metre coordinates, shoreline, road surfaces and building geometry. Both versions use the same OSM JSON. |
| Phase 1 original preview | Fujairah_Preview.mp4, 480 × 270, 12 fps, 60 frames, 5 seconds. It used simpler geometry, luminous roads and an overhead orbit. The original run resumed after frame 1. |
| Phase 1 architectural refinement | City_Overview.png, Neighbourhood.png and Street_Closeup.png, each 1920 × 1080. Detailed façades, roof equipment, lane paint, pavements, trees, streetlights, water shading and a separate mountain relief. |
| Validation | Nine unit tests passed in the earlier local run. During this audit all 19 tracked file blobs matched the local working implementation. The saved video and still dimensions were checked without rendering. Hosted Colab execution and a passing remote CI run remain unconfirmed. |

**Version distinction.** The original handoff is in the separate archive Fujairah_Preview_Original.zip at local Git commit `1d9739de8f5279ffdb88b9a3f7018b06c2921a5c` in its bundle. The GitHub checkpoint preserves the refined implementation. Its preview mode uses the newer scene at low resolution. Use the archived original notebook with REPO empty to study the old MP4. The original run was in Linux, then packaged for Colab.

### How the repository fits together

A map supplies points and tags. Python turns points into surfaces. Blender turns surfaces into a lit scene. FFmpeg joins rendered frames when a movie is requested.

| Repository paths | What to look for |
|---|---|
| [extract.py](extract.py), [data/fujairah.json](data/fujairah.json) | Read OSM XML and store selected ways. A way is an ordered list of map points. Each saved row has a way ID, tags and longitude/latitude pairs. |
| [elevation.py](elevation.py), [data/ridges.csv](data/ridges.csv) | Sample the elevation tile into a 194-row × 155-column grid for the western backdrop. |
| [geometry.py](geometry.py) | Convert degrees to metres, cut out the site, identify land, widen road lines and raise building walls. Meshes are lists of points and faces. |
| [detail.py](detail.py), [props.py](props.py), [closeup.py](closeup.py) | Fit windows and trim to wall edges, add street features, reuse meshes, then substitute more detailed plants near the final approach. |
| [scene.py](scene.py) | Blender's Python script builds materials, lights and camera positions and saves frames. |
| [render.py](render.py), [review.py](review.py) | Control batches, validate cached PNGs, enforce the still review step, label images, collect metrics and encode video. |
| [UrbanFlow_AI.ipynb](UrbanFlow_AI.ipynb), [make_notebook.py](make_notebook.py) | Run in Colab or regenerate the embedded source after approved changes. Empty REPO uses embedded files. A public repository URL clones its default branch. |
| [setup_colab.sh](setup_colab.sh), [requirements.txt](requirements.txt) | Install the renderer, fonts, video tools and Python dependencies. |
| [test_phase1.py](test_phase1.py), [.github/workflows/test.yml](.github/workflows/test.yml) | Local tests and GitHub Actions configuration. The workflow runs Python tests, without rendering in Blender. |
| [README.md](README.md), [.gitignore](.gitignore) | Usage instructions and exclusions for generated output, caches and Blender files. |

### What the map actually covers

**Successful download on 15 December 2026**

```text
GET https://api.openstreetmap.org/api/0.6/map?bbox=56.345,25.115,56.37,25.14
```

The bounds are west 56.345° E, south 25.115° N, east 56.370° E and north 25.140° N. The endpoint returned XML. The original run saved it to `/tmp/east` and ran `python extract.py /tmp/east`. The local filter kept ways with a building tag, a highway tag or natural=coastline. It retained building, height, building:levels, highway, width, lanes, natural, tunnel and area. The saved extract has 1,134 ways before clipping.

Earlier map API tests used bbox values `56.35,25.12,56.36,25.13` and `56.335,25.11,56.355,25.13`. The exploratory coastline requests below did not supply the rendered data. Overpass uses south, west, north, east in these parentheses.

```text
https://overpass-api.de/api/interpreter
[out:json];way["natural"="coastline"](25.1,56.33,25.15,56.4);out geom;

https://overpass.kumi.systems/api/interpreter
[out:json];way[natural=coastline](25.1,56.33,25.15,56.4);out geom;
```

**Rendered area.** Only a waterfront neighbourhood is shown. The model excludes Dibba and most of Fujairah city. No old-city, new-city or emirate boundary was queried. The programme converts WGS84 (EPSG 4326) to UTM zone 40N (EPSG 32640). It subtracts the projected centre at 56.3561° E, 25.1305° N, or 435092.1561442974 m east and 2779552.8490456147 m north. The exact local limits are x from −550 to +550 m and y from −640 to +640 m. This gives **1,100 × 1,280 m, or 1.408 km²**, including water. Land occupies 62.48%.

| Tile corner | Longitude E | Latitude N |
|---|---:|---:|
| Southwest | 56.3506747084 | 25.1246967674 |
| Southeast | 56.3615858912 | 25.1247441656 |
| Northeast | 56.3615258026 | 25.1363030396 |
| Northwest | 56.3506135930 | 25.1362556167 |

### Roads and buildings

The archived road index counts ways whose widened surfaces intersect the tile's land before merging. Several ways can form one street. A way whose edge overlaps the land can count even if its centreline lies outside.

| OSM highway tag | Ways |
|---|---:|
| service | 76 |
| residential | 66 |
| trunk | 29 |
| tertiary | 11 |
| unclassified | 7 |
| trunk_link | 6 |
| secondary | 4 |
| **Total** | **199** |

For example, [way 195067090](https://www.openstreetmap.org/way/195067090) has three lanes in the snapshot. The model uses 3 × 3.25 = 9.75 m and widens the line by half that on each side. Explicit widths take priority, followed by lanes, then class defaults. Widths are constrained to 2–30 m. Area highways and explicitly tagged tunnels are excluded. Simplification accounts for the road area difference between preview (135,563 m²) and detailed geometry (135,746 m²).

Both datasets of rendered geometry contain **194 footprint pieces** after clipping. No usable explicit building heights were available in this crop. **31** use mapped storey counts × 3.2 m and **163** use type estimates. Defaults in metres are hotel 22, apartments 16, commercial 12, mosque 10, warehouse 8, garage or shed 3 and other buildings 6.4. A clipped piece is not guaranteed to represent a unique physical building.

### Data locations and reproducibility

| Where | Contents or limitation |
|---|---|
| GitHub data/fujairah.json | Preserved filtered OSM input. SHA-256 `bba373c5849848c852c9ebf9145395192cf09db262f4b325ffd7cd46fbce8c17`. Raw /tmp/east XML is unavailable. A new request may return different data. |
| GitHub data/ridges.csv | Derived 150 m samples from [Mapzen N25E056](https://s3.amazonaws.com/elevation-tiles-prod/skadi/N25/N25E056.hgt.gz). Raw elevation tile is outside version control. The original MP4 used no elevation data. |
| Original archive, original/output/b9664d57e82b635f/preview/ | Original scene.json, last pending.json, 0001.png through 0060.png and city.mp4. The original/Fujairah_Preview.mp4 copy has SHA-256 `06ea4e90a7c3fa74383e6c4c08b7e652c95e25db849423f80df9ec6c0aafc003`. |
| Original archive, documentation/ | Commands.md, Road_Ways.csv and Rendered_Boundary.geojson were prepared later for learning. They were not inputs to Blender. |
| UrbanFlow_AI_FullHD.zip, Review/ | The three labelled stills and metrics.json. These are external deliverables, not files stored on main. |
| Runtime output/&lt;digest&gt;/review or full | Generated scenes, pending frame lists and PNGs. Colab can persist them in MyDrive/UrbanFlow-AI. Completed PNGs are checked by dimensions and decoding. An interrupted batch can resume. |

The installation targets Python 3.12, Shapely 2.1.2, pyproj 3.7.2, Pillow ≥10, NumPy, Blender 4.3.2 with bundled bpy and mathutils, FFmpeg with libx264 and drawtext, and DejaVu Sans. NumPy is used but not separately pinned. System libraries and the Blender checksum are in setup_colab.sh. No complete environment lock or persistent .blend file was saved.

### Rendering and evidence

Both runs used headless Blender Cycles on CPU and AgX at 100% resolution. One Blender unit represents 100 site metres.

- **Original MP4** used an orthographic lens, a 19°–51° orbit, radius 24 scene units, height 16–18, orthographic scale 19.6–18.8–19.6, up to 16 samples, one light bounce and no denoising. FFmpeg encoded H.264 CRF 16 in yuv420p.
- **Current review** uses perspective, 8–48 adaptive samples, threshold 0.042, a 1.12-pixel filter, two bounces and ambient occlusion after the first bounce. Denoising, depth of field and motion blur are off. The camera eases between the anchors below. Coordinates are local metres, with z pointing up.

| Frame | Camera position | Aim | Lens | Render and save | Peak Blender RAM |
|---|---|---|---:|---:|---:|
| 1 · overview | (1860, −760, 1150) | (−15, 0, 5) | 35 mm | 31.09 s | 838 MiB |
| 76 · neighbourhood | (105, −97, 112) | (−162, 50, 13) | 48 mm | 30.22 s | 851 MiB |
| 150 · street | (−166, −48, 3.4) | (−181, 53, 19) | 32 mm | 52.01 s | 844 MiB |

The figures come from saved metrics, excluding geometry preparation and startup. Peak RAM is the process high-water mark. The first two views used 26 meshes with 506,706 stored triangles. The street view used 28 with 517,528. Reusing meshes accounts for approximately 1.65–1.97 million triangles when all placements are counted.

### Limitations and next decisions

1. **Finish Phase 1 validation.** Review the three stills and verify a hosted Colab run. The proposed 1920 × 1080, 30 fps movie would cover 150 frames in five seconds at H.264 CRF 16. The notebook defaults to approval off. Check intermediate camera clearances, visible detail changes at frame 110 and flicker when animation is approved. A still cannot demonstrate motion quality.
2. **Check geography before analysis.** Only closed building ways are extruded. Missing coverage, relation-only footprints and bridge levels can affect accuracy. Road markings, façades, lamps and planting are artistic assumptions. Streetlight pools are computed textures. The waterfront stays flat. The separate mountain display compresses east-west, north-south and height by factors of 0.095, 0.18 and 0.21 respectively, with a −33 m display offset. Do not use it to infer gradients.
3. **Future mobility work remains unimplemented.** The road shapes are joined visual surfaces. Names, original node IDs and turn restrictions are absent. A routable network, demand data, validation measurements and defined infrastructure constraints are needed before microscopic simulation or evaluating interventions. No weighted DNN, training dataset, simulator or cost comparison exists yet.

### Change control for subsequent phases

Keep the checkpoint at its recorded commit. Start each phase on a separate feature branch from the latest approved main. Make focused commits that describe the change, update this status file, and report tests and limitations in the pull request. Request the project owner's explicit approval before merging. Approval to merge documentation does not authorize an animation render or a later project phase.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Terrain via [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) and NASA SRTM. Retain [terrain attribution](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) and map credit when sharing.

