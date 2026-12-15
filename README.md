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
