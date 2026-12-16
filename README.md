# UrbanFlow parking study

How does the location of a parking stop affect traffic approaching a road split? This study uses OpenStreetMap road geometry and simulated traffic in SUMO.

## Findings

The study required a 12-second stop at least 50 m before the split. Two locations qualified. At 60 m, the average peak queue was 32 m, compared with 60 m at the 120 m location. Average waiting time was about 13.2 seconds at both. The shorter queue helped the 60 m option earn the lower overall score (0.934 versus 1.012).

## Strengths and limitations

Each comparison used the same vehicle arrivals across five scenarios at three demand levels. Two sets of five runs contained collision warnings. Excluding both sets kept the remaining 80 runs comparable.

The simulation represented parking as a temporary lane blockage. It did not measure actual parking manoeuvres or pedestrian safety. Local traffic counts and observed stopping times are needed before recommending a site.

## Reproduce the study

From the repository root on Linux with Python 3.12, run the following in a fresh virtual environment. Skip the parking command to reuse the [saved runs](outputs/parking/runs.csv).

```sh
python -m pip install -r mobility/requirements.txt
python -m mobility.parking
python -m mobility.model
python -m unittest test_mobility
```

[Study methods](mobility/METHODS.md) · [Scoring rules](mobility/policy.json) · [Results](outputs/parking/evaluation.json) · [Map preparation](GEOSPATIAL_METHODOLOGY.md)

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL.
