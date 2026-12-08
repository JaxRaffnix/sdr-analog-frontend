# SPI Interface

The PCB of the analog frontend provides an SPI interface to program the [ADF4351](https://www.analog.com/en/products/adf4351.html) via the following 2.54 mm pin headers:

- `IO VCC`: Must be equal or less than 3.3 V. 
- `IO GND`: Same as PCB GND.
- `Data`: The serial data is loaded MSB first with the three LSBs as the control bits. 
- `Clock`: Data is clocked into the 32-bit shift register on the CLK rising edge.
- `Load Enable`: When it goes high, the data stored in the 32-bit shift register is loaded into the register that is 
selected by the three control bits.
- `MUXOUT`: The multiplexer output allows the lock detect value, the N divider value, or the R counter 
value to be accessed externally.

A line driver, pull-down resistors and a level shifter are implemented. All signals are unidirectional downconverted to the PCB 3.3 V power rail expect `MUXOUT`, which is shifted to the IO VCC as an output signal. `Data`, `Clock`, and `Load Enable` are high impedance CMOS inputs. 

If no voltage is applied at `IO VCC`, the level shifter is disabled.


If you want more control options over the PCB, you can use one of these digital input or output pins:
- Digital Inputs: `Power Enable`, `Amplifier Enable`, `PLL Down`, `PLL Enable`.
- Digital Outputs: `PLL Lock`, `Load Management Fault`, `PA Power Detection`.

Please refer to the design files and schematic for a detailed description of their behavior.


## Parameters

The PLL creates an output signal according to this formula:

$$
\begin{align}
    f_{\text{out}} &= \frac{f_{\text{PFD}}}{B} \cdot \left(\text{INT} + \frac{\text{FRAC}}{\text{MOD}}\right), \\
    f_{\text{PFD}} &= f_{\text{ref}} \cdot \frac{1 + D}{R \cdot (1 + T)}.
\end{align}
$$

For the target frequency $f_{\text{out}} = 1.6$ GHz and a reference frequency $f_{\text{ref}} = 26$ MHz, the following values are selected:

- Output Divider $B = 2$
- R-Counter $R = 1$
- Reference Doubler $D = 1$
- Reference Divide by 2 $T = 1$
- Integer $INT = 123$
- Fractional $FRAC = 1$
- Modulus $MOD = 13$
- Output Power $P = 2$ dBm
- Phase Detector Polarity: positive
- Charge Pump Current: 2.5 mA

## Register Values

This helper script transforms the parameters into the 6 register values that must be sent to the ADF4351 via SPI. Invoke it by running this inside the [spi interface](.) folder:

```bash
uv run generate_register_words.py --output-frequency-ghz 1.6 --reference-frequency-mhz 26 --output-power-dbm 2
```

These are the resulting words in MSB-first order:

```
{5U, 0x00580005U},
{4U, 0x009D0034U},
{3U, 0x008004B3U},
{2U, 0x00004E42U},
{1U, 0x08008069U},
{0U, 0x003D8008U},
```

## Microcontroller Master Device

The [FRDM-MCXN236](https://www.nxp.com/design/design-center/development-boards-and-designs/FRDM-MCXN236) has been used to write the relevant data via its GPIO outputs to the ADF4351. 

Please refer to the custom [firmware](https://github.com/JaxRaffnix/lpspi-master) for requirements, setup, and usage.

After you have flashed the firmware to the development board, you can connect it to the PCB and press the reset button. The development board will send the SPI commands from its memory to the ADF4351.

To make sure the PCB works correctly when sending the SPI commands, make sure that the board is powered on and all Power-Good-LEDs are lit. Then enable the following inputs, e.g. by connecting them with a jumpper to a power rail:

- power enable: high
- pll down: high
- pll enable: high
