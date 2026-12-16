# Reproduction from the repository root

Use Linux and Python 3.12. Run with assertions enabled. The cached city snapshot and Phase 3A configuration are tracked. No fresh OSM download is required.

```sh
python -m pip install -r annotation/requirements.txt -r pilot/requirements.txt
python -m mobility.parking
python -m unittest test_mobility.ParkingTests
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

## Phase 5 · Weighted neural regression and constrained comparison

Run these commands in order from a clean checkout with Python 3.12. Skip the parking command to use the committed runs.

```sh
python -m pip install -r mobility/requirements.txt
python -m mobility.parking
python -m mobility.model
python -m unittest
```

SUMO reported side collisions at internal lane :7575376116_0_0 on the F19 approach in Medium seed 89 case C and High seed 43 case D. Neither occurred on the studied edge. We retained raw rows and excluded both full five-case groups from fitting and ranking. This selection can bias results. Inspect the simulated lane changes before extending the study.

The 80 remaining observations represent 16 matched demand groups. A NumPy network uses [demand multiplier, setback/120, occupancy/12], tanh layers of 16 and 8 units and four linear outputs clipped to zero at inference. Adam trains for 600 steps with a fixed initial seed. The weighted mean square loss uses policy.json order and divides each target by its scale. Load the six arrays in weights.json with numpy.array, call predict and multiply by the four scales to restore physical units.

Each validation fold holds out one seed across all scenarios. The baseline predicts the training mean for the same scenario and demand. The weighted mean absolute error advantage is under 1%. This exercise tests repeat seeds only. It gives no evidence of reliable predictions for new streets, parking angles or real crashes.

The policy search scores observed simulator means across equally weighted demand levels. Lower scores are preferred. The illustrative constraints require a 12-second event and at least 50 m clearance. These are configurable research assumptions. For the default policy, B has a shorter mean peak lane queue than E while E has fewer hard braking episodes. Waiting differs by under 0.01 s. The control A has no parking service. The model does not estimate cost or prove an optimal real-world design. Validate bay geometry, volumes, signal timing and manoeuvre durations before recommending changes.
