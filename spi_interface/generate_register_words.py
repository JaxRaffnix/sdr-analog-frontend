from dataclasses import dataclass
from enum import Enum
import math
import typer
from rich.console import Console
from rich.table import Table

ADF4351_MIN_VCO_GHZ = 2.2
ADF4351_MAX_VCO_GHZ = 4.4
ADF4351_MAX_PFD_MHZ = 32
ADF4351_MAX_MODULUS = 4095
ADF4351_MAX_R_COUNTER = 1023
MAX_BAND_SELECT_DIVIDER = 255
MAX_BAND_SELECT_FREQUENCY_HZ = 125_000
RF_OUTPUT_DIVIDERS = (1, 2, 4, 8, 16, 32, 64)
RF_OUTPUT_POWER_LEVELS_DBM = (-4, -1, 2, 5)
CHARGE_PUMP_CURRENT_LEVELS_MA = (0.31, 0.63, 0.94, 1.25, 1.56, 1.88, 2.19, 2.50, 2.81, 3.13, 3.44, 3.75, 4.06, 4.38, 4.69, 5.00,)
RF_OUTPUT_POWER_CODES_DBM: dict[float, int] = {
    -4.0: 0,
    -1.0: 1,
    2.0: 2,
    5.0: 3,
}
REGISTER_3_TEMPLATE_WORD = 0x008004B3
REGISTER_5_TEMPLATE_WORD = 0x00580005

app = typer.Typer(
    name="generate_register_words",
    help="Generate ADF4351 PLL SPI register words from parameters.",
    add_completion=False,
)
console = Console()


class Polarity(str, Enum):
    positive = "positive"
    negative = "negative"


@dataclass(frozen=True)
class ConfigurationParameters:
    rf_output_divider: int
    reference_counter: int
    reference_doubler: int
    reference_divide_by_2: int
    integer_value: int
    fractional_value: int
    modulus_value: int
    rf_output_power_dbm: float
    phase_detector_polarity: Polarity
    charge_pump_current_ma: float
    pfd_frequency_hz: float
    n_divider: float
    target_vco_frequency_hz: float
    actual_vco_frequency_hz: float
    actual_output_frequency_hz: float
    vco_channel_step_hz: float
    rf_channel_step_hz: float
    prescaler: str
    band_select_divider: int


