import numpy as np
import pandas as pd

from src.analysis import integrate_monthly, period_label
from src.clean_visitors import clean_number, extract_year_month, normalize_market, select_current_value_column


def test_current_year_column_selected_after_order_change():
    frame = pd.DataFrame(np.nan, index=range(10), columns=range(7), dtype=object)
    frame.iloc[5, 3] = 2024
    frame.iloc[5, 4] = 2025
    frame.iloc[9, 0] = "總數"
    frame.iloc[9, 3] = 2_720_584
    frame.iloc[9, 4] = 3_068_920
    assert select_current_value_column(frame, 9, 2025) == 4


def test_zero_and_missing_tokens_are_distinct():
    assert clean_number("-") == 0
    assert np.isnan(clean_number(".."))


def test_market_label_normalization():
    assert normalize_market("香港特區") == "香港"
    assert normalize_market("台灣地區") == "台灣"


def test_one_and_two_digit_filename_months_are_supported():
    assert extract_year_month("C_MV_TAB_2020_M6") == (2020, 6)
    assert extract_year_month("C_MV_FR_2020_M06") == (2020, 6)


def test_analysis_periods_include_the_2019_baseline():
    assert period_label("2019-12") == "Baseline 2019"
    assert period_label("2020-01") == "Disruption 2020-2022"
    assert period_label("2023-01") == "Recovery 2023+"


def test_monthly_merge_is_one_to_one_and_yoy_is_t_minus_12():
    months = pd.period_range("2019-01", periods=13, freq="M").astype(str)
    visitors = pd.DataFrame(
        {
            "month": months,
            "total_visitors": range(100, 113),
            "same_day_visitors": range(40, 53),
            "overnight_visitors": [60] * 13,
            "type_reconciliation_difference": [0] * 13,
        }
    )
    hotels = pd.DataFrame({"month": months, "occupancy_rate": [0.8] * 13})
    integrated = integrate_monthly(visitors, hotels)
    expected = (112 / 100 - 1) * 100
    assert len(integrated) == 13
    assert integrated.loc[12, "visitor_yoy_pct"] == expected
    assert np.isclose(integrated.loc[12, "recovery_index_2019"], 112)

