"""One publisher and one subscriber using a fixed one-second exchange grid."""
import helics as h

from .local import run_federation, value_federate


def source(broker):
    with value_federate("source", broker, period=1.0) as fed:
        power = h.helicsFederateRegisterGlobalTypePublication(fed, "source/power", "double", "kW")
        h.helicsFederateEnterExecutingMode(fed)
        for time, sample in enumerate((2.0, 4.0, 3.0)):
            if time:
                h.helicsFederateRequestTime(fed, time)
            h.helicsPublicationPublishDouble(power, sample)
        h.helicsFederateRequestTime(fed, 3.0)


def sink(broker):
    trace = []
    with value_federate("sink", broker, period=1.0) as fed:
        power = h.helicsFederateRegisterSubscription(fed, "source/power", "kW")
        h.helicsInputSetOption(power, h.HELICS_HANDLE_OPTION_CONNECTION_REQUIRED, 1)
        h.helicsFederateEnterExecutingMode(fed)
        for requested in (1, 2, 3):
            granted = h.helicsFederateRequestTime(fed, requested)
            if h.helicsInputIsUpdated(power):
                trace.append((requested, granted, h.helicsInputGetDouble(power)))
    return trace


def main():
    _, trace = run_federation(source, sink)
    print("requested_s,granted_s,power_kw")
    for requested, granted, power in trace:
        print(f"{requested},{granted:g},{power:g}")


if __name__ == "__main__":
    main()
