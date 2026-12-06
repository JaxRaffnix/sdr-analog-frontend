# SDR Analog Frontend

A software defined radio (SDR) can be used to implement a wide range of radio applications with a single digital device. To increase the frequency range, bandwidth, and output power of the SDR, this project implements an analog frontend as a PCB. The SDR, created with the [RFSoC](https://www.realdigital.org/downloads/d6a7543b5033e5dadde272a48bcb5090.pdf), is not in scope of this project. The Frontend is designed to convert signals from 850 MHz to 2.45 GHz on the receiver and transmitter path. The bandwidth is 100 MHz.

The project targets an output power of 0.51 dBm up to 25.51 dBm for the transmitter. At a RX-In power of -20 dBm the resulting rx-out power is -3.11 dBm, the expected SNR is 68.45 dB. At all times the RFSoC ports are protected from to high input power with a power limiter. 

A full report of this project in German can be viewed at [here](bericht/build/main.pdf) as a PDF.

## Design

The following graphic shows the block diagram of the design. The fundamental idea is to mix the low frequency signal $f_{IF}$ with a local oscillator $f_{LO}$ to the desired frequency $f_{RF}$:

$$ f_{RF} = f_{IF} \pm f_{LO} $$

Then a filter is applied to remove the unwanted subtraction result. The summed result is amplified and sent to the Tx-output. For the receiver path, the same mixer is used to down convert the high frequency signal $f_{RF}$ to the intermediate frequency $f_{IF}$:

$$f_{IF} = |f_{RF} - f_{LO}|$$

Bandpassfilters and amplifiers are used to increase the signal strength and remove unwanted signals from input antenna or from non-ideal behavior of the components.

The oscillator signal is created at 1.6 GHz by a phase-locked-loop (PLL), the [ADF4351](https://www.analog.com/en/products/adf4351.html) is used. Its output is filtered, split for both signal paths and then amplified. Additionally, a reference clock is provided by a temperature compensated crystal oscillator (TCXO) at 26 MHz. 

![block diagram of the analog frontend](<design/block diagram.png>)

If you want to know more details about the requirements, design process, calculations, and choices made during the process, it is recommended to check out the files in the folder [design](design)

## PCB

The PCB has been created in KiCad Version 2026-02-06. The folder [pcb/rev_a](pcb/rev_a) contains the source files, the relevant schematic, layout, BOM are located in [pcb/documents](pcb/documents).

![3d render of the PCB](<pcb/documents/3d render.png>)

## Simulation

Because most components don't have freely available SPICE models, a full circuit simulation was not performed. Instead, a Python simulation has been created from scratch for frequency analysis. The device models have been created from the datasheets and data from the tables has been interpolated. The simulation does not model phase, time continuous behavior, reverse effects or matching. The results are intended to estimate the PCBs behavior, confirm design choices, select filter components, and verify the operating points of the devices.

### Prequisites

To run the simulation, you need 
- [Python](https://www.python.org/downloads/) 3.12 or newer.
- [uv](https://docs.astral.sh/uv/getting-started/installation/)

### Usage

```bash
cd simulation
uv run marimo run power.py
```

If you are prompted for a virtual sandbox, select “yes”. Now, a [marimo](https://marimo.io/) notebook will open in your browser. You can adjust the frequencies and power levels at the different input ports and see the signal propagation through the stages. Device checks will inform you dynamically if the safe operating area has been left.

### Results

| Oscillator | Receiver | Transmitter | SNR |
| :---: | :---: | :---: | :---: |
| ![Oscillator overview](<simulation/results/oszillator overview.png>) | ![Receiver overview](<simulation/results/receiver overview.png>) | ![Transmitter overview](<simulation/results/transmitter overview.png>) | ![SNR](<simulation/results/snr.png>) |

## SPI Interface

The [ADF4351](https://www.analog.com/en/products/adf4351.html) must be configured via an SPI interface. The PCB provides 6 pins for that:
- IO VCC
- IO GND
- Clock
- Data
- MISO
- MOSI

The following settings are required to run the PLL correctly:

- $D = 1$
- $R = 1$
- $T = 1$
- $INT = 123$
- $FRAC = 1$
- $MOD = 13$
- $P_{out} = 2 dBm$
- Phase Detector: positive
- charge pump current: 2.5 mA

You can use any device you have available to run the setup. I have used the development board [FRDM-MCXN236](https://www.nxp.com/design/design-center/development-boards-and-designs/FRDM-MCXN236). [This repository](https://github.com/JaxRaffnix/lpspi-master) hosts the code to program the board to sent the SPI-Commands, more details are in the project documentation.

## Measurements

A 5V Barrel Jack Pin is used to connect the PCB to a power supply. The expected current draw is 1 A.

> [!Important]
> the LNA for the receiver path is still in backorderbaclorder as of 2026-11-01.

### Power

### Oscillator

### Transmitter


