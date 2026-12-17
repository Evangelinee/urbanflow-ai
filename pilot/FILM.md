# Signal and lane sensitivity study

From the repository root on Linux with Python 3.12, FFmpeg, DejaVu Sans and the cached city snapshot, run

```sh
python -m pip install -r mobility/requirements.txt opencv-python-headless
python -m pilot.compare
python -m pilot.film
```

The comparison.csv in outputs/film records all 18 SUMO runs. The 24-second silent film replays seconds 450–480 of seed 17 at 5×. Captions are fixed to this experiment. Each scenario uses high synthetic demand with identical arrivals for seeds 17, 29 and 59. Mean waiting is weighted by completed trips after clearance. The throughput count ends at second 900. Each direction receives half a cycle minus nine seconds green and three seconds amber. The extra lane on way 810250206 is hypothetical. SUMO reported a 20.45 m junction shape offset at the western split in three-lane variants. Verify feasibility and geometry before interpretation. No timing plan is field calibrated.

The film uses orthographic projection, interpolated SUMO traces, schematic tunnel occlusion and fixed signal schedules. Buildings use mapped footprints and integer height tags or illustrative 6–14 m heights. Lighting, markings and facade details are decorative. The DNN is independent of this experiment. Map data © OpenStreetMap contributors, ODbL, https://www.openstreetmap.org/copyright.
