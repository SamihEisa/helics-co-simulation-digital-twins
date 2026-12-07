"""Observe earlier-than-requested grants and the effect of the grant grid."""
import argparse
from functools import partial
from time import perf_counter, sleep

import helics as h

from .local import run_federation, value_federate


def source(broker, *, work_ms=0):
    with value_federate("pulse", broker) as fed:
        event = h.helicsFederateRegisterGlobalTypePublication(fed, "pulse/event", "double", "")
        h.helicsFederateEnterExecutingMode(fed)
        for time in (2, 5):
            h.helicsFederateRequestTime(fed, time)
            if work_ms:
                sleep(work_ms / 1000)
            h.helicsPublicationPublishDouble(event, float(time))
        h.helicsFederateRequestTime(fed, 9.0)


def sink(broker, *, period):
    stop = 9.0
    trace = []
    with value_federate("observer", broker, period=period) as fed:
        event = h.helicsFederateRegisterSubscription(fed, "pulse/event", "")
        h.helicsFederateEnterExecutingMode(fed)
        granted = 0.0
        while granted < stop:
            granted = h.helicsFederateRequestTime(fed, stop)
            source_time = h.helicsInputGetDouble(event) if h.helicsInputIsUpdated(event) else None
            trace.append((stop, granted, source_time))
    return trace


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--period", type=int, choices=(1, 3), default=1)
    parser.add_argument('--work-ms', type=int, default=0, help='wall-clock delay per event')
    args = parser.parse_args()
    if args.work_ms < 0:
        parser.error('--work-ms must be nonnegative')
    start = perf_counter()
    _, trace = run_federation(
        partial(source, work_ms=args.work_ms), partial(sink, period=args.period)
    )
    elapsed_ms = 1000 * (perf_counter() - start)
    print("requested_s,granted_s,source_time_s")
    for requested, granted, source_time in trace:
        value = "" if source_time is None else format(source_time, "g")
        print(f"{requested:g},{granted:g},{value}")
    print(f"elapsed_wall_ms={elapsed_ms:.1f}")


if __name__ == "__main__":
    main()
