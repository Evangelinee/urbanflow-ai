## Phase 3B · Fujairah Mall traffic visualization

Use the Phase 3 setup below with FFmpeg (libx264) and DejaVu Sans. From the project root run

```sh
python -m pilot.scenarios
python -m pilot.visual
python -m unittest
```

[Scenario results](outputs/traffic/comparison.csv) and [stop density](outputs/traffic/queues.png) are included. Regenerate outputs/traffic/Fujairah_SUMO.mp4 locally. The video shows high demand seed 43 from seconds 450–540 at 5×. Half-second SUMO positions are interpolated for 30 fps. Lights follow the fixed program, and E89 vehicles disappear under F19. The view excludes some approach traffic.

Three scenarios scale synthetic arrivals by 0.5, 1 and 1.7. Each uses seeds 17, 29 and 43. The six original paths gain two slip-road movements (120 vehicles/hour each) and a westbound approach to mall service way 502489879 (90/hour, assumed one lane and 20 km/h). The western approach way 810250206 uses lanes centred on its mapped line to avoid an oversized inferred split. Lane placement is approximate. No parking search, individual bay use, pedestrian interactions or field calibration. Random streams are now separate by movement so the medium scenario differs from Phase 3A.

Trips include clearance. Waiting is mean SUMO waitingTime per completed trip. The peak lane queue is the largest single SUMO lane queue in metres including clearance, which can omit spillback onto upstream links. Stopped counts use speeds under 0.1 m/s across the network during the first 900 seconds. Each map cell sums stopped vehicle-seconds divided by three over those same intervals. XML files in outputs/traffic are overwritten for each run. The last configuration replays high demand seed 43.

## Phase 3 · Fujairah Mall SUMO pilot

[Waiting chart](outputs/pilot/waiting.png) · [Seed results](outputs/pilot/results.csv)

From the repository root on Linux with Python 3.12 and DejaVu Sans installed, run

```sh
python -m pip install -r annotation/requirements.txt -r pilot/requirements.txt
python -m pilot.run
python -m unittest
```

Replay the final seed with `sumo-gui -c outputs/pilot/mall.sumocfg` on a desktop with SUMO 1.29.0. The configuration needs cars.rou.xml and mall.net.xml in the same folder. In Colab prefix shell commands with ! and use the headless run. Tested locally only.

The six ordered paths in pilot/run.py use OSM way IDs, lane tags, projected geometry and Phase 2 directed segments. Splits occur at shared nodes and four mapped signal points. Only straight movements are connected. E89 goes under F19 and shares just the outer entry and exit nodes with surface routes. SUMO infers lane connections and internal priorities. F19 has mapped 60 km/h limits. Assumed missing speeds are 80 km/h on the tunnel corridor and 50 on the frontage roads.

This is an uncalibrated experiment. No field counts or signal plans were supplied. Each direction receives independent exponential arrival gaps for 900 seconds at 900 cars/hour on the bypass and 600 on each other approach. Seeds 17, 29 and 43 start empty. Default SUMO passenger vehicles have up to 900 extra seconds to clear. The step is 0.5 seconds. A hypothetical 90-second cycle gives 36 seconds green, 3 yellow and 51 red with perpendicular approaches offset by 45 seconds. Turns, pedestrians, parking manoeuvres and mall access demand are excluded.

The runner rejects unexpected connections, missing trips and reported collisions, with teleportation disabled. Per-seed means cover travel duration, stopped time, time lost against desired speed and departure delay. Chart means weight each seed by completed trips. Detailed XML is replaced per seed. Only the final replay and aggregate results are committed. Collect approach counts, observed travel times, turn shares and signal phases before drawing conclusions about real congestion or safety.

Road data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL.

## Phase 2 · Connectivity audit

After installing annotation/requirements.txt run `python -m city.audit` from the repository root. This recreates [the map](outputs/network/connectivity.png), audit.json, restrictions.csv, edges.csv and transitions.csv in outputs/network. Edge numbers start at zero after the CSV header. Follow next_state to state to respect three restrictions that depend on the previous road. An edge with no outgoing transition ends a trip. Distances are metres. No speeds or traffic flows are assumed.

The snapshot supports only_straight_on, no_right_turn and no_u_turn. Immediate reversals are suppressed everywhere, including dead ends. An only rule whose required exit leaves the graph stops travel on that approach. The largest strongly connected group contains 29,737 directed edges. Each can reach the others through permitted transitions. Cyan wins when opposite directions differ. Gold can include dead ends, clipped roads and one-way approaches. Red markers may overlap. These colours express connectivity only.

Of 165 regional relations, 148 have matching paths. Nine via nodes fall outside the city. Inside, relations 13257234, 13257235, 17638292 and 17638301 cross the cut line. Relations 20203583–20203586 involve construction. Inspect these before extending coverage. The export models static rules in this snapshot and is unsuitable for navigation.

## Phase 2 · Road network

Install annotation/requirements.txt and run `python -m city.network` from the repository root. Each row in outputs/network/edges.csv describes one direction between consecutive OSM points. Two-way streets appear twice. Match to_id to from_id to follow connected edges. Coordinates are WGS84 and length uses local metres. Only whole segments inside the city are retained, so boundary crossings can leave gaps. The export filters explicit private or prohibited access and skips unknown one-way values. It omits turn restrictions, conditional rules and demand. Use for inspection only. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL.

# UrbanFlow AI · Fujairah City atlas

**Revised Phase 1** uses [way 872858707](https://www.openstreetmap.org/way/872858707), the OSM settlement polygon tagged place=city. Area 65.054 km². No administrative limits are implied. The former waterfront renderer and atlas are preserved below.

- [Reproduction notebook](Fujairah_City.ipynb) · [Method and limitations](GEOSPATIAL_METHODOLOGY.md) · [Project status](PROJECT_STATUS.md)
- [City boundary](data/boundaries/fujairah/city.geojson) · [Collection request log](data/raw/fujairah/manifest.json) · [Settings](city/config.json)

### Run locally

Use Python 3.12 on Linux with libcairo2 and fonts-dejavu-core. From the repository root run

    python -m pip install -r annotation/requirements.txt
    python -m city.extent
    python -m unittest -v
    python -m city.run
    python -m city.validate

Use the default configuration for the published regression counts and graphic captions. The existing annotation requirements include pyproj, Shapely, Pillow and CairoSVG. Geometry calculations use the embedded UTM 40N projection. The cached inputs are sufficient. Do not refresh for historical reproduction.

Open outputs/interactive/Fujairah_City.html locally. Try the OSM preset, switch to Combined and choose 10, 25 or 50 metres. Click a site to inspect the IDs and measured proximity. The red subset omits nodes inside or touching parking polygons and service-only junctions. These sites require field investigation. No recorded conflict is implied.

Generated maps go in outputs/maps and portrait graphics in outputs/screenshots. The GeoJSON and inventory folders are outputs/geojson and outputs/statistics. Generated candidate data is copied to data/annotations/fujairah. Metro-scale map files remain outside Git. The bundled study snapshot is data/processed/fujairah/osm.json.xz. The earlier atlas remains available with python -m annotation.atlas or the waterfront setting in city/config.json. Its separate output/annotation directory is untouched.

Data and Standard map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.

---

# UrbanFlow AI · Fujairah waterfront

## Phase 1 · Geospatial annotation

Open [Fujairah_Annotation.ipynb](Fujairah_Annotation.ipynb) in Colab for the 2D atlas. The older UrbanFlow_AI.ipynb below runs the architectural pipeline. The two notebooks have different jobs.

### Run locally

With Python 3.12, Cairo and DejaVu fonts on Linux, run from the repository root.

    python -m pip install -r annotation/requirements.txt
    python -m unittest -v
    python -m annotation.atlas
    python -m annotation.validate

Open output/annotation/Fujairah_Interactive.html in a browser. The HTML contains the geographic layers and reference image. No server or API token is required. Switch between OSM and Combined, pan, zoom and click a feature for IDs, source tags or the candidate distance. The map scale follows zoom. The output directory also holds six PNG plates, summary.json and the ten files in geojson/. Regenerate the self-contained notebook with python -m annotation.notebook after changing inputs or code. Runtime products stay out of Git.

### Follow one feature through the code

1. The original data/fujairah.json records road lines, building outlines and the coast. The new annotation/supplement.json restores the node IDs needed to tell a real connection from a simple crossing on the screen. It also restores names, junction tags and parking polygons. A separate 16 December 2026 response to the [same OSM API request](https://api.openstreetmap.org/api/0.6/map?bbox=56.345,25.115,56.37,25.14) exactly matched the saved JSON after applying extract.py. The original temporary XML remains unavailable. The matched supplement is sufficient to reproduce these results. Running python -m annotation.supplement PATH_TO_XML is optional and rejects changed baseline data.
2. annotation/layers.py reuses geometry.py. The map centre is 56.3561° E, 25.1305° N. In UTM 40N the rectangle spans ±550 m east-west and ±640 m north-south. It contains 879,681 m² of land and 528,319 m² of water. The clipped shoreline totals 3,161 m, including harbour structures. The saved GeoJSON uses WGS84 longitude then latitude. boundary.geojson represents the project cut, not a city boundary.
3. A road way is one OSM line, sometimes only part of a street. Line counts are 29 trunk, six trunk_link, zero primary, four secondary, 11 tertiary, 64 residential, 76 service and seven unclassified. The visual road buffers touch two more ways. The project covers parts of Corniche Road, Al Gurfa Road, Al Nakheel Road, Al Muntazah Road and King Fayssal Road. The saved suburb label points for Ghalala, Owaid and Al Gurfaa are respectively 71 m, 217 m and 1,048 m outside the rectangle. These points do not delimit neighbourhoods. No neighbourhood polygons verified full or partial inclusion. Dibba, inland Fujairah and the rest of the emirate lie outside this waterfront study.
4. Roads carrying junction=roundabout are joined into two rings. A T node must connect three distinct immediate neighbours, with a through angle of at least 150° and the other two angles in 55°–125°. Roundabout nodes are excluded. Curved streets, divided roads and short segments can change classification. This counts nodes individually.
5. For each inferred T, measure straight-line distance to the nearest closed amenity=parking way inside the tile. Red means at most 25 m, an exploratory threshold. Each candidate retains the parking ID, node ID and distance. A proximity hit does not imply access, curb parking, a safety issue or illegal behaviour. Parking relations, untagged spaces and occupancy are outside this analysis.
6. annotation/atlas.py renders precise SVG paths as PNGs using CairoSVG. The first sheet retains the original OSM Standard colours inside a dark frame. The five thematic sheets use a dark palette. The fixed annotation/osm_standard.png is a cropped and aligned zoom-17 OSM Standard view, not part of the old video. It is included to avoid repeat tile requests. Its raster alignment is approximate. Spatial calculations always use the vector data.

Map data and Standard cartography © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). OSM data and derived geographic databases are available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Retain attribution on shared maps. See [PROJECT_STATUS.md](PROJECT_STATUS.md) and [CHANGELOG.md](CHANGELOG.md).

---

## Earlier architectural miniature documentation

# UrbanFlow AI · Fujairah at dusk

Phase 1 builds an architectural miniature from mapped features. The default output is a review set of three independently rendered Full HD PNGs. It does not generate a movie on first run. No image generation models, traffic engines or neural networks are involved.

## Run in Google Colab

1. Open the [Colab notebook](https://colab.research.google.com/github/Evangelinee/urbanflow-ai/blob/main/UrbanFlow_AI.ipynb). A standard Linux CPU runtime works with the scripts. The hosted runtime itself still needs verification.
2. Leave REPO empty to restore the scripts and geographic snapshots embedded in the notebook. Enter https://github.com/Evangelinee/urbanflow-ai.git to clone the current default branch instead. Review the code before running. USE_DRIVE mounts Google Drive for persistent checkpoints under MyDrive/UrbanFlow-AI. Set it to False only for temporary storage.
3. Run the notebook with APPROVE_FULL set to False. Setup installs FFmpeg, fonts and Python dependencies and checks the official Blender 4.3.2 archive against its SHA-256 digest. The Python host builds geometry while Blender uses its bundled Python and NumPy. The first run downloads Blender and can take several minutes.
4. Open City_Overview.png, Neighbourhood.png and Street_Closeup.png at their native size. Inline notebook displays are scaled only for presentation. Check water, fine edges, roof detail and the road surface. Compare with the [mapped site](https://www.openstreetmap.org/#map=16/25.1305/56.3561).
5. Only after visual approval, enable the last cell to render up to ten missing frames per execution. Repeat that cell to finish. After a runtime reset, rerun setup using the same source and Drive account. Do not launch simultaneous writers against the same folder.

## Local reproduction

Use Linux, Python 3.12, Blender 4.3.2 on PATH, FFmpeg with libx264 and drawtext, and DejaVu Sans. Run from the project root.

    python -m pip install -r requirements.txt
    python -m unittest -v
    python render.py --mode review

The path output/<digest>/review contains raw numbered PNGs, attributed delivery PNGs, per-frame JSON, metrics.json and a geometry snapshot. A single-frame trial can use --limit 1. Run the same command without the limit to finish the review. To use persistent storage pass --root PATH consistently. An optional 480 × 270 timing test remains accessible with --mode preview. It cannot satisfy the Full HD gate.

The later animation command is python render.py --mode full --approve --limit 10. The renderer requires all matching review images and the explicit flag. It reuses the three raw checkpoints at frames 1, 76 and 150. The five-second output is 150 frames at 30 fps, H.264 CRF 16, YUV 4:2:0. FFmpeg overlays credit during encoding. Its call happens only after every expected frame decodes at the required dimensions. Interrupted frame writes leave a disposable working.png. Completed frames are renamed into place. Corrupt or mismatched frames are re-rendered. Scene scripts, source snapshots, settings and requirements determine the cache key. Use another root when changing Blender builds.

## What changed and why

The original 480 × 270 preview had one sixteenth of the pixel count of Full HD. A distant orthographic camera made façades occupy a handful of pixels. Uniformly emissive roads hid asphalt and shadows. Solid walls lacked openings, roof edges and scale references.

- **Geometry.** The original projection, clipping, coastline partition and footprint triangulation remain in geometry.py. detail.py fits window bays to each oriented wall, adds frames, sills, awnings, parapets, balconies, rooftop access blocks and vent housings where space permits. Building materials vary by OSM way ID. The deterministic placement seed is 2407.
- **Roads.** The map's centreline buffers are merged before paving to retain junctions and circular roads. Paint follows centreline tangents. The boundary-distance test suppresses some junction dashes. Width uses an explicit value, then lanes times 3.25 m, then a class estimate of 4–12 m. Width is clamped to 2–30 m. Pavements exclude building footprints. Kerbs, palms and lamps follow offsets. Markings, landscaping and street furniture are illustrative. No new roundabout was invented.
- **Memory.** Materials batch static mesh faces. props.py shares tree, palm and lamp meshes across 2,265 placements. Near the boulevard, closeup.py substitutes higher-detail fronds and foliage at frame 110. Check that transition during later motion review. Most window geometry away from the approach uses single faces. The renderer limits bounces, avoids volumetrics and keeps reproducible CPU settings.
- **Lighting.** Headless Cycles supplies ray-traced sun shadows and glossy reflections. Principled BSDF materials use roughness, metallic response and noise-based normal variation. Fast GI substitutes ambient occlusion after one bounce, with a 5.5 m radius at site scale. Streetlight positions drive a deterministic 2,200 × 2,560 falloff texture. This avoids hundreds of noisy sampled lights. Pools of light are an approximation without independent lamp shadows. The water combines a ripple bump, glossy response and a procedural dusk band driven by the reflection direction.
- **Camera.** The perspective camera moves between three eased position, aim and focal-length anchors. The lenses are 35, 48 and 32 mm. The street camera sits 3.4 m above the site. Depth of field and motion blur are off. Rendering uses 100% of 1920 × 1080 with 8–48 adaptive samples, a 0.042 noise threshold, two bounces and a 1.12-pixel filter. Denoising is off to retain fine edges and support builds without OpenImageDenoise. Some shadow noise and repeating façades remain possible.
- **Performance.** Review metrics time the Blender render and PNG save, excluding startup, geometry preparation and final lettering. Peak RSS is the Blender process high-water mark through that frame. It includes earlier frames in the same batch. Triangle counts include triangulated quads. The expanded count includes repeated instances, unlike stored mesh counts. Timing varies with available CPU and scene coverage.

## Geographic scope and uncertainty

The snapshot from 15 December 2026 covers a wider area than the 1,100 × 1,280 m waterfront model. extract.py filters [OSM XML](https://api.openstreetmap.org/api/0.6/map?bbox=56.345,25.115,56.37,25.14). Each record contains a way ID, selected tags and ordered longitude/latitude coordinates. UTM zone 40N (EPSG 32640) is centred at 56.3561° E, 25.1305° N. One Blender unit represents 100 metres in the city. OSM directed coastlines put land to their left. The rendered land fraction is 62.48%. The default full-detail road area is approximately 135,746 m².

The 194 rendered footprint parts have no usable explicit heights. 31 have floor counts multiplied by 3.2 m and 163 use building types. Explicit valid height tags in metres or feet take precedence when available. Defaults in metres are hotel 22, apartments 16, commercial 12, mosque 10, warehouse 8, garage or shed 3 and other buildings 6.4. The silhouette is an estimate. Only closed building ways are extruded. The 4 m² area cutoff and 0.08 m simplification retain small features while omitting tiny fragments. Relation-only footprints, bridge decks and underground roads are outside this model. Unmapped areas can appear empty.

elevation.py reads [N25E056](https://s3.amazonaws.com/elevation-tiles-prod/skadi/N25/N25E056.hgt.gz) from AWS Terrain Tiles. It samples a 150 m UTM grid west of the coast. The city platform remains level. A separate relief behind its western edge compresses east-west distances by 0.095, north-south by 0.18 and heights by 0.21, with a -33 m display offset. This is scenic context, unsuitable for road grades or flood analysis.

To refresh intentionally run python extract.py and python elevation.py. Either accepts a local source file as its argument. Keep the snapshots unchanged for repeatable comparison. Run python make_notebook.py after modifying the scripts or data to regenerate the embedded copy. Commit changes alongside the notebook. Unit tests cover extraction, projection, coastline direction, height priority, mesh integrity, terrain, damaged checkpoints, approval and timing. They do not assess photorealism or guarantee that every intervening camera position is clear.

## Credits

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The filtered database and embedded copy are available under ODbL 1.0. Terrain data via [Mapzen Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/) and NASA Shuttle Radar Topography Mission (SRTM). See [source credits and attribution](https://github.com/tilezen/joerd/blob/master/docs/attribution.md). Share the labelled PNGs and retain these links with published outputs.
