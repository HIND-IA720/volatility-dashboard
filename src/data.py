"""Récupération et mise en cache des données de marché."""
from pathlib import Path

import pandas as pd
import yfinance as yf

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

TICKERS = {
    "Siemens Energy": "ENR.DE",
    "Euro Stoxx 50": "^STOXX50E",
}

# Introduction en bourse de Siemens Energy : 28/09/2020
START_DATE = "2020-09-28"


def _cache_path(ticker: str) -> Path:
    safe = ticker.replace("^", "").replace(".", "_")
    return DATA_DIR / f"{safe}.csv"


def _read_cache(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, index_col="Date", parse_dates=True)


def download_prices(ticker: str, start: str = START_DATE) -> pd.DataFrame:
    """Télécharge les prix OHLCV ajustés depuis Yahoo Finance."""
    df = yf.Ticker(ticker).history(start=start, auto_adjust=True)
    if df.empty:
        raise ValueError(f"Aucune donnée reçue pour {ticker}")
    df.index = pd.to_datetime(df.index).tz_localize(None)
    df.index.name = "Date"
    return df[["Open", "High", "Low", "Close", "Volume"]]


def load_prices(ticker: str, refresh: bool = False) -> pd.DataFrame:
    """Charge les prix : cache local en priorité, Yahoo Finance sinon."""
    path = _cache_path(ticker)
    if path.exists() and not refresh:
        return _read_cache(path)
    try:
        df = download_prices(ticker)
    except Exception as exc:
        if path.exists():
            return _read_cache(path)
        raise RuntimeError(
            f"Téléchargement impossible pour {ticker} et aucun cache local"
        ) from exc
    DATA_DIR.mkdir(exist_ok=True)
    df.to_csv(path)
    return df