def validate_parameters(
    output_frequency_ghz: float,
    reference_frequency_mhz: float,
    rf_output_divider: int,
    reference_counter: int,
    reference_doubler: int,
    reference_divide_by_2: int,
    integer_value: int,
    fractional_value: int,
    modulus_value: int,
    rf_output_power_dbm: float,
    phase_detector_polarity: Polarity,
    charge_pump_current_ma: float,
) -> None:
    if not math.isfinite(output_frequency_ghz) or output_frequency_ghz <= 0:
        raise typer.BadParameter(
            "must be a finite positive frequency",
            param_hint="--output-frequency-ghz",
        )
    if not math.isfinite(reference_frequency_mhz) or reference_frequency_mhz <= 0:
        raise typer.BadParameter(
            "must be a finite positive frequency",
            param_hint="--reference-frequency-mhz",
        )
    if rf_output_divider not in RF_OUTPUT_DIVIDERS:
        raise typer.BadParameter(
            f"must be one of {', '.join(map(str, RF_OUTPUT_DIVIDERS))}",
            param_hint="--rf-output-divider",
        )
    vco_frequency_ghz = output_frequency_ghz * rf_output_divider
    if not ADF4351_MIN_VCO_GHZ <= vco_frequency_ghz <= ADF4351_MAX_VCO_GHZ:
        raise typer.BadParameter(
            "RF output frequency and divider must place the VCO from 2.2 to 4.4 GHz",
            param_hint="--rf-output-divider",
        )
    if not 1 <= reference_counter <= ADF4351_MAX_R_COUNTER:
        raise typer.BadParameter(
            "must be from 1 through 1023",
            param_hint="--reference-counter",
        )
    if reference_doubler not in (0, 1):
        raise typer.BadParameter(
            "must be 0 (disabled) or 1 (enabled)",
            param_hint="--reference-doubler",
        )
    if reference_divide_by_2 not in (0, 1):
        raise typer.BadParameter(
            "must be 0 (disabled) or 1 (enabled)",
            param_hint="--reference-divide-by-2",
        )
    if not 23 <= integer_value <= 65535:
        raise typer.BadParameter(
            "must be from 23 through 65535 for the supported prescalers",
            param_hint="--integer-value",
        )
    if not 2 <= modulus_value <= ADF4351_MAX_MODULUS:
        raise typer.BadParameter(
            "must be from 2 through 4095",
            param_hint="--modulus-value",
        )
    if not 0 <= fractional_value < modulus_value:
        raise typer.BadParameter(
            "must be from 0 through MOD - 1",
            param_hint="--fractional-value",
        )
    if rf_output_power_dbm not in RF_OUTPUT_POWER_LEVELS_DBM:
        raise typer.BadParameter(
            "must be one of -4, -1, 2, or 5 dBm",
            param_hint="--rf-output-power-dbm",
        )
    if phase_detector_polarity not in (Polarity.positive, Polarity.negative):
        raise typer.BadParameter(
            'must be "positive" or "negative"',
            param_hint="--phase-detector-polarity",
        )
    if (
        not math.isfinite(charge_pump_current_ma)
        or round(charge_pump_current_ma, 2) not in CHARGE_PUMP_CURRENT_LEVELS_MA
    ):
        raise typer.BadParameter(
            "must be one of the ADF4351 charge-pump current settings "
            "(0.31 to 5.00 mA)",
            param_hint="--charge-pump-current-ma",
        )

    config = calculate_configuration_parameters(
        output_frequency_ghz,
        reference_frequency_mhz,
        rf_output_divider,
        reference_counter,
        reference_doubler,
        reference_divide_by_2,
        integer_value,
        fractional_value,
        modulus_value,
        rf_output_power_dbm,
        phase_detector_polarity,
        charge_pump_current_ma,
    )
    

def calculate_configuration_parameters(
    output_frequency_ghz: float,
    reference_frequency_mhz: float,
    rf_output_divider: int,
    reference_counter: int,
    reference_doubler: int,
    reference_divide_by_2: int,
    integer_value: int,
    fractional_value: int,
    modulus_value: int,
    rf_output_power_dbm: float,
    phase_detector_polarity: Polarity,
    charge_pump_current_ma: float,
) -> ConfigurationParameters:
    pfd_frequency_hz = (
        reference_frequency_mhz
        * 1_000_000
        * (1 + reference_doubler)
        / (reference_counter * (1 + reference_divide_by_2))
    )
    if not math.isfinite(pfd_frequency_hz) or pfd_frequency_hz <= 0:
        raise typer.BadParameter(
            "must produce a finite positive PFD frequency",
            param_hint="--reference-frequency-mhz",
        )
    if pfd_frequency_hz > ADF4351_MAX_PFD_MHZ * 1_000_000:
        raise typer.BadParameter(
            "configured PFD frequency exceeds the ADF4351 32 MHz limit",
            param_hint="--reference-frequency-mhz",
        )
    
    n_divider = integer_value + fractional_value / modulus_value
    target_vco_frequency_hz = output_frequency_ghz * 1_000_000_000 * rf_output_divider
    actual_vco_frequency_hz = pfd_frequency_hz * n_divider

    band_select_divider = math.ceil(pfd_frequency_hz / MAX_BAND_SELECT_FREQUENCY_HZ)
    if not 1 <= band_select_divider <= MAX_BAND_SELECT_DIVIDER:
        raise typer.BadParameter(
            "configured PFD frequency is too high for the 125 kHz band-select clock",
            param_hint="--reference-frequency-mhz",
        )

    prescaler = "8/9" if integer_value >= 75 else "4/5"
    
    return ConfigurationParameters(
        rf_output_divider=rf_output_divider,
        reference_counter=reference_counter,
        reference_doubler=reference_doubler,
        reference_divide_by_2=reference_divide_by_2,
        integer_value=integer_value,
        fractional_value=fractional_value,
        modulus_value=modulus_value,
        rf_output_power_dbm=rf_output_power_dbm,
        phase_detector_polarity=phase_detector_polarity,
        charge_pump_current_ma=charge_pump_current_ma,
        pfd_frequency_hz=pfd_frequency_hz,
        n_divider=n_divider,
        target_vco_frequency_hz=target_vco_frequency_hz,
        actual_vco_frequency_hz=actual_vco_frequency_hz,
        actual_output_frequency_hz=actual_vco_frequency_hz / rf_output_divider,
        vco_channel_step_hz=pfd_frequency_hz / modulus_value,
        rf_channel_step_hz=pfd_frequency_hz / (modulus_value * rf_output_divider),
        prescaler=prescaler,
        band_select_divider=band_select_divider,
    )


