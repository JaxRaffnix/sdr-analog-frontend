# SPI Connection

## PCB Interface

Input uses buffer line driver 74LVC4T3144PWJ. The 3 digital input signals are translated from the external Vcca to internal PCB Vccb. The muxout signal is revsered from Vccb to Vcca. **Both supply voltages accept 1.2 to 5.5 V.**

Pins:
- Io Vcc
- data
- clock
- enable
- muxout
- gnd

## Dev Board

The dev board FRDM-MCXN236 outputs 5V IO signals. The following headers are choosen on the board:

## Software

J6 4,5,6

PIO1_0 (pin C6) -> FC3_P0 (kPORT_MuxAlt2)

PIO1_1 (pin C5) -> FC3_P1 (kPORT_MuxAlt2)

PIO1_2 (pin C4) -> FC3_P2 (kPORT_MuxAlt2)

PIO1_3 (pin B4) -> FC3_P3 (kPORT_MuxAlt2)

## PLL IC

The ADF4351 can be configured via the SPI interface. 