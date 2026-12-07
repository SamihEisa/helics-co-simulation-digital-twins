# 4. Send discrete messages

**Goal** — Send and receive discrete commands using HELICS endpoints.

A publication is convenient for a signal such as the latest battery power. A message carries a payload from a named source endpoint to a destination endpoint. A receiver can drain multiple messages queued at the same grant.

1. Open [messages.py](../tutorial/messages.py). The dispatcher registers `dispatcher/out`. The device registers `device/in`.
2. Find the call that schedules two byte payloads for delivery at simulated time 3.
3. Follow the receiver's outer time loop and its inner queue-draining loop.
4. Predict the number of rows and how many distinct grant times they contain.

```bash
python -m tutorial.messages
```

```text
granted_s,message_time_s,command
3,3,charge:2
3,3,stop
```

**Exercise.** Move `stop` to time 4 by making a separate send call. Run the script again. Then add a third command at time 4 and observe why the inner loop matters.

<details>
<summary>Self-check</summary>

With separate delivery times, the device processes one message at grant 3 and one at grant 4. A third command at 4 adds a second queue entry at grant 4.

</details>

Next, [close a feedback loop using publications and subscriptions](05-community-energy.md). For configurations that mix value and message interfaces, see the [official combination federation example](https://docs.helics.org/en/main/user-guide/examples/fundamental_examples/fundamental_combo.html).
