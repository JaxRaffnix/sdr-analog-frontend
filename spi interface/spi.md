# SPI Interface

## PCB Connections

The PLL ADF4351 must be configured via an SPI interface. The PCB board provides a 6 PIN header with integrated line driver, buffer, and level shifter. data, clck, load enable are converted from iovcc to pcb voltage; but muxout is converted from pcb voltage to iovcc. All Pins are connected with a parallel pull down 10 k resistor to GND. The line driver is disabled if no voltage is at io vcc. The pins are as follows, copied from the [ADF4351](https://www.analog.com/en/products/adf4351.html) datasheet:

1. IO Vcc: Must be less than 3.3 V. 
2. Data: Serial Data Input. The serial data is loaded MSB first with the three LSBs as the control bits. This input is a high 
impedance CMOS input. 
3. Clock: Serial Clock Input. Data is clocked into the 32-bit shift register on the CLK rising edge. This input is a high 
impedance CMOS input. 
4. Enable: Load Enable. When LE goes high, the data stored in the 32-bit shift register is loaded into the register that is 
selected by the three control bits. This input is a high impedance CMOS input. 
5. MUXOUT: Multiplexer Output. The multiplexer output allows the lock detect value, the N divider value, or the R counter 
value to be accessed externally. 
6. GND: is shortend to PCB GND. Please be aware that the PCB power connector also uses the same GND.

Furthermore, the following connections are relevant for the PLL:

- output: PLL lock detect: Lock Detect Output Pin. A logic high output on this pin indicates PLL lock. A logic low output indicates loss  
of PLL lock. 
- input: PLL power down: RF Power-Down. A logic low on this pin mutes the RF outputs. This function is also software controllable. 
- input: PLL chip enable:  A logic low on this pin powers down the device and puts the charge pump into three-state mode. A logic high on this pin powers up the device, depending on the status of the power-down bits. 

## Register Values

use this guide to find out what register values are needed.


!TODO!

## Development Board

The [FRDM-MCXN236](https://www.nxp.com/design/design-center/development-boards-and-designs/FRDM-MCXN236) has been used to write the relevant data via its pin outputs to the ADF4351. 

### Usage

its memory should already contain the latest spi build. After connecting the boards pins to the PCB, just press the reset button (closeest to th eusbc connector) and upon restart the dev board will send the spi commands from its memory to the Pins.

Pins:

- J2 16: IO Vcc
- J2 14: GND
- J2 12: Clock
- J2 8: Data
- J2 6: Enable

### Workspace Setup

please follow this [guide](https://www.nxp.com/FRDM-MCXN236/start) to setup your development workspace on your local machine. be aware that you need to be logged in to a nx account to download the software.

## quick start

add the following jumpers:
- power enable: high
- pll down: high
- pll enable: high

connect the dev board to the pcb like this:
TODO

power on pcb, then dev board. press dev board reset button. the pll lock led shold light up green.