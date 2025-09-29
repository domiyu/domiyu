"""Utility functions for estimating glomerular filtration rate (eGFR).

This module exposes helpers for the CKD-EPI (2009 and 2021) as well as the
MDRD Study equations.  The serum creatinine inputs are expected to be measured
in mg/dL and ages in years.  The functions return the eGFR expressed as
mL/min/1.73 m^2.
"""
from __future__ import annotations

import argparse
from typing import Dict, Literal

Sex = Literal["male", "female"]
Equation = Literal["ckd-epi-2021", "ckd-epi-2009", "mdrd-2006", "all"]


def _validate_common_inputs(creatinine_mg_dl: float, age: float, sex: Sex) -> None:
    if creatinine_mg_dl <= 0:
        raise ValueError("Serum creatinine must be a positive value in mg/dL.")
    if age <= 0:
        raise ValueError("Age must be a positive value in years.")
    if sex not in ("male", "female"):
        raise ValueError("Sex must be either 'male' or 'female'.")


def ckd_epi_2021(creatinine_mg_dl: float, age: float, sex: Sex) -> float:
    """Calculate eGFR using the 2021 CKD-EPI creatinine equation.

    The race-free CKD-EPI 2021 equation is described by Inker et al., NEJM 2021.
    See https://www.nejm.org/doi/full/10.1056/NEJMoa2102953
    """

    _validate_common_inputs(creatinine_mg_dl, age, sex)

    kappa = 0.7 if sex == "female" else 0.9
    alpha = -0.241 if sex == "female" else -0.302
    female_multiplier = 1.012 if sex == "female" else 1.0

    ratio = creatinine_mg_dl / kappa
    result = (
        142
        * min(ratio, 1) ** alpha
        * max(ratio, 1) ** -1.200
        * 0.9938 ** age
        * female_multiplier
    )
    return result


def ckd_epi_2009(
    creatinine_mg_dl: float,
    age: float,
    sex: Sex,
    *,
    is_black: bool = False,
) -> float:
    """Calculate eGFR using the 2009 CKD-EPI creatinine equation."""

    _validate_common_inputs(creatinine_mg_dl, age, sex)

    kappa = 0.7 if sex == "female" else 0.9
    alpha = -0.329 if sex == "female" else -0.411
    female_multiplier = 1.018 if sex == "female" else 1.0
    race_multiplier = 1.159 if is_black else 1.0

    ratio = creatinine_mg_dl / kappa
    result = (
        141
        * min(ratio, 1) ** alpha
        * max(ratio, 1) ** -1.209
        * 0.993 ** age
        * female_multiplier
        * race_multiplier
    )
    return result


def mdrd_2006(
    creatinine_mg_dl: float,
    age: float,
    sex: Sex,
    *,
    is_black: bool = False,
) -> float:
    """Calculate eGFR using the 2006 MDRD Study equation."""

    _validate_common_inputs(creatinine_mg_dl, age, sex)

    female_multiplier = 0.742 if sex == "female" else 1.0
    race_multiplier = 1.212 if is_black else 1.0

    result = (
        175
        * creatinine_mg_dl ** -1.154
        * age ** -0.203
        * female_multiplier
        * race_multiplier
    )
    return result


def calculate_egfr(
    creatinine_mg_dl: float,
    age: float,
    sex: Sex,
    *,
    equation: Equation = "ckd-epi-2021",
    is_black: bool = False,
) -> float:
    """Dispatch helper to compute eGFR using the desired equation."""

    if equation == "all":
        raise ValueError(
            "Use 'calculate_all_egfr' when requesting results for all equations."
        )

    if equation == "ckd-epi-2021":
        return ckd_epi_2021(creatinine_mg_dl, age, sex)
    if equation == "ckd-epi-2009":
        return ckd_epi_2009(creatinine_mg_dl, age, sex, is_black=is_black)
    if equation == "mdrd-2006":
        return mdrd_2006(creatinine_mg_dl, age, sex, is_black=is_black)

    raise ValueError(
        "Unsupported equation. Choose from 'ckd-epi-2021', 'ckd-epi-2009', or 'mdrd-2006'."
    )


__all__ = [
    "Equation",
    "Sex",
    "calculate_egfr",
    "calculate_all_egfr",
    "ckd_epi_2009",
    "ckd_epi_2021",
    "mdrd_2006",
]


def calculate_all_egfr(
    creatinine_mg_dl: float,
    age: float,
    sex: Sex,
    *,
    is_black: bool = False,
) -> Dict[str, float]:
    """Return the eGFR for each supported equation in a single call."""

    return {
        "ckd-epi-2021": ckd_epi_2021(creatinine_mg_dl, age, sex),
        "ckd-epi-2009": ckd_epi_2009(
            creatinine_mg_dl, age, sex, is_black=is_black
        ),
        "mdrd-2006": mdrd_2006(creatinine_mg_dl, age, sex, is_black=is_black),
    }


def main() -> None:
    """CLI entry point for quick calculations from the command line."""

    parser = argparse.ArgumentParser(
        description="Calculate estimated glomerular filtration rate (eGFR)."
    )
    parser.add_argument(
        "--creatinine",
        type=float,
        required=True,
        help="Serum creatinine in mg/dL.",
    )
    parser.add_argument(
        "--age",
        type=float,
        required=True,
        help="Age in years.",
    )
    parser.add_argument(
        "--sex",
        choices=["male", "female"],
        required=True,
        help="Biological sex used by the equation.",
    )
    parser.add_argument(
        "--equation",
        choices=["ckd-epi-2021", "ckd-epi-2009", "mdrd-2006", "all"],
        default="ckd-epi-2021",
        help="Which equation to apply (default: ckd-epi-2021).",
    )
    parser.add_argument(
        "--black",
        action="store_true",
        help="Set if the patient is Black (used only in race-adjusted equations).",
    )

    args = parser.parse_args()

    if args.equation == "all":
        results = calculate_all_egfr(
            args.creatinine, args.age, args.sex, is_black=args.black
        )
        for equation_name, value in results.items():
            print(f"eGFR ({equation_name}): {value:.2f} mL/min/1.73 m^2")
    else:
        result = calculate_egfr(
            args.creatinine,
            args.age,
            args.sex,
            equation=args.equation,
            is_black=args.black,
        )
        print(f"eGFR ({args.equation}): {result:.2f} mL/min/1.73 m^2")


if __name__ == "__main__":  # pragma: no cover - CLI entry point
    main()