def create_register_words(config: ConfigurationParameters) -> dict[int, int]:
    charge_pump_code = CHARGE_PUMP_CURRENT_LEVELS_MA.index(
        round(config.charge_pump_current_ma, 2)
    )
    output_power_code = RF_OUTPUT_POWER_CODES_DBM[config.rf_output_power_dbm]
    output_divider_code = RF_OUTPUT_DIVIDERS.index(config.rf_output_divider)

    register_0 = (config.integer_value << 15) | (config.fractional_value << 3)
    register_1 = (
        (int(config.prescaler == "8/9") << 27)
        | (1 << 15)
        | (config.modulus_value << 3)
        | 1
    )
    register_2 = (
        (config.reference_doubler << 25)
        | (config.reference_divide_by_2 << 24)
        | (config.reference_counter << 14)
        | (charge_pump_code << 9)
        | (int(config.phase_detector_polarity is Polarity.positive) << 6)
        | 2
    )
    register_4 = (
        (1 << 23)
        | (output_divider_code << 20)
        | (config.band_select_divider << 12)
        | (1 << 5)
        | (output_power_code << 3)
        | 4
    )

    return {
        5: REGISTER_5_TEMPLATE_WORD,
        4: register_4,
        3: REGISTER_3_TEMPLATE_WORD,
        2: register_2,
        1: register_1,
        0: register_0,
    }


