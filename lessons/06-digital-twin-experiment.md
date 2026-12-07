# 6. Compare telemetry policies

**Goal** — Separate HELICS time coordination from the controller's decision about whether an observation is fresh enough to use.

A one-slot telemetry delay makes the feeder publish a prior voltage measurement with its original timestamp. The controller still wakes on its regular phase. It calculates observation age as its grant time minus the measurement timestamp. During the first slot of a delayed scenario, it receives the first available measurement. From the second slot onward it receives the previous slot's measurement.

### Run three controlled scenarios

```bash
python -m tutorial.community_energy --output runs/fresh.csv
python -m tutorial.community_energy --delay-slots 1 --output runs/stale.csv
python -m tutorial.community_energy --delay-slots 1 --policy freshness --output runs/gated.csv
```

| Scenario | Age after the first slot | Gated slots | Voltage MAE (pu) | Voltage violation samples |
| --- | ---: | ---: | ---: | ---: |
| Fresh telemetry, always use | 1 s | 0 | 0.00000 | 4 |
| One-slot delay, always use | 61 s | 0 | 0.04216 | 4 |
| One-slot delay, gate above 30 s | 61 s | 7 | 0.04162 | 3 |

- **Age** measures the staleness of the input when used. It is measured in simulated seconds.
- **Voltage MAE** measures the difference between the observed voltage and that run's current synthetic feeder voltage. Each policy can change the trajectory through its own battery actions.
- **Voltage violation samples** count slots where the synthetic feeder voltage falls outside the tutorial's band of 0.96–1.04 pu. The count measures sampled outcomes and depends on this specific load profile and model.

The gate commands zero power for stale input. Follow `source_s`, `age_s`, `gated`, and `applied_kw` in the CSV to see where the policies diverge. The voltage outcome is specific to these model and policy choices. A zero-power fallback can also remove useful voltage support.

**Exercise.** Run the freshness policy with `--max-age-s 61`. Then run it with `--max-age-s 60`. Predict which result matches the delayed always-use scenario. As a second exercise, compare with `--delay-slots 2` and inspect the age ramp during startup.

<details>
<summary>Self-check</summary>

With a one-slot delay, 61 s accepts the existing measurements because gating uses a strict greater-than test. At 60 s the last seven slots are gated. With a two-slot delay, the ages in the first three slots are 1, 61, and 121 s and then stay at 121 s.

</details>

### Extend this toward a DTSOL experiment

1. **Introduce an estimator.** Compare a held observation with an estimator that predicts current voltage from the latest load and last applied dispatch. Log measurement time, estimate time, and estimation error separately.
2. **Add model choice.** Give the estimator a reduced and a more expensive model, with the same input/output contract. Keep a separate synthetic plant or reference trace. Compare always-reduced, always-detailed, and adaptive selection using the same exogenous load and delay scenarios.
3. **Measure a real deadline.** Instrument wall-clock time around the observation-to-dispatch path using `perf_counter`. Use a fixed wall-clock budget and record misses, estimation error against the common reference where applicable, and voltage-violation samples. Vary compute load and simulated telemetry delay independently.
4. **Move to independent processes.** Follow the [official HELICS Quick Start](https://docs.helics.org/en/latest/quick_start/quick_start_index.html) battery–charger example for the CLI and runner JSON. Then port one federate at a time and compare the traces against the local teaching version. This gives you a baseline for studying distributed deployment separately from model policy.

The runnable scenarios exercise the freshness policy. The estimator, fidelity selection, and distributed deployment are follow-on exercises.
