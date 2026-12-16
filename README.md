# UrbanFlow parking study

A driver stops to park just before a road splits. Cars behind may have to wait or change lanes. Would moving the stop farther upstream shorten the queue?

![Schematic of a blocked lane and simulated mean peak queue lengths of 32 m and 60 m](docs/figure.svg)

## Simulation results

The experiment required a 12-second stop at least 50 m before the split. Two of five scenarios met those [study rules](mobility/policy.json). Moving the stop from 60 m to 120 m nearly doubled the average peak queue, while average waiting time barely changed.

| Distance before split | Mean approach wait | Mean peak queue | Hard braking events per run | Weighted score ↓ |
|---|---:|---:|---:|---:|
| 60 m | 13.21 s | 32.02 m | 65.1 | 0.934 |
| 120 m | 13.20 s | 60.04 m | 63.5 | 1.012 |

The 60 m option scored better overall, although it had more hard braking events. The score combines scaled waiting time (40%), queue length (30%), hard braking (20%) and short time-to-collision events (10%). These weights reflect study priorities. They cannot establish which design is safer.

[All five scenarios](outputs/parking/evaluation.json) · [Individual runs](outputs/parking/runs.csv) · [Traffic demand comparison](outputs/traffic/comparison.csv)

## How the study works

```mermaid
flowchart TD
    A[OpenStreetMap roads and turn rules] --> B[Build the local road network]
    B --> C[Run matched SUMO simulations]
    D[Generated vehicle arrivals] --> C
    E[Five parking scenarios] --> C
    C --> F[Check trips and collision warnings]
    F --> G[80 runs in 16 matched groups]
    G --> H[Score simulated outcomes]
    H --> I[Compare eligible locations]
    G --> J[Predict four traffic measures]
    J --> K[Compare predictions with scenario averages]
    style C fill:#15334b,color:#fff,stroke:#67dcce
    style G fill:#15334b,color:#fff,stroke:#67dcce
```

Each group used the same vehicle arrivals across all five cases. Three demand levels and six random seeds produced 90 runs. Two groups had collision warnings, so the analysis excluded all ten runs in those groups to preserve matched comparisons.

The location ranking uses SUMO measurements directly. A separate neural network predicted the four measures from demand, stop location and duration. It reduced weighted prediction error by 0.85% against a simple average on held-out arrival patterns. That small gain says little about performance on a new street.

## Lessons from working with GPT-6.3 S

The most useful coding checks came from questioning assumptions. Two roads can cross on a map without connecting. Checking road levels and allowed turns helped [match 148 of 165 turn restrictions](outputs/network/audit.json). The remaining 17 need review.

Another lesson came from comparing parking layouts. Changing a stop from 12 to 6 seconds tests how long a lane is blocked. It cannot establish whether angled parking works better than parallel parking.

## Limitations and next steps

The simulation uses synthetic arrivals and assumed stopping times. Excluding collision-flagged groups may bias the comparison. Before testing a street redesign, investigate those warnings, measure local arrivals and parking manoeuvres, and check pedestrian access. Repeat the comparison on a second street and vary the scoring weights to see whether the ranking holds.

## Reproduce the results

From the repository root in a Linux virtual environment with Python 3.12, run the commands below. Skip `python -m mobility.parking` to use the saved runs.

```sh
python -m pip install -r mobility/requirements.txt
python -m mobility.parking
python -m mobility.model
python -m unittest test_mobility
python docs/figure.py
```

[Methods and assumptions](mobility/METHODS.md) · [Map preparation](GEOSPATIAL_METHODOLOGY.md) · [Figure source](docs/figure.py)

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL.
