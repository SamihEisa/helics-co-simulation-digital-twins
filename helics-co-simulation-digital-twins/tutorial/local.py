"""Run independent federate loops on threads with an in-process HELICS broker."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
from threading import Barrier
from uuid import uuid4

import helics as h


@dataclass
class LocalRun:
    core_name: str
    end: Barrier


@contextmanager
def value_federate(name, broker, *, delta=1.0, period=None, combination=False):
    info = h.helicsCreateFederateInfo()
    try:
        h.helicsFederateInfoSetCoreTypeFromString(info, "inproc")
        h.helicsFederateInfoSetCoreName(info, broker.core_name)
        h.helicsFederateInfoSetTimeProperty(info, h.HELICS_PROPERTY_TIME_DELTA, delta)
        if period is not None:
            h.helicsFederateInfoSetTimeProperty(info, h.HELICS_PROPERTY_TIME_PERIOD, period)
        create_federate = h.helicsCreateCombinationFederate if combination else h.helicsCreateValueFederate
        fed = create_federate(name, info)
    finally:
        h.helicsFederateInfoFree(info)

    try:
        yield fed
        # All model loops reach the horizon before any federate disconnects.
        broker.end.wait()
        h.helicsFederateDisconnect(fed)
    finally:
        h.helicsFederateFree(fed)


def run_federation(*workers):
    name = f"tutorial-{uuid4().hex}"
    broker = h.helicsCreateBroker("inproc", name, f"--federates={len(workers)}")

    core_name = f"{name}-core"
    core = h.helicsCreateCore("inproc", core_name, f"--broker={name} --federates={len(workers)}")
    session = LocalRun(core_name, Barrier(len(workers)))

    def run_worker(worker):
        try:
            return worker(session)
        except BaseException as error:
            session.end.abort()
            h.helicsBrokerGlobalError(broker, 1, str(error))
            raise

    try:
        if not h.helicsCoreConnect(core):
            raise RuntimeError("Could not connect the local HELICS core")
        with ThreadPoolExecutor(max_workers=len(workers)) as pool:
            jobs = [pool.submit(run_worker, worker) for worker in workers]
            return tuple(job.result() for job in jobs)
    finally:
        h.helicsCoreDisconnect(core)
        h.helicsCoreFree(core)
        h.helicsBrokerDisconnect(broker)
        h.helicsBrokerFree(broker)
        h.helicsCloseLibrary()
