# SDR Frontend Simulation

To confirm the design of the SDR frontend and to verify the operating points of the devices, a simulation tool has been created in Python. It checks frequency, power, noise, and DC power draw. The device models have been created from the datasheets and data from the tables has been interpolated. 

The simulation does not model phase, time continuous behavior, reverse effects or matching. The results are intended to estimate the PCBs behavior, confirm design choices, select components, and verify the operating points of the devices.

The signal paths for the oscillator, transmitter, and receiver are modeled and analyzed separately. Only the mixer stage combines the oscillator path on its LO input with either Tx or Rx path to generate the output.

The signal paths are copied from the PCB design. Please see the [block diagram](<../design/block diagram.png>) and the [schematic](../pcb/documents/schematic.pdf) for reference.


## Requirements

- [Python](https://www.python.org/downloads/) => 3.12
- [uv](https://docs.astral.sh/uv/getting-started/installation/)

## Install

Navigate to the `simulation` folder and execute the following commands:

```bash
# generates a virtual environment, downloads python dependencies
uv sync
```

## Usage

Make sure you are in the `simulation` folder!

To view the simulation results, run the following command. This opens the marimo notebook in a new browser window.
```bash
uv run marimo run power.py
```

If you are prompted for a virtual sandbox, select “yes”.

If you want to inspect the code and make changes, run:
```bash
uv run marimo edit power.py
```

After running the commands, a [marimo](https://marimo.io/) notebook will open in your browser. You can adjust the frequencies and power levels at the different input ports and see the signal propagation through the stages. Device checks will inform you dynamically if the safe operating area has been left.
