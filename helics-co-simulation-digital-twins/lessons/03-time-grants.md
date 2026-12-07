# 3. Predict time grants

**Goal** — Explain why a request for time 9 can return grants of 2 and 5, and distinguish simulated time from elapsed time.

A time request says how far a federate is ready to advance. An incoming update can wake the federate earlier at a permissible time. The `period` constrains the grant to a regular grid, and `time_delta` is the minimum distance from the previous grant. Here `time_delta` is 1 s and the grid starts at 0. The independent source publishes pulses at simulated seconds 2 and 5.

**Predict.** For observer periods of 1 and 3, write down the grants you expect before running both cases.

```bash
python -m tutorial.multirate
python -m tutorial.multirate --period 3
```

| Observer period | Grants | Source timestamps read at those grants |
| --- | --- | --- |
| 1 s | 2, 5, 9 | 2, 5, no new sample |
| 3 s | 3, 6, 9 | 2, 5, no new sample |

In [multirate.py](../tutorial/multirate.py), the pulse value itself carries the source timestamp. The observer logs the granted time separately. After each early grant it asks for 9 again until it reaches the horizon.

**Exercise.** Predict whether adding 100 ms of real waiting to each source event changes the grant sequence or the elapsed wall time. Run the following and compare the last line to the default run.

```bash
python -m tutorial.multirate --work-ms 100
```

<details>
<summary>Self-check</summary>

The simulated grant sequence stays the same. Elapsed wall time increases by approximately 200 ms plus run-to-run overhead. The wait is in the Python source loop and advances no simulation clock. The elapsed time covers the whole federation run and therefore includes startup and teardown.

</details>

Next, [exchange discrete commands through endpoints](04-messages.md). See [HELICS Timing Configuration](https://docs.helics.org/en/latest/user-guide/fundamental_topics/timing_configuration.html) for offsets, minimum deltas, and related timing flags.
