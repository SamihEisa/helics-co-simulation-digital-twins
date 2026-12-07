"""A toy feeder, battery, and controller with optional stale telemetry."""
import argparse
import csv
from collections import deque
from functools import partial
from pathlib import Path

import helics as h

from .local import run_federation, value_federate

SLOT_S = 60
LOAD_KW = (3.0, 7.0, 9.0, 2.0, -2.0, 8.0, 1.0, 4.0)
CAPACITY_KWH = 2.0
POWER_LIMIT_KW = 3.0
MIN_SOC = 0.20
MAX_SOC = 0.80
LOW_VOLTAGE_PU = 0.96
HIGH_VOLTAGE_PU = 1.04


def clamp(value, lower, upper):
    return min(max(value, lower), upper)


def advance_to(fed, target):
    """Treat early grants as wake-ups and execute our model at the target phase."""
    granted = h.helicsFederateRequestTime(fed, target)
    while granted < target:
        granted = h.helicsFederateRequestTime(fed, target)
    if granted != target:
        raise RuntimeError(f"Expected phase at {target}, got {granted}")


def subscribe(fed, key, units=""):
    subscription = h.helicsFederateRegisterSubscription(fed, key, units)
    h.helicsInputSetOption(subscription, h.HELICS_HANDLE_OPTION_CONNECTION_REQUIRED, 1)
    return subscription


def feeder(broker, *, delay_slots):
    trace = []
    history = deque(maxlen=delay_slots + 1)
    with value_federate("feeder", broker) as fed:
        power = subscribe(fed, "battery/applied", "kW")
        telemetry = h.helicsFederateRegisterGlobalTypePublication(
            fed, "feeder/telemetry", "vector", ""
        )
        h.helicsFederateEnterExecutingMode(fed)
        for slot, load_kw in enumerate(LOAD_KW):
            slot_time = slot * SLOT_S
            if slot:
                advance_to(fed, slot_time)
            previous_power_kw = h.helicsInputGetDouble(power) if slot else 0.0
            voltage_pu = 1.0 - 0.009 * (load_kw - previous_power_kw)
            history.append((slot_time, voltage_pu))
            source_time, observed_pu = history[0]
            h.helicsPublicationPublishVector(telemetry, [source_time, observed_pu])
            trace.append({
                "slot_s": slot_time,
                "load_kw": load_kw,
                "previous_power_kw": previous_power_kw,
                "true_voltage_pu": voltage_pu,
            })
        advance_to(fed, len(LOAD_KW) * SLOT_S)
    return trace


def controller(broker, *, policy, max_age_s):
    trace = []
    with value_federate("controller", broker) as fed:
        telemetry = subscribe(fed, "feeder/telemetry")
        dispatch = h.helicsFederateRegisterGlobalTypePublication(
            fed, "controller/dispatch", "double", "kW"
        )
        h.helicsFederateEnterExecutingMode(fed)
        for slot in range(len(LOAD_KW)):
            phase = slot * SLOT_S + 1
            advance_to(fed, phase)
            source_time, observed_pu = h.helicsInputGetVector(telemetry)
            age_s = phase - source_time
            gated = policy == "freshness" and age_s > max_age_s
            requested_kw = 0.0 if gated else clamp(
                70.0 * (1.0 - observed_pu), -POWER_LIMIT_KW, POWER_LIMIT_KW
            )
            h.helicsPublicationPublishDouble(dispatch, requested_kw)
            trace.append({
                "controller_s": phase,
                "source_s": source_time,
                "age_s": age_s,
                "observed_voltage_pu": observed_pu,
                "gated": int(gated),
                "requested_kw": requested_kw,
            })
        advance_to(fed, len(LOAD_KW) * SLOT_S)
    return trace


def battery(broker):
    trace = []
    soc = 0.50
    hours = SLOT_S / 3600
    with value_federate("battery", broker) as fed:
        dispatch = subscribe(fed, "controller/dispatch", "kW")
        applied = h.helicsFederateRegisterGlobalTypePublication(
            fed, "battery/applied", "double", "kW"
        )
        h.helicsFederateEnterExecutingMode(fed)
        for slot in range(len(LOAD_KW)):
            phase = slot * SLOT_S + 2
            advance_to(fed, phase)
            requested_kw = h.helicsInputGetDouble(dispatch)
            charge_limit = min(POWER_LIMIT_KW, (MAX_SOC - soc) * CAPACITY_KWH / hours)
            discharge_limit = min(POWER_LIMIT_KW, (soc - MIN_SOC) * CAPACITY_KWH / hours)
            power_kw = clamp(requested_kw, -charge_limit, discharge_limit)
            soc = clamp(soc - power_kw * hours / CAPACITY_KWH, MIN_SOC, MAX_SOC)
            h.helicsPublicationPublishDouble(applied, power_kw)
            trace.append({"battery_s": phase, "applied_kw": power_kw, "soc_after_slot": soc})
        advance_to(fed, len(LOAD_KW) * SLOT_S)
    return trace


def run_scenario(delay_slots, policy, max_age_s):
    feeder_trace, control_trace, battery_trace = run_federation(
        partial(feeder, delay_slots=delay_slots),
        partial(controller, policy=policy, max_age_s=max_age_s),
        battery,
    )
    return [
        feeder_row | control_row | battery_row
        for feeder_row, control_row, battery_row in zip(
            feeder_trace, control_trace, battery_trace, strict=True
        )
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--delay-slots", type=int, choices=range(3), default=0)
    parser.add_argument("--policy", choices=("always", "freshness"), default="always")
    parser.add_argument("--max-age-s", type=int, default=30)
    parser.add_argument("--output", type=Path, default=Path("runs/community.csv"))
    args = parser.parse_args()
    if args.max_age_s < 0:
        parser.error("--max-age-s must be nonnegative")

    rows = run_scenario(args.delay_slots, args.policy, args.max_age_s)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    error = sum(abs(row["true_voltage_pu"] - row["observed_voltage_pu"]) for row in rows)
    violations = sum(not LOW_VOLTAGE_PU <= row["true_voltage_pu"] <= HIGH_VOLTAGE_PU for row in rows)
    print(f"slots={len(rows)} gated={sum(row['gated'] for row in rows)} "
          f"voltage_mae_pu={error / len(rows):.5f} voltage_violation_samples={violations}")
    print(f"trace={args.output}")


if __name__ == "__main__":
    main()
