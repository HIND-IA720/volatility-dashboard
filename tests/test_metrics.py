"""Tests des indicateurs de volatilité, sur des données dont on connaît le résultat."""
import numpy as np
import pandas as pd
import pytest

from src.metrics import (TRADING_DAYS, compute_indicators, drawdown, log_returns,
                         percentile_rank, realized_vol, top_shocks, vol_regime, zscore)


def make_prices(daily_vol: float = 0.02, n: int = 2000, seed: int = 0) -> pd.DataFrame:
    """Prix simulés avec une volatilité journalière connue."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2020-01-01", periods=n)
    close = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, daily_vol, n))), index=idx)
    return pd.DataFrame({"Open": close, "High": close * 1.01, "Low": close * 0.99,
                         "Close": close, "Volume": 1000})


def test_log_returns():
    close = pd.Series([100.0, 110.0, 99.0])
    r = log_returns(close)
    assert len(r) == 2
    assert r.iloc[0] == pytest.approx(np.log(1.1))


def test_constant_price_has_zero_volatility():
    r = pd.Series(np.zeros(30))
    assert realized_vol(r, 20).dropna().eq(0).all()


def test_annualized_vol_matches_known_value():
    """2 % par jour doit donner environ 2 % x sqrt(252) = 31,7 % par an."""
    r = log_returns(make_prices(daily_vol=0.02)["Close"])
    vol = realized_vol(r, len(r)).iloc[-1]
    assert vol == pytest.approx(0.02 * np.sqrt(TRADING_DAYS), rel=0.05)


def test_percentile_and_zscore():
    s = pd.Series(range(1, 101), dtype=float)
    assert percentile_rank(s) == 100
    assert zscore(s) > 1.5


def test_drawdown():
    close = pd.Series([100.0, 120.0, 90.0, 130.0])
    dd = drawdown(close)
    assert dd.iloc[2] == pytest.approx(-0.25)
    assert dd.iloc[3] == 0
    assert (dd <= 0).all()


@pytest.mark.parametrize("p, expected", [(95, "Très élevée"), (75, "Élevée"), (50, "Normale"), (10, "Basse")])
def test_vol_regime(p, expected):
    assert vol_regime(p) == expected


def test_top_shocks_finds_the_crash():
    prices = make_prices()
    crash_day = prices.index[1000]
    prices.loc[crash_day:, ["Open", "High", "Low", "Close"]] *= 0.6
    shocks = top_shocks(prices, n=3)
    assert shocks.index[0] == crash_day
    assert shocks["Variation"].iloc[0] == pytest.approx(-0.4, abs=0.05)


def test_compute_indicators_columns():
    ind = compute_indicators(make_prices())
    for col in ["Vol 20j", "Vol 60j", "Vol 252j", "Vol EWMA", "Vol Parkinson 20j", "Drawdown"]:
        assert col in ind.columns
    assert ind["Vol 20j"].dropna().gt(0).all()