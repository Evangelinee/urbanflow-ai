# Reproduction from the repository root

Use Linux and Python 3.12. Run with assertions enabled. The cached city snapshot and Phase 3A configuration are tracked. No fresh OSM download is required.

```sh
python -m pip install -r annotation/requirements.txt -r pilot/requirements.txt
python -m mobility.parking
python -m unittest
```

## Phase 4 · Controlled obstruction experiment

SUMO 1.29.0 runs the Phase 3B network for 900 seconds of synthetic arrivals plus clearance. Each of six seeds at each demand level reuses the same departure schedule for all five cases. The first south-turning vehicle and subsequent eligible south-turning vehicles scheduled at least 90 seconds apart occupy the outer lane of eastbound approach 822920003 upstream of its split. The spacing is based on departure time. The sites are experimental and do not imply mapped or permitted parking.

| Case | Distance to split | Occupancy |
|---|---:|---:|
| A · control | — | none |
| B · parallel proxy | 60 m | 12 s |
| C · angled proxy | 60 m | 6 s |
| D · near split | 15 m | 12 s |
| E · relocated | 120 m | 12 s |

B and C differ only in assumed duration. No bay angle, reversing trajectory or physical parking capacity is simulated. Compare B, D and E for the effect of position alone. The upstream split is separate from the signal.

Each CSV row records arrivals by second 900, total completed trips after clearance, mean waiting seconds across all trips and on the affected approach (excluding selected vehicles in every case), and maximum single-lane SUMO queue metres on that approach. Braking episodes begin at deceleration ≥3 m/s². Short time-to-collision episodes count adjacent same-lane pairs with a closing speed and a bumper gap divided by closing speed below 1.5 seconds. Both include stopping vehicles, use half-second samples on the approach only, and are exploratory indicators. Collision flags cover the entire network. A flag records a SUMO warning, never an observed crash.