@app.command()
def main(
    output_frequency_ghz: float = typer.Option(
        1.6,
        "--output-frequency-ghz",
        "--out",
        help="Target RF output frequency.",
    ),
    reference_frequency_mhz: float = typer.Option(
        26.0,
        "--reference-frequency-mhz",
        "--ref",
        help="Reference clock frequency.",
    ),
    rf_output_divider: int = typer.Option(
        2,
        "--rf-output-divider",
        "--b",
        help="RF output divider B (e.g., 1, 2, 4, 8, 16, 32, 64).",
    ),
    reference_counter: int = typer.Option(
        1,
        "--reference-counter",
        "--r-counter",
        help="Reference R-counter divider value R.",
    ),
    reference_doubler: int = typer.Option(
        1,
        "--reference-doubler",
        "--ref-doubler",
        min=0,
        max=1,
        help="Reference doubler D (0 = disabled, 1 = enabled).",
    ),
    reference_divide_by_2: int = typer.Option(
        1,
        "--reference-divide-by-2",
        "--ref-div2",
        min=0,
        max=1,
        help="Reference divide-by-2 T (0 = disabled, 1 = enabled).",
    ),
    integer_value: int = typer.Option(
        123,
        "--integer-value",
        "--int",
        help="Integer N-divider value (INT).",
    ),
    fractional_value: int = typer.Option(
        1,
        "--fractional-value",
        "--frac",
        help="Fractional division numerator (FRAC).",
    ),
    modulus_value: int = typer.Option(
        13,
        "--modulus-value",
        "--mod",
        help="Fractional modulus denominator (MOD).",
    ),
    rf_output_power_dbm: float = typer.Option(
        2.0,
        "--rf-output-power-dbm",
        "--power-dbm",
        help="RF output power setting.",
    ),
    phase_detector_polarity: Polarity = typer.Option(
        Polarity.positive,
        "--phase-detector-polarity",
        "--pd-polarity",
        help="Phase detector polarity.",
    ),
    charge_pump_current_ma: float = typer.Option(
        2.5,
        "--charge-pump-current-ma",
        "--cp-current-ma",
        help="Charge pump current.",
    ),
) -> None:
    """Display PLL parameters, calculated configuration, and register words."""
    validate_parameters(
        output_frequency_ghz,
        reference_frequency_mhz,
        rf_output_divider,
        reference_counter,
        reference_doubler,
        reference_divide_by_2,
        integer_value,
        fractional_value,
        modulus_value,
        rf_output_power_dbm,
        phase_detector_polarity,
        charge_pump_current_ma,
    )

    param_table = Table(title="ADF4351 Input Parameters")
    param_table.add_column("Parameter", style="cyan", no_wrap=True)
    param_table.add_column("Value", style="magenta")
    param_table.add_row("RF Output Frequency", f"{output_frequency_ghz} GHz")
    param_table.add_row("Reference Frequency", f"{reference_frequency_mhz} MHz")
    param_table.add_row("RF Output Divider (B)", str(rf_output_divider))
    param_table.add_row("R-Counter (R)", str(reference_counter))
    param_table.add_row("Reference Doubler (D)", str(reference_doubler))
    param_table.add_row("Reference Divide-by-2 (T)", str(reference_divide_by_2))
    param_table.add_row("Integer (INT)", str(integer_value))
    param_table.add_row("Fractional (FRAC)", str(fractional_value))
    param_table.add_row("Modulus (MOD)", str(modulus_value))
    param_table.add_row("RF Output Power", f"{rf_output_power_dbm} dBm")
    param_table.add_row("Phase Detector Polarity", phase_detector_polarity.value)
    param_table.add_row("Charge Pump Current", f"{charge_pump_current_ma} mA")
    console.print(param_table)

    config = calculate_configuration_parameters(
        output_frequency_ghz,
        reference_frequency_mhz,
        rf_output_divider,
        reference_counter,
        reference_doubler,
        reference_divide_by_2,
        integer_value,
        fractional_value,
        modulus_value,
        rf_output_power_dbm,
        phase_detector_polarity,
        charge_pump_current_ma,
    )

    config_table = Table(title="Calculated Configuration")
    config_table.add_column("Parameter", style="cyan", no_wrap=True)
    config_table.add_column("Value", style="magenta")
    config_table.add_row("PFD Frequency", f"{config.pfd_frequency_hz / 1_000_000:.6f} MHz")
    config_table.add_row("Target VCO Frequency", f"{config.target_vco_frequency_hz / 1_000_000_000:.9f} GHz")
    config_table.add_row("Calculated VCO Frequency", f"{config.actual_vco_frequency_hz / 1_000_000_000:.9f} GHz")
    config_table.add_row("Actual RF Output Frequency", f"{config.actual_output_frequency_hz / 1_000_000_000:.9f} GHz")
    config_table.add_row("N Divider", f"{config.n_divider:.9f}")
    config_table.add_row("VCO Channel Step", f"{config.vco_channel_step_hz / 1_000_000:.6f} MHz")
    config_table.add_row("RF Output Channel Step", f"{config.rf_channel_step_hz / 1_000_000:.6f} MHz")
    config_table.add_row("Prescaler", config.prescaler)
    config_table.add_row("Band-Select Divider", str(config.band_select_divider))
    console.print(config_table)

    register_words = create_register_words(config)
    reg_table = Table(title="ADF4351 Register Words")
    reg_table.add_column("Register", style="cyan")
    reg_table.add_column("32-Bit Word (Hex)", style="yellow")
    for reg_idx, word in register_words.items():
        reg_table.add_row(f"R{reg_idx}", f"0x{word:08X}")
    console.print(reg_table)


if __name__ == "__main__":
    app()