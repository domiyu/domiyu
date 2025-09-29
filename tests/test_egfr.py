import pytest

from egfr import (
    calculate_all_egfr,
    calculate_egfr,
    ckd_epi_2009,
    ckd_epi_2021,
    mdrd_2006,
)


def test_ckd_epi_2021_reference_value():
    result = ckd_epi_2021(creatinine_mg_dl=1.0, age=60, sex="female")
    assert result == pytest.approx(64.4950003539, rel=1e-6)


def test_ckd_epi_2009_reference_value():
    result = ckd_epi_2009(creatinine_mg_dl=1.0, age=60, sex="female")
    assert result == pytest.approx(61.1850516175, rel=1e-6)


def test_mdrd_reference_value():
    result = mdrd_2006(creatinine_mg_dl=1.0, age=60, sex="female")
    assert result == pytest.approx(56.5558130402, rel=1e-6)


def test_calculate_dispatches_equations():
    female_args = dict(creatinine_mg_dl=1.0, age=60, sex="female")
    assert calculate_egfr(**female_args, equation="ckd-epi-2021") == pytest.approx(
        ckd_epi_2021(**female_args),
        rel=1e-12,
    )
    assert calculate_egfr(**female_args, equation="ckd-epi-2009") == pytest.approx(
        ckd_epi_2009(**female_args),
        rel=1e-12,
    )
    assert calculate_egfr(**female_args, equation="mdrd-2006") == pytest.approx(
        mdrd_2006(**female_args),
        rel=1e-12,
    )


def test_invalid_inputs_raise():
    with pytest.raises(ValueError):
        ckd_epi_2021(creatinine_mg_dl=0, age=60, sex="female")
    with pytest.raises(ValueError):
        ckd_epi_2021(creatinine_mg_dl=1, age=0, sex="female")
    with pytest.raises(ValueError):
        ckd_epi_2021(creatinine_mg_dl=1, age=60, sex="other")


def test_invalid_equation_raises():
    with pytest.raises(ValueError):
        calculate_egfr(1.0, 60, "female", equation="unknown")


def test_calculate_all_returns_consistent_values():
    female_args = dict(creatinine_mg_dl=1.0, age=60, sex="female")
    all_results = calculate_all_egfr(**female_args)

    assert set(all_results) == {"ckd-epi-2021", "ckd-epi-2009", "mdrd-2006"}
    assert all_results["ckd-epi-2021"] == pytest.approx(
        ckd_epi_2021(**female_args), rel=1e-12
    )
    assert all_results["ckd-epi-2009"] == pytest.approx(
        ckd_epi_2009(**female_args), rel=1e-12
    )
    assert all_results["mdrd-2006"] == pytest.approx(
        mdrd_2006(**female_args), rel=1e-12
    )


def test_calculate_egfr_rejects_all_equation():
    with pytest.raises(ValueError):
        calculate_egfr(1.0, 60, "female", equation="all")
