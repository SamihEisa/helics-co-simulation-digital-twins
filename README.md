# Co-Simulation with HELICS

A hands-on Python tutorial for learning how independent models exchange data, coordinate simulated time, and close a feedback loop. You will build from a numerical coupling example to a toy community-energy federation with a feeder, battery, and controller. The last lesson connects the experiment to digital twin synchronization and DTSOL.

## Start here

Use Python 3.10+ and run the commands below from the extracted repository root. The examples were verified with Python 3.12 and PyHELICS 3.6.1 on Linux. They run locally with an in-process HELICS broker and use synthetic inputs. Python 3.10 adds the strict trace alignment check used by the capstone.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -c "import helics; print(helics.helicsGetVersion())"
python -m tutorial.coupling
```

On Windows PowerShell, use `.venv\Scripts\Activate.ps1` for activation. You can also invoke `.venv\Scripts\python.exe` directly. Consult the [PyHELICS installation guide](https://python.helics.org/installation/) if pip cannot install the binary package on your platform. Git is optional for local study.

## Lessons

| Lesson | Run from the repository root | Check your understanding |
| --- | --- | --- |
| [1. Couple two numerical models](lessons/01-coupling.md) | `python -m tutorial.coupling` | Explain why exact local updates still produce coupling error. |
| [2. Build your first federation](lessons/02-first-federation.md) | `python -m tutorial.first_exchange` | Follow a value from a publication to a subscription. |
| [3. Predict time grants](lessons/03-time-grants.md) | `python -m tutorial.multirate --period 3` | Predict early grants and distinguish simulation time from wall-clock time. |
| [4. Send discrete messages](lessons/04-messages.md) | `python -m tutorial.messages` | Receive two commands through an endpoint at one timestamp. |
| [5. Close a community-energy control loop](lessons/05-community-energy.md) | `python -m tutorial.community_energy` | Trace how a dispatch changes the next voltage reading. |
| [6. Compare telemetry policies](lessons/06-digital-twin-experiment.md) | Follow the three scenario commands in the lesson. | Explain what telemetry age, voltage error, and voltage violations each tell you. |

Each lesson has a prediction, a runnable example, and a short exercise with a self-check. Edit the Python source and rerun the module to try each exercise. Generated CSV traces are written to `runs/` by default.

## HELICS references

- [Official Quick Start](https://docs.helics.org/en/latest/quick_start/quick_start_index.html) and [HELICS-Examples](https://github.com/GMLC-TDC/HELICS-Examples) show how to launch separate processes with the HELICS CLI and runner configurations.
- [Timing Configuration](https://docs.helics.org/en/latest/user-guide/fundamental_topics/timing_configuration.html) covers grant rules, while [Iteration](https://docs.helics.org/en/latest/user-guide/advanced_topics/iteration.html) covers same-time coupling.
- Hardy et al., *HELICS: A Co-Simulation Framework for Scalable Multi-Domain Modeling and Analysis*, IEEE Access, 2024. [Paper](https://doi.org/10.1109/ACCESS.2024.3363615)
