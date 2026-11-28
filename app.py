"""Dashboard d'analyse de la volatilité - Siemens Energy."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from src.data import TICKERS, load_prices
from src.metrics import compute_indicators, percentile_rank, top_shocks, vol_regime, zscore
from src.style import (GOLD, GREY, LINE, NAVY, REGIME_COLORS, TEAL, TERRACOTTA, apply_style,
                       footer, hero, kpi_cards, lecture, section, verdict)

st.set_page_config(page_title="Volatilité · Siemens Energy", page_icon="📈", layout="wide")
apply_style()

TICKER = TICKERS["Siemens Energy"]
BENCH = TICKERS["Euro Stoxx 50"]
VOL_COLS = ["Vol 20j", "Vol 60j", "Vol 252j", "Vol EWMA", "Vol Parkinson 20j"]
PERIODS = {"6 mois": 126, "1 an": 252, "3 ans": 756, "Depuis l'IPO": None}
EVENTS = {
    "2023-06-23": "Siemens Gamesa : défauts d'éoliennes, retrait des prévisions",
    "2023-10-26": "Demande de garanties à l'État allemand",
    "2025-01-27": "Choc DeepSeek : vente massive des valeurs liées à l'IA",
    "2024-11-13": "Résultats annuels, objectifs moyen terme relevés",
    "2022-01-21": "3e avertissement sur résultats de Siemens Gamesa en 9 mois",
}


@st.cache_data(ttl=3600)
def get_prices(ticker: str, refresh: bool = False) -> pd.DataFrame:
    return load_prices(ticker, refresh=refresh)


@st.cache_data(ttl=3600)
def get_data(ticker: str, refresh: bool = False) -> pd.DataFrame:
    return compute_indicators(get_prices(ticker, refresh=refresh))


def pct(x: float, signed: bool = False) -> str:
    """Format français : 77,1 %."""
    s = f"{x * 100:+.1f}" if signed else f"{x * 100:.1f}"
    return s.replace(".", ",") + " %"


def num(x: float, d: int = 1) -> str:
    """Nombre au format français : 3,3."""
    return f"{x:.{d}f}".replace(".", ",")


def show(fig: go.Figure) -> None:
    st.plotly_chart(fig, width="stretch", theme=None)


# ---------- Barre latérale ----------
st.sidebar.markdown("## Paramètres")
period = st.sidebar.radio("Période affichée", list(PERIODS), index=1)
vol_ref = st.sidebar.selectbox("Mesure de référence", VOL_COLS, index=0)
if st.sidebar.button("Mettre à jour les données", width="stretch"):
    st.cache_data.clear()
    get_data(TICKER, refresh=True)
    get_data(BENCH, refresh=True)
st.sidebar.markdown("---")
st.sidebar.caption(
    "Les statistiques (percentile, médiane, z-score) sont toujours calculées sur tout "
    "l'historique depuis l'IPO. La période ne change que la fenêtre affichée."
)

ind = get_data(TICKER)
bench = get_data(BENCH)
prices = get_prices(TICKER)
shocks = top_shocks(prices, n=5)

n = PERIODS[period]
view = ind if n is None else ind.iloc[-n:]

vol = ind[vol_ref].dropna()
current = vol.iloc[-1]
p_rank = percentile_rank(vol)
z = zscore(vol)
regime = vol_regime(p_rank)
color = REGIME_COLORS[regime]
p50, p90 = vol.quantile([0.5, 0.9])
change_1m = current - vol.iloc[-21]

# ---------- En-tête ----------
hero(
    "Analyse de risque · Actions européennes",
    "Siemens Energy — volatilité du titre",
    f"ENR.DE · Xetra · données du {ind.index[0]:%d/%m/%Y} au {ind.index[-1]:%d/%m/%Y} · volatilités annualisées",
)
verdict(
    f"Volatilité actuelle ({vol_ref}) : <b>{pct(current)}</b>, plus élevée que "
    f"<b>{p_rank:.0f} %</b> des séances depuis l'IPO. Régime de volatilité <b>{regime.lower()}</b>.",
    color,
)
kpi_cards([
    ("Volatilité actuelle", pct(current), f"{pct(change_1m, True)} sur 1 mois", color),
    ("Percentile historique", f"{p_rank:.0f}<sup>e</sup>", "rang depuis l'IPO", color),
    ("Z-score", f"{z:+.2f}".replace(".", ","), "écarts-types vs moyenne", NAVY),
    ("Médiane historique", pct(p50), f"90e percentile : {pct(p90)}", NAVY),
    ("Drawdown actuel", pct(ind["Drawdown"].iloc[-1]), "depuis le plus haut historique", TERRACOTTA),
])

# ---------- 1. Évolution ----------
section("01", "Évolution de la volatilité", "Comment le niveau de risque a-t-il évolué ?")
fig = go.Figure()
top = max(view[["Vol 20j", "Vol 60j", "Vol 252j", "Vol EWMA"]].max().max(), p90) * 1.08
fig.add_hrect(y0=p90, y1=top, fillcolor=TERRACOTTA, opacity=0.06, line_width=0)
fig.add_annotation(x=0, xref="paper", y=p90, text="au-delà du 90e percentile", showarrow=False,
                   xanchor="left", yanchor="bottom", font=dict(color=TERRACOTTA, size=11))
styles = {"Vol 20j": (NAVY, 2.2, "solid"), "Vol 60j": (TEAL, 1.4, "solid"),
          "Vol 252j": (GOLD, 1.6, "solid"), "Vol EWMA": (GREY, 1.2, "dot")}
for col, (c, w, d) in styles.items():
    fig.add_trace(go.Scatter(x=view.index, y=view[col], name=col,
                             line=dict(color=c, width=w + (1 if col == vol_ref else 0), dash=d)))
fig.add_hline(y=p50, line_dash="dash", line_color=GREY, line_width=1)
fig.add_annotation(x=1, xref="paper", y=p50, text="médiane", showarrow=False,
                   xanchor="right", yanchor="bottom", font=dict(color=GREY, size=11))
for date, row in shocks.iterrows():
    if date >= view.index[0]:
        fig.add_vline(x=date, line_dash="dot", line_color=TERRACOTTA, opacity=0.6)
        fig.add_annotation(x=date, y=1.02, yref="paper", text=pct(row["Variation"], True),
                           showarrow=False, font=dict(color=TERRACOTTA, size=11))
fig.update_layout(height=430, yaxis_tickformat=".0%", hovermode="x unified")
show(fig)

v20, v252 = ind["Vol 20j"].iloc[-1], ind["Vol 252j"].iloc[-1]
if v20 > 1.2 * v252:
    trend = (f"la Vol 20j ({pct(v20)}) dépasse nettement la Vol 252j ({pct(v252)}) : "
             "le risque s'est <b>accéléré récemment</b>, ce n'est pas un niveau de fond.")
elif v20 < 0.8 * v252:
    trend = (f"la Vol 20j ({pct(v20)}) est bien sous la Vol 252j ({pct(v252)}) : "
             "le titre traverse une <b>phase de calme relatif</b>.")
else:
    trend = (f"la Vol 20j ({pct(v20)}) est proche de la Vol 252j ({pct(v252)}) : "
             "le risque récent est <b>en ligne avec son niveau annuel</b>.")
lecture(f"{trend[0].upper() + trend[1:]} Les pointillés marquent les 5 plus fortes séances depuis l'IPO (section 05).")

# ---------- 2. Situation actuelle ----------
section("02", "Situation actuelle vs historique", "Le niveau actuel est-il inhabituel ?")
left, right = st.columns([1.1, 1])

hist = go.Figure(go.Histogram(x=vol, nbinsx=50, marker_color=NAVY, opacity=0.35,
                              hovertemplate="%{x:.0%} : %{y} séances<extra></extra>"))
hist.add_vline(x=current, line_color=color, line_width=3)
hist.add_annotation(x=current, y=1, yref="paper", text=f"aujourd'hui · {pct(current)}",
                    showarrow=False, xanchor="left", xshift=6, font=dict(color=color, size=12))
hist.update_layout(title=dict(text=f"Distribution de la {vol_ref} depuis l'IPO", font=dict(size=14)),
                   height=360, xaxis_tickformat=".0%", yaxis_title="Nombre de séances",
                   showlegend=False, margin=dict(t=50))
with left:
    show(hist)

table = pd.DataFrame({
    "Actuelle": ind[VOL_COLS].iloc[-1],
    "Médiane": ind[VOL_COLS].median(),
    "Min": ind[VOL_COLS].min(),
    "Max": ind[VOL_COLS].max(),
    "Percentile": [percentile_rank(ind[c]) / 100 for c in VOL_COLS],
})
above = int((table["Actuelle"] > table["Médiane"]).sum())
with right:
    st.markdown("**Les cinq mesures de volatilité**")
    st.dataframe(table.style.format(pct), width="stretch")
    lecture(
        f"Seules <b>{100 - p_rank:.0f} %</b> des séances ont connu une volatilité plus forte. "
        f"<b>{above} mesures sur 5</b> sont au-dessus de leur médiane historique : "
        + ("le signal est <b>robuste</b>." if above >= 4 else "le signal est <b>à nuancer</b>.")
    )

# ---------- 3. Marché ----------
section("03", "Titre ou marché ?", "Le risque est-il propre à Siemens Energy ?")
both = pd.DataFrame({"Siemens Energy": ind["Vol 20j"], "Euro Stoxx 50": bench["Vol 20j"]}).dropna()
both["Ratio"] = both["Siemens Energy"] / both["Euro Stoxx 50"]
both_view = both if n is None else both.iloc[-n:]

fig2 = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.65, 0.35], vertical_spacing=0.07)
fig2.add_trace(go.Scatter(x=both_view.index, y=both_view["Siemens Energy"], name="Vol 20j Siemens Energy",
                          line=dict(color=NAVY, width=2)), row=1, col=1)
fig2.add_trace(go.Scatter(x=both_view.index, y=both_view["Euro Stoxx 50"], name="Vol 20j Euro Stoxx 50",
                          line=dict(color=GOLD, width=2)), row=1, col=1)
fig2.add_trace(go.Scatter(x=both_view.index, y=both_view["Ratio"], name="Ratio titre / indice",
                          line=dict(color=TEAL, width=1.5), fill="tozeroy",
                          fillcolor="rgba(42,127,130,0.08)"), row=2, col=1)
fig2.add_hline(y=both["Ratio"].median(), line_dash="dash", line_color=GREY, line_width=1, row=2, col=1)
fig2.update_yaxes(tickformat=".0%", row=1, col=1)
fig2.update_yaxes(title_text="Ratio", row=2, col=1)
fig2.update_layout(height=480, hovermode="x unified")
show(fig2)

ratio_now, ratio_med = both["Ratio"].iloc[-1], both["Ratio"].median()
bench_rank = percentile_rank(bench["Vol 20j"])
if ratio_now > 1.15 * ratio_med:
    origin = "le risque actuel est surtout <b>spécifique au titre</b>"
elif bench_rank >= 70:
    origin = "la hausse reflète surtout un <b>stress de marché</b>"
else:
    origin = "le titre évolue <b>en ligne avec son écart habituel</b> au marché"
lecture(
    f"Siemens Energy est aujourd'hui <b>{num(ratio_now)}x</b> plus volatile que l'Euro Stoxx 50 "
    f"(médiane historique {num(ratio_med)}x), avec un indice au {bench_rank:.0f}<sup>e</sup> percentile "
    f"de sa propre volatilité : {origin}."
)

# ---------- 4. Prix et drawdown ----------
section("04", "Prix et drawdown", "Quelle perte depuis le plus haut ?")
fig3 = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.65, 0.35], vertical_spacing=0.07)
fig3.add_trace(go.Scatter(x=view.index, y=view["Close"], name="Cours de clôture",
                          line=dict(color=NAVY, width=1.8)), row=1, col=1)
fig3.add_trace(go.Scatter(x=view.index, y=view["Drawdown"], name="Drawdown", fill="tozeroy",
                          line=dict(color=TERRACOTTA, width=1.2),
                          fillcolor="rgba(181,82,59,0.15)"), row=2, col=1)
fig3.update_yaxes(title_text="Cours (€)", row=1, col=1)
fig3.update_yaxes(title_text="Drawdown", tickformat=".0%", row=2, col=1)
fig3.update_layout(height=460, hovermode="x unified", showlegend=False)
show(fig3)

peak_date = ind["Close"].idxmax()
dd_min_date = ind["Drawdown"].idxmin()
lecture(
    f"Plus haut historique le <b>{peak_date:%d/%m/%Y}</b> à <b>{num(ind['Close'].max(), 2)} €</b> ; "
    f"le titre en est aujourd'hui à <b>{pct(ind['Drawdown'].iloc[-1])}</b>. "
    f"Pire drawdown : {pct(ind['Drawdown'].min())} le {dd_min_date:%d/%m/%Y}."
)

# ---------- 5. Jours de choc ----------
section("05", "Les jours de choc", "D'où viennent les pics de volatilité ?")
shocks_display = shocks.copy()
shocks_display["Contexte"] = [EVENTS.get(d.strftime("%Y-%m-%d"), "") for d in shocks_display.index]
shocks_display.index = shocks_display.index.strftime("%d/%m/%Y")
st.dataframe(
    shocks_display.style.format({"Clôture (€)": lambda x: num(x, 2),
                                 "Variation": lambda x: pct(x, True),
                                 "Gap d'ouverture": lambda x: pct(x, True),
                                 "Pendant la séance": lambda x: pct(x, True)}),
    width="stretch",
)
gap_led = int((shocks["Gap d'ouverture"].abs() > shocks["Pendant la séance"].abs()).sum())
lecture(
    f"<b>{gap_led} chocs sur 5</b> se sont surtout produits entre deux séances (gap d'ouverture), "
    "après une annonce faite hors marché. La volatilité de Parkinson, fondée sur l'amplitude "
    "intrajournalière, ne les capte pas : aucune mesure ne suffit seule. Une seule séance extrême "
    "reste 20 jours dans la Vol 20j, d'où les « plateaux » du graphique 01."
)

# ---------- Méthodologie ----------
with st.expander("Méthodologie et limites"):
    st.markdown("""
