# 2. Build your first federation

**Goal** — Register a publication, subscribe to it, and receive values at granted times.

A **federate** is a participant that runs model or application code. A **federation** is the group of participants. The **core** connects a federate to the communication infrastructure, and a **broker** routes federation traffic and supports coordination. Here the broker and federates share one Python process, and each federate has its own execution thread.

| Federate | Interface | Action |
| --- | --- | --- |
| Source | Publishes `source/power` as `double` in kW | Emits 2, 4, and 3 kW at simulated times 0, 1, and 2. |
| Sink | Subscribes to `source/power` in kW | Reads new values at its grants on a one-second grid. |

1. Read [first_exchange.py](../tutorial/first_exchange.py). Find the publication and the matching subscription key.
2. Find `helicsFederateEnterExecutingMode`. Registration occurs before both federates enter execution.
3. Follow a source publication into the sink loop. The sink requests a time, checks whether the input was updated, then reads it.
4. Predict the first power reading and run the code.

```bash
python -m tutorial.first_exchange
```

```text
requested_s,granted_s,power_kw
1,1,2
2,2,4
3,3,3
```

The sink's first positive grant is at 1 s, so it sees the value published at 0 s at that grant. This trace reflects the timing configuration of this example. The in-process broker, thread startup, and shutdown are in [local.py](../tutorial/local.py).

**Exercise.** Change the second sample to 8.0 and verify where it appears. Then change only the subscription key to `source/typo` and inspect the startup error. Restore both edits before continuing.

<details>
<summary>Self-check</summary>

The 8 kW reading appears at grant 2. The typo leaves a required subscription disconnected, because the sink explicitly sets the connection-required option.

</details>

Next, [ask for a later time and see what HELICS grants](03-time-grants.md). See the [official fundamental topics](https://docs.helics.org/en/latest/user-guide/fundamental_topics/fundamental_topics_index.html) for the federation lifecycle and interface configuration.
