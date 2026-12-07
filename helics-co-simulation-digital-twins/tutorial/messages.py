"""Send two discrete commands through named endpoints at the same timestamp."""
import helics as h

from .local import run_federation, value_federate


def dispatcher(broker):
    with value_federate("dispatcher", broker, combination=True) as fed:
        output = h.helicsFederateRegisterGlobalEndpoint(fed, "dispatcher/out", "")
        h.helicsFederateEnterExecutingMode(fed)
        for command in (b"charge:2", b"stop"):
            h.helicsEndpointSendBytesToAt(output, command, "device/in", 3.0)
        h.helicsFederateRequestTime(fed, 5.0)


def device(broker):
    trace = []
    with value_federate("device", broker, combination=True) as fed:
        endpoint = h.helicsFederateRegisterGlobalEndpoint(fed, "device/in", "")
        h.helicsFederateEnterExecutingMode(fed)
        granted = 0.0
        while granted < 5.0:
            granted = h.helicsFederateRequestTime(fed, 5.0)
            while h.helicsEndpointHasMessage(endpoint):
                message = h.helicsEndpointGetMessage(endpoint)
                try:
                    trace.append((
                        granted,
                        h.helicsMessageGetTime(message),
                        h.helicsMessageGetBytes(message).decode("utf-8"),
                    ))
                finally:
                    h.helicsMessageFree(message)
    return trace


def main():
    _, trace = run_federation(dispatcher, device)
    print("granted_s,message_time_s,command")
    for granted, timestamp, command in trace:
        print(f"{granted:g},{timestamp:g},{command}")


if __name__ == "__main__":
    main()