- **Rendements** : logarithmiques journaliers, à partir des cours de clôture ajustés.
- **Volatilité historique** : écart-type glissant des rendements × √252 (annualisation).
  20j ≈ 1 mois, 60j ≈ 1 trimestre, 252j ≈ 1 an.
- **EWMA (λ = 0,94, RiskMetrics)** : pondère davantage les jours récents, réagit plus vite aux chocs.
- **Parkinson** : estimateur fondé sur l'amplitude haut/bas de la séance, plus efficace à fenêtre égale.
- **Percentile** : part des séances depuis l'IPO où la volatilité était inférieure ou égale au niveau actuel.
- **Z-score** : écart au niveau moyen historique, en nombre d'écarts-types.
- **Jours de choc** : variation = clôture / clôture veille − 1 ; gap = ouverture / clôture veille − 1 ;
  séance = clôture / ouverture − 1. Contexte : presse financière (Reuters, Bloomberg, CNBC).
- **Limites** : données Yahoo Finance (source non officielle) ; historique court (IPO en septembre 2020) ;
  la volatilité historique décrit le passé et ne constitue pas une prévision.
""")

footer("Hind Ait Temghart · Test technique Sanso Longchamp AM · Novembre 2026",
       f"Source : Yahoo Finance · dernière séance {ind.index[-1]:%d/%m/%Y}")