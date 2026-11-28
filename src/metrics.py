"""Calcul des indicateurs de volatilité."""
import numpy as np
import pandas as pd

TRADING_DAYS = 252  # nombre de jours de bourse par an


def log_returns(close: pd.Series) -> pd.Series:
    """Rendements logarithmiques journaliers."""
    return np.log(close / close.shift(1)).dropna()


def realized_vol(returns: pd.Series, window: int) -> pd.Series:
    """Volatilité historique glissante, annualisée (close-to-close)."""
    return returns.rolling(window).std() * np.sqrt(TRADING_DAYS)


def parkinson_vol(high: pd.Series, low: pd.Series, window: int) -> pd.Series:
    """Volatilité de Parkinson : utilise l'amplitude haut/bas de la journée."""
    hl = np.log(high / low) ** 2
    return np.sqrt(hl.rolling(window).mean() / (4 * np.log(2)) * TRADING_DAYS)


def ewma_vol(returns: pd.Series, lam: float = 0.94) -> pd.Series:
    """Volatilité EWMA (RiskMetrics) : réagit vite aux chocs récents."""
    var = (returns ** 2).ewm(alpha=1 - lam, adjust=False).mean()
    return np.sqrt(var * TRADING_DAYS)


def percentile_rank(series: pd.Series) -> float:
    """Position de la dernière valeur dans tout l'historique (0-100)."""
    s = series.dropna()
    return float((s <= s.iloc[-1]).mean() * 100)


def zscore(series: pd.Series) -> float:
    """Écart de la dernière valeur à la moyenne historique, en écarts-types."""
    s = series.dropna()
    return float((s.iloc[-1] - s.mean()) / s.std())


def drawdown(close: pd.Series) -> pd.Series:
    """Baisse depuis le plus haut historique (0 = au plus haut)."""
    return close / close.cummax() - 1


def vol_regime(percentile: float) -> str:
    """Traduit un percentile en régime lisible pour un gérant."""
    if percentile >= 90:
        return "Très élevée"
    if percentile >= 70:
        return "Élevée"
    if percentile >= 30:
        return "Normale"
    return "Basse"


def compute_indicators(prices: pd.DataFrame) -> pd.DataFrame:
    """Construit le tableau de tous les indicateurs à partir des prix OHLC."""
    ret = log_returns(prices["Close"])
    out = pd.DataFrame(index=ret.index)
    out["Close"] = prices["Close"]
    out["Rendement"] = ret
    out["Vol 20j"] = realized_vol(ret, 20)
    out["Vol 60j"] = realized_vol(ret, 60)
    out["Vol 252j"] = realized_vol(ret, 252)
    out["Vol EWMA"] = ewma_vol(ret)
    out["Vol Parkinson 20j"] = parkinson_vol(prices["High"], prices["Low"], 20)
    out["Drawdown"] = drawdown(prices["Close"])
    return out



def top_shocks(prices: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    """Les n plus fortes variations journalières, décomposées en gap d'ouverture et séance."""
    close = prices["Close"]
    prev = close.shift(1)
    df = pd.DataFrame({
        "Clôture (€)": close,
        "Variation": close / prev - 1,
        "Gap d'ouverture": prices["Open"] / prev - 1,
        "Pendant la séance": close / prices["Open"] - 1,
    }).dropna()
    return df.loc[df["Variation"].abs().nlargest(n).index]