# SDR Analog Frontend

A software defined radio (SDR) can be used to implement a wide range of radio applications with a single digital device. To increase the frequency range, bandwidth, and output power of the SDR, this project implements an analog frontend as a PCB. The SDR, created with the [RFSoC](https://www.realdigital.org/downloads/d6a7543b5033e5dadde272a48bcb5090.pdf), is not in scope of this project. The Frontend is designed to convert signals from 850 MHz to 2.45 GHz on the receiver and transmitter path. The bandwidth is 100 MHz.

This project has completed its concept, validation, design, and simulation phase. The PCB has been ordered, assembled, and tested. Sadly, not all results are up to the expectations. More details can be found below.

Simulation estimates a transmitter output of 0.51 to 25.51 dBm, depending on the DAC output power setting of the RFSoC. For a -20 dBm receiver input, it predicts -3.11 dBm at the ADC and an SNR of 68.45 dB. A limiter protects the ADC from excessive input power. The PCB has been designed to not exceed the safe operating area of the RFSoC, even if the input power is higher than expected. 

The [German project report](report/build/report.pdf) documents the requirements, design decisions, simulation, measurements, and lessons learned.

## Design

The following graphic shows the block diagram of the design. The fundamental idea is to mix the low frequency signal $f_{\text{IF}}$ from the SDR with a local oscillator $f_{\text{LO}}$ to the desired frequency $f_{\text{RF}}$:

$$ f_{\text{RF}} = f_{\text{IF}} \pm f_{\text{LO}} $$

Then a filter is applied to remove the unwanted subtraction result. The summed result is amplified and sent to the Tx-output. For the receiver path, the same mixer is used to down convert the high frequency signal $f_{\text{RF}}$ to the intermediate frequency $f_{\text{IF}}$:

$$f_{\text{IF}} = |f_{\text{RF}} - f_{\text{LO}}|$$

Bandpassfilters and amplifiers are used to increase the signal strength and remove unwanted signals from input antenna or from non-ideal behavior of the components.

The oscillator signal is created at 1.6 GHz by an [ADF4351 PLL](https://www.analog.com/en/products/adf4351.html). Its output is filtered, split between both signal paths, and amplified. A 26 MHz temperature-compensated crystal oscillator (TCXO) provides the reference clock to the PLL.

![block diagram of the analog frontend](<design/block diagram.png>)

If you want to know more details about the requirements, design process, calculations, and choices made during the process, it is recommended to check out the files in the [design](design) folder. 

## PCB

The PCB has been created in KiCad Version 2026-02-06. The folder [pcb/rev_a](pcb/rev_a) contains the source files. Schematic, layout, BOM are located in [pcb/documents](pcb/documents).

![3d render of the PCB](<pcb/documents/3d render.png>)

## Simulation

Because most components don't have freely available SPICE models, a full circuit simulation was not performed. Instead, a Python simulation has been created from scratch for frequency and noise analysis. The device models have been created from the datasheets and data from the tables has been interpolated. The simulation does not model phase, time continuous behavior, reverse effects or matching. The results are intended to estimate the PCBs behavior, confirm design choices, select components, and verify the operating points of the devices.

A more exhaustive documentation can be found in the [simulation README](simulation/README.md). You can run the simulation with these commands from your terminal:

```bash
cd simulation
uv run marimo run power.py
```

After running the commands, a [marimo](https://marimo.io/) notebook will open in your browser. You can adjust the frequencies and power levels at the different input ports and see the signal propagation through the stages. Device checks will inform you dynamically if the safe operating area has been left.

### Results

Here is a peak for the results. This screenshot shows the receiver path simulation. The components are all within their safe operating area, the input power is -20 dBm, and the output power at the ADC is -3.11 dBm for the downconverted signal. The SNR is 68.45 dB.

![receiver overview](<simulation/results/receiver overview.png>)

## SPI Interface

The [ADF4351](https://www.analog.com/en/products/adf4351.html) must be configured via an SPI interface after each power-up; it has no non-volatile configuration storage. The PCB provides 6 pins for that:
- IO VCC
- IO GND
- Clock
- Chip Enable
- Data
- MUXOUT

There is a small helper tool to help find the correct register values for the PLL:

```bash
cd "spi interface"
py ".\spi interface\adf4351_wordgen.py"
```

The parameters for the scipt and a more comprehensicve description of the SPI interface can be found in the [spi interface README](<spi interface/README.md>).

To write the register values, an external SPI master is required. Any microcontroller can be used, as long as it has an SPI interface. The development board [FRDM-MCXN236](https://www.nxp.com/design/design-center/development-boards-and-designs/FRDM-MCXN236) was used with this custom [firmware](https://github.com/JaxRaffnix/lpspi-master).

## Measurements

A 5 V barrel jack supplies the PCB. The simulation estimates a peak draw of about 1.05 A; the report records that the rails were checked at 5 V and 3.3 V, but power consumption was not measured.

> [!Important]
> the IF bandpass filter for the receiver path is still in backorderbaclorder as of 2026-11-01.

The PLL lock and 1.6 GHz oscillator output were verified. Transmitter frequency conversion was observed, but measured power levels differed substantially from simulation and the power amplifier showed self-oscillation. The receiver produced no usable 850 MHz output; the report notes that its IF bandpass filter was backordered during testing, so the path could not be fully evaluated. See the [measurement report](report/build/report.pdf) for details.

![transmitter output](<measurements/images/transmitter out.jpg>)
