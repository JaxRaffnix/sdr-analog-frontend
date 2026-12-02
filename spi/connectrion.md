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

J2 connections

PIO1_0 (pin C6) -> FC3_P0 (kPORT_MuxAlt2)

PIO1_1 (pin C5) -> FC3_P1 (kPORT_MuxAlt2)

PIO1_2 (pin C4) -> FC3_P2 (kPORT_MuxAlt2)

PIO1_3 (pin B4) -> FC3_P3 (kPORT_MuxAlt2)

## PLL IC

The ADF4351 can be configured via the SPI interface. 

target is 1.5 ghz output with +5dBm output power

input is 26 MHZ from TCXO

we need the following settings, derived from the schematic and desgin files:

- R=1
- PFD = 26 MHz
- INT = 115
- FRAC = 5
- MOD = 13
- Divide by 2

calulcates to $f = input * (115 +5/13)$