# Fujairah City · How the atlas was made

16 December 2026, UAE · UrbanFlow AI · Revised Phase 1

## 1. Identify the place before downloading features

The user selected [OSM way 872858707](https://www.openstreetmap.org/way/872858707) near Fujairah Mall. An OSM way is an ordered list of node IDs. A node stores one longitude and latitude. The screen centre is just a viewing position. The complete way determines the study area.

The starting Overpass query returned HTTP 503 during collection.

```overpass
[out:json][timeout:180];
way(872858707);
out body;
>;
out skel qt;
```

The working direct requests returned XML.

- https://api.openstreetmap.org/api/0.6/way/872858707/full
- https://api.openstreetmap.org/api/0.6/way/872858707/14

[city/extent.py](city/extent.py) checks the current way against the archived version. Both are version 14, changeset 190094708, edited 2026-10-06T14:29:33Z. All 229 references, including the closing repeat, and all tags match. The most recent node edit was 2025-01-01T17:34:10Z. No intervening node displacement is evident. The ring closes and passes Shapely validity checks. The name is Fujairah City (مدينة الفجيرة) and the tag is place=city. There is no administrative boundary tag. This is the selected settlement outline. No alternative geometry or buffer replaced it.

## 2. Coordinates and coverage

Longitude comes first in the GeoJSON. The WGS84 bounding box is west 56.2775959, south 25.0992973, east 56.3778419, north 25.1989877. [city.geojson](data/boundaries/fujairah/city.geojson) contains the exact ordered coordinates and IDs. The rectangle only guides data retrieval. All analytical geometry is intersected with the actual projected polygon.

The original geometry.local function projects EPSG 4326 to UTM zone 40N (EPSG 32640), then subtracts the same local origin as the waterfront model. Metres make distance and area meaningful. Measurements use planar UTM. The polygon is 65.053628 km² with 46.834876 km perimeter. The projected centroid converted back to WGS84 is 25.1469749° N, 56.3253452° E. The area is 46.20 times the old 1.408 km² rectangle. Only 0.801079 km² of that rectangle lies inside the city place polygon. The difference includes parts of the harbour and waterfront. Neither outline was moved to force containment.

Evidence of historic, retail and coastal coverage includes Fujairah Fort (way 195209154), Fujairah Mall (535216190), LuLu Mall (315470866), Century Mall (195279485), and parts of the Corniche and port. OSM does not establish complete Old/New Fujairah district coverage or construction dates for these features. The E89 and F19 ways meet the mapped mall frontage. The close-up is centred at local x −4,000 m and y −878 m. No assumption of motor vehicle connectivity is made just from crossing lines.

The included suburb label points are Al Faseel, Al Gurfaa, Al Hilal, Al Ittihad, Al Mahatta, Al Sharia, Al Sharia 1, Anajaimat, Ghalala, Haleefath, Ishwais, Madhab, Merashid, Owaid, Rughaylat, Rumaila, Safad, Seh Al Rahi and Town Center. The Sakamkam town label and Fujairah Free Zone and Port of Fujairah locality labels also fall inside. The White Village, 16 buildings and Twin Towers polygons intersect. Assawda touches the edge by only about 97 m², which is insufficient evidence to describe the town as included. Al Heel and Al Farfar polygons and the Yabsa and Fujairah Oil Terminal labels are outside. Dibba is well beyond the study bounds. A label inside the polygon does not establish inclusion of its whole neighbourhood. See outputs/statistics/place_check.csv, where True indicates a covered point or any positive polygon overlap.

## 3. Retrieve once, reuse the snapshot

[city/fetch.py](city/fetch.py) expands the reference box by 0.003° for context and partitions it into 16 requests. The [manifest](data/raw/fujairah/manifest.json) records every exact GET URL, UTC retrieval timestamp and SHA-256. The original acquisition ran between 22:15 and 22:18 UTC on 15 December, or 02:15–02:18 on 16 December in Dubai. Each tile used https://api.openstreetmap.org/api/0.6/map?bbox=west,south,east,north. The resulting XML contains nodes, ways and relations. Tile responses are sequential, so they need not be a transactionally simultaneous snapshot.

[city/prepare.py](city/prepare.py) checks the hashes and keeps the latest version seen for each element type and ID. Its compressed JSON retains relevant tags, coordinates, way node lists and relation members while excluding contributor-account metadata. There are 56,295 nodes, 8,775 ways and 200 relations in that selected input before clipping. The full XML tiles are excluded from Git. The portable snapshot in data/processed/fujairah/osm.json.xz and saved way XML are sufficient for offline processing. Refresh only in a separate working copy by running python -m city.fetch followed by python -m city.extent and python -m city.prepare. Cached responses are reused. A fresh download may change timestamps, tags and counts. A version change requires a new boundary review.

XML is the API's nested text format. JSON here stores dictionaries and lists. GeoJSON is JSON with standard geometry and feature fields for GIS software. YAML is used for repository automation such as the test workflow. It contains no map coordinates for this project.

## 4. Clip and classify

[city/analyse.py](city/analyse.py) uses the existing helpers in geometry.py and annotation/layers.py. Building and parking rings are repaired if needed and clipped. Multipolygon relations assemble outer rings, subtract inner rings and suppress repeated outer members. Counts refer to source features with retained area. One feature can have multiple pieces. No height or floor count is imputed in this atlas. Source tags, versions, IDs and parent relation IDs travel with the exported features. Missing tags are absent from properties or blank in CSV. A representative point in CSV locates a feature and does not replace its geometry.

The city coastline is split at the polygon edge. The coastal trace partitions an expanded local box. The connected western face identifies the mainland, then mapped inland water is removed. Study water is the remaining area. Only 10.625 km of mapped coastline is inside this particular shape. This method assumes the west mainland and east sea arrangement, and may miss small offshore islands or unmapped water. It is unsuitable for tides or surveying. The 46.835 km project perimeter is a different measurement.

Roads include the inherited drivable classes and their links. Footways, tracks, paths, proposed roads, construction and highway areas are excluded from motor road totals. Mapped pedestrian crossing ways are reported separately. Parking aisles are a subset of service roads. Link ways appear separately in road_classes.csv. Each retained centreline way is counted once. Splitting at original way ends, shared nodes of degree other than two, and polygon cuts yields 8,584 line segments. Length is the sum of clipped lines. Divided roads contribute both carriageways. One-way direction, restrictions and private access are attributes only. These lines are not a validated routing graph.

## 5. Decide what counts as a junction

Think of node IDs as graph vertices and consecutive pairs as edges. Two lines crossing visually without a shared ID have no connection. For each interior node, count distinct adjacent IDs before clipping. Exclude roundabout nodes, mismatched layer/bridge/tunnel states and higher-degree cases. Missing grade metadata can hide real grade separation. Consistent road sections on a bridge remain connected to their own shared nodes.

Use atan2 of the north and east coordinate differences to obtain bearings. For three arms the largest smaller angle between two arms must be at least 150° and the other angles 55°–125°. For four arms the smallest circular gap must be at least 20°. These are geometric tests, not official junction tags. Y-shaped, irregular or compound intersections may be missed. Separate nodes of a divided intersection are not clustered. Tagged roundabout ways are joined into closed rings with centres inside the polygon. Mini-roundabout nodes are counted separately. Signal and crossing nodes are raw mapped counts, not distinct controlled intersections or unique physical crosswalks. Never add node and way crossing counts together.

## 6. Screen for follow-up, not incidents

For each T or four-arm node, the spatial index finds the nearest clipped amenity=parking polygon. The distance is the shortest horizontal point-to-polygon distance in metres. It is zero inside a lot. No street-network distance, entrance direction, barrier, visibility, crash record or roadside parking observation enters the calculation.

| Maximum distance | All nearby nodes | Roadside subset |
|---|---:|---:|
| 10 m | 606 | 147 |
| 25 m | 832 | 312 |
| 50 m | 1,090 | 485 |

To reduce parking-lot internal connections, the red subset excludes zero distance and nodes connected exclusively to service ways. A remaining node must have at least one non-service arm. The GeoJSON includes the entire 50 m screen with a roadside boolean, exact distance, parking ID and junction node ID. Thresholds are cumulative and configurable in city/config.json. A red point is a potential site for field investigation. It cannot establish parked vehicles, obstruction, an accident hotspot or a causal effect on congestion.

## 7. Render and validate

[city/reference.py](city/reference.py) overlays the actual polygon on a fixed OSM Standard view from 16 December 2026. Source tiles at zoom 14 covered x 10752–10758 and y 7005–7011 via https://tile.openstreetmap.org/{z}/{x}/{y}.png for this single reference view. The saved 1,400 px square was aligned to the projected site on a 100 px mesh at 9 m per pixel. Its source cartography is a contemporary reference rather than historical v14 imagery. Use vectors for exact measurements. Reusing city/standard.png avoids repeat requests.

[city/plates.py](city/plates.py) draws the other nine print plates at 3840 × 2880 using projected geometry. Portraits are separately composed at 2160 × 2700 and reduced to 1080 × 1350 for sharp edges. The standard sheet is 2160 × 1500. Line widths and symbols are visual encodings, not measured road widths. The mall view is a detail window. The other sheets retain the city crop. The offline SVG in city/dashboard.py reuses the previous viewer controls. Select features to inspect available tags and toggle optional layers independently. The dashboard starts at 25 m. The mapped road data has no in-polygon motorway or motorway_link segments under the chosen classes.

[city/export.py](city/export.py) produces WGS84 GeoJSON and CSV inventories. [city/run.py](city/run.py) records wall time and process peak RSS on Linux. The measurement excludes downloads, preprocessing, setup and independent validation. Run python -m unittest -v and python -m city.validate to check the geometry, thresholds, output dimensions and inventories. The Colab notebook runs the same steps. The snapshot can support future road graph validation and a later comparison of interventions. Training a model would require defined outcomes, measured demand and independent evaluation data. No traffic or model predictions were generated here.

Map data and Standard cartography © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The geographic data and derived databases are available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Keep attribution when sharing.
