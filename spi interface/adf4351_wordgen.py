#!/usr/bin/env python3
"""Generate ADF4351 register words from a small JSON settings file."""

import argparse
import json
import math
from pathlib import Path
from typing import NoReturn


ADF4351_MIN_VCO_HZ = 2_200_000_000
ADF4351_MAX_VCO_HZ = 4_400_000_000
ADF4351_MAX_PFD_HZ = 32_000_000
ADF4351_MAX_MODULUS = 4095
ADF4351_MAX_R_COUNTER = 1023
RF_OUTPUT_DIVIDERS = (1, 2, 4, 8, 16, 32, 64)
RF_OUTPUT_POWER_CODES = {-4: 0, -1: 1, 2: 2, 5: 3}
CHARGE_PUMP_CURRENT_CODES = {
    0.31: 0,
    0.63: 1,
    0.94: 2,
    1.25: 3,
    1.56: 4,
    1.88: 5,
    2.19: 6,
    2.50: 7,
    2.81: 8,
    3.13: 9,
    3.44: 10,
    3.75: 11,
    4.06: 12,
    4.38: 13,
    4.69: 14,
    5.00: 15,
}


def fail(message: str) -> NoReturn:
    raise SystemExit(f"Error: {message}")


def get_rf_output_divider(output_hz: int) -> int:
    for divider in RF_OUTPUT_DIVIDERS:
        vco_hz = output_hz * divider
        if ADF4351_MIN_VCO_HZ <= vco_hz <= ADF4351_MAX_VCO_HZ:
            return divider
    fail("output frequency cannot place the VCO within 2.2 to 4.4 GHz")


def build_registers(settings):
    try:
        reference_hz = int(settings["reference_hz"])
        output_hz = int(settings["output_hz"])
        channel_spacing_hz = int(settings["channel_spacing_hz"])
        r_counter = int(settings["reference_counter"])
        output_power_dbm = int(settings["output_power_dbm"])
        charge_pump_ma = round(float(settings["charge_pump_current_ma"]), 2)
        doubler = bool(settings["reference_doubler"])
        divide_by_2 = bool(settings["reference_divide_by_2"])
        rf_enabled = bool(settings["rf_output_enabled"])
        polarity = settings["phase_detector_polarity"].lower()
        r3_template = int(settings["register3_template_word"], 0)
        r5_template = int(settings["register5_template_word"], 0)
    except (KeyError, TypeError, ValueError) as exc:
        fail(f"invalid or missing setting: {exc}")

    if reference_hz <= 0 or output_hz <= 0 or channel_spacing_hz <= 0:
        fail("reference_hz, output_hz, and channel_spacing_hz must be positive")
    if not 1 <= r_counter <= ADF4351_MAX_R_COUNTER:
        fail("reference_counter must be from 1 through 1023")
    if output_power_dbm not in RF_OUTPUT_POWER_CODES:
        fail("output_power_dbm must be one of -4, -1, 2, or 5")
    if charge_pump_ma not in CHARGE_PUMP_CURRENT_CODES:
        fail("charge_pump_current_ma must be one of the values listed in PLL_SETTINGS.md")
    if polarity not in ("positive", "negative"):
        fail('phase_detector_polarity must be "positive" or "negative"')
    if (r3_template & 0x7) != 3 or (r5_template & 0x7) != 5:
        fail("register3_template_word and register5_template_word must be R3 and R5 words")

    pfd_hz = reference_hz * (2 if doubler else 1)
    pfd_hz //= r_counter * (2 if divide_by_2 else 1)
    if pfd_hz > ADF4351_MAX_PFD_HZ:
        fail("PFD frequency exceeds the ADF4351 32 MHz limit")

    divider = get_rf_output_divider(output_hz)
    vco_hz = output_hz * divider
    # Keep the band-select clock at or below 125 kHz for conservative operation.
    band_select_divider = (pfd_hz + 124_999) // 125_000
    if not 1 <= band_select_divider <= 255:
        fail("PFD is too high for the 125 kHz band-select clock setting")

    modulus = int(pfd_hz / channel_spacing_hz + 0.5)
    if not 2 <= modulus <= ADF4351_MAX_MODULUS:
        fail("channel spacing produces a MOD value outside the range 2 through 4095")
    actual_spacing_hz = pfd_hz / modulus

    n_divider = vco_hz / pfd_hz
    integer = math.floor(n_divider)
    fractional = int((n_divider - integer) * modulus + 0.5)
    if fractional >= modulus:
        integer += 1
        fractional = 0
    if integer >= 75:
        prescaler_89 = True
    elif integer >= 23:
        prescaler_89 = False
    else:
        fail("integer N divider is too small for either supported prescaler")

    actual_vco_hz = pfd_hz * (integer + fractional / modulus)
    actual_output_hz = actual_vco_hz / divider

    reg0 = (integer << 15) | (fractional << 3)
    reg1 = ((1 if prescaler_89 else 0) << 27) | (1 << 15) | (modulus << 3) | 1

    cp_code = CHARGE_PUMP_CURRENT_CODES[charge_pump_ma]
    reg2 = (
        (int(doubler) << 25)
        | (int(divide_by_2) << 24)
        | (r_counter << 14)
        | (cp_code << 9)
        | ((1 if polarity == "positive" else 0) << 6)
        | 2
    )

    divider_code = RF_OUTPUT_DIVIDERS.index(divider)
    reg4 = (
        (1 << 23)  # Fundamental VCO feedback
        | (divider_code << 20)
        | (band_select_divider << 12)
        | (int(rf_enabled) << 5)
        | (RF_OUTPUT_POWER_CODES[output_power_dbm] << 3)
        | 4
    )

    words = {
        5: r5_template,
        4: reg4,
        3: r3_template,
        2: reg2,
        1: reg1,
        0: reg0,
    }
    details = {
        "pfd_hz": pfd_hz,
        "vco_hz": vco_hz,
        "actual_output_hz": actual_output_hz,
        "actual_spacing_hz": actual_spacing_hz,
        "divider": divider,
        "integer": integer,
        "fractional": fractional,
        "modulus": modulus,
        "prescaler": "8/9" if prescaler_89 else "4/5",
        "band_select_divider": band_select_divider,
    }
    return words, details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "settings",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parents[0] / "adf4351_settings.json",
        help="settings JSON (defaults to adf4351_settings.json in the project root)",
    )
    args = parser.parse_args()

    try:
        settings = json.loads(args.settings.read_text(encoding="utf-8"))
    except OSError as exc:
        fail(str(exc))
    except json.JSONDecodeError as exc:
        fail(f"invalid JSON: {exc}")

    words, details = build_registers(settings)
    print(f"PFD: {details['pfd_hz'] / 1e6:.6f} MHz")
    print(f"VCO: {details['vco_hz'] / 1e9:.9f} GHz (RF divider /{details['divider']})")
    print(
        f"Calculated RF output: {details['actual_output_hz'] / 1e9:.9f} GHz "
        f"(requested {int(settings['output_hz']) / 1e9:.9f} GHz)"
    )
    print(
        f"N = {details['integer']} + {details['fractional']}/{details['modulus']}; "
        f"prescaler {details['prescaler']}"
    )
    print(
        f"Actual channel step: {details['actual_spacing_hz'] / 1e6:.9f} MHz; "
        f"R4 band-select divider: {details['band_select_divider']}"
    )
    print("\nPaste these entries into adf4351InitSequence (MSB-first SPI words):")
    for address, word in words.items():
        print(f"    {{{address}U, 0x{word:08X}U}},")


if __name__ == "__main__":
    main()