# 5. Close a community-energy control loop

**Goal** — Follow feedback among three independently running model loops.

The load profile has eight one-minute slots. Positive load means net demand, and negative load means net generation. Positive battery power means discharge. Open [community_energy.py](../tutorial/community_energy.py) and identify the three federates and what each one owns.

| Time in each slot | Federate | Reads | Publishes |
| --- | --- | --- | --- |
| `t` | Feeder | Current load and battery power from the previous slot | Voltage and the measurement's original simulated timestamp |
| `t + 1 s` | Controller | Voltage and measurement timestamp | Requested battery power |
| `t + 2 s` | Battery | Requested power and its own state of charge | Applied battery power |

The one-second phases make ordering explicit. They are part of the teaching experiment's schedule. The battery integrates one full 60-second slot at its applied power. The feeder reads the resulting applied power at the next slot boundary. Each federate loops on time requests until it reaches its intended phase, since HELICS can wake it early.

### Work through the first slot

1. At time 0, net load is 3 kW and previous battery power is 0 kW. The feeder's toy equation is `voltage_pu = 1 - 0.009 * (load_kw - previous_power_kw)`, so the voltage is 0.973 per unit. Per unit expresses a quantity relative to a base. Here 1.0 is nominal voltage.
2. At time 1, the controller sees 0.973 pu and requests `70 * (1 - 0.973) = 1.89` kW of discharge.
3. At time 2, the battery accepts the command within its ±3 kW power limit and 20–80% state-of-charge limits. With 2 kWh capacity, its state of charge drops from 0.50 to about 0.48425.
4. At time 60, the feeder uses the new 7 kW load and the previously applied 1.89 kW. The voltage is 0.95401 pu. This is the first point where the control action feeds back into the feeder.

```bash
python -m tutorial.community_energy --output runs/fresh.csv
```

Open the CSV and confirm the first two rows. `true_voltage_pu` is the current output of the synthetic feeder. `observed_voltage_pu` is the measurement used by the controller. `previous_power_kw` contains the dispatch used in the feeder equation, while `applied_kw` is the newly applied dispatch.

**Exercise.** Change the battery power limit to 1 kW. Before running, compute the first slot's applied power and the second slot's voltage. Restore the limit before Lesson 6.

<details>
<summary>Self-check</summary>

The first discharge is capped at 1 kW. The voltage at time 60 is 0.946 pu because the net load after discharge is 6 kW.

</details>

The feeder is a single linear equation, the battery assumes perfect efficiency, and the controller uses a proportional rule. Treat these as teaching models. For models with mutually dependent outputs at the same simulated instant, HELICS supports [iteration](https://docs.helics.org/en/latest/user-guide/advanced_topics/iteration.html). The model adapters still need a convergence rule and must handle any internal state they advance during iteration.

Next, [introduce delayed telemetry and compare policies](06-digital-twin-experiment.md).
