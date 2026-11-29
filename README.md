# Dashboard d'analyse de la volatilité — Siemens Energy

[![Ouvrir l'application](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://volatility-dashboard-6tw68mykpvgg5uo7dnnvns.streamlit.app)

**▶ Application en ligne : https://volatility-dashboard-6tw68mykpvgg5uo7dnnvns.streamlit.app**

L'objectif de ce projet est de donner à un gérant de portefeuille un outil simple pour répondre rapidement à deux questions :

1. Comment la volatilité du titre a-t-elle évolué ?
2. La situation actuelle est-elle inhabituelle par rapport à son historique ?

J'ai choisi de travailler sur **Siemens Energy (ENR.DE)**, que je compare à l'**Euro Stoxx 50**. Le titre est intéressant à étudier : il a connu plusieurs chocs très violents depuis son introduction en bourse, ce qui permet de voir comment chaque mesure de volatilité réagit.

![Aperçu du dashboard](screenshots/01_synthese.png)

---

## Lancer l'application

Le plus simple est d'utiliser la [version en ligne](https://volatility-dashboard-6tw68mykpvgg5uo7dnnvns.streamlit.app), qui ne demande aucune installation.

Pour la lancer en local (Python 3.10 ou plus récent) :

```bash
git clone https://github.com/HIND-IA720/volatility-dashboard.git
cd volatility-dashboard

python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

L'application s'ouvre sur http://localhost:8501. Les données sont déjà dans le dossier `data/`, l'application fonctionne donc même sans connexion. Le bouton « Mettre à jour les données » permet de les retélécharger.

Pour lancer les tests :

```bash
python -m pytest -v
```

---

## Organisation du code

```
├── app.py                 # Interface : sections, graphiques et commentaires
├── src/
│   ├── data.py            # Récupération des données Yahoo Finance + cache local
│   ├── metrics.py         # Calculs : volatilités, percentile, drawdown, chocs
│   └── style.py           # Couleurs, typographie et composants visuels
├── tests/
│   └── test_metrics.py    # Tests des calculs
├── data/                  # Données de marché (CSV)
├── screenshots/           # Capture du dashboard
├── .streamlit/config.toml # Thème
└── requirements.txt
```

J'ai séparé les données, les calculs et l'affichage. Les calculs peuvent ainsi être testés seuls, et on pourrait changer de source de données ou d'interface sans les toucher.

---

## Mes choix

### Les données
J'ai utilisé **Yahoo Finance** (bibliothèque `yfinance`) : c'est gratuit, sans clé d'API, et on obtient les prix d'ouverture, plus haut, plus bas et clôture ajustés. Ce n'est pas une source officielle ; en production, j'utiliserais plutôt Bloomberg ou Refinitiv.

Je prends **tout l'historique depuis l'introduction en bourse** (28/09/2020). Les statistiques sont toujours calculées sur cette période complète, pour que la comparaison avec l'historique ait du sens ; le choix de période dans l'application ne change que ce qui est affiché.

J'ai ajouté l'**Euro Stoxx 50** pour pouvoir distinguer deux situations très différentes pour un gérant : un risque propre au titre, ou un stress général du marché.

### Les indicateurs
| Indicateur | Pourquoi je l'ai retenu |
|---|---|
| Volatilité historique 20j / 60j / 252j | Voir le risque à 1 mois, 1 trimestre et 1 an |
| EWMA (λ = 0,94) | Réagit plus vite aux chocs récents |
| Parkinson 20j | Utilise l'amplitude de la séance, mais ne voit pas les sauts entre deux séances |
| Percentile et z-score | Répondre directement à « est-ce inhabituel ? » |
| Ratio de volatilité titre / indice | Distinguer risque spécifique et stress de marché |
| Drawdown | La perte depuis le plus haut, telle que la vit un investisseur |
| Jours de choc | Comprendre d'où viennent les pics |

Toutes les volatilités sont annualisées (× √252).

### La présentation
J'ai voulu un dashboard qui se lit comme une note d'analyse plutôt qu'une suite de graphiques. Le bandeau du haut donne la conclusion tout de suite, avec une couleur qui suit le niveau de risque. Chaque section répond à une question précise et se termine par un court commentaire, mis à jour automatiquement avec les données.

---

## Ce que montrent les données (au 27/11/2026)

- **La volatilité actuelle est inhabituelle.** La volatilité sur 20 jours atteint 77,1 %, plus haut que 95 % des séances depuis 2020 (médiane : 41,3 %).
- **C'est une accélération récente.** Sur un an, la volatilité n'est que de 52,3 % : le dernier mois est nettement plus agité que l'année.
- **Le risque vient surtout du titre lui-même.** Siemens Energy est aujourd'hui 3,3 fois plus volatil que l'Euro Stoxx 50, contre 2,8 fois en temps normal.
- **Les grands pics s'expliquent par quelques séances.** Le retrait des prévisions de Siemens Gamesa (23/06/2023, −37 %), la demande de garanties à l'État (26/10/2023, −35 %) ou le choc DeepSeek (27/01/2025, −20 %) suffisent à faire exploser la volatilité pendant 20 jours.
- **Toutes les mesures ne racontent pas la même chose.** La volatilité de Parkinson (54 %) est bien plus basse que la volatilité classique (77 %), parce qu'une partie des mouvements se fait entre la clôture et l'ouverture du lendemain. C'est pour ça que j'ai gardé plusieurs mesures côte à côte.

---

## Vérification et fiabilité

- **Tests des calculs** : j'ai écrit 11 tests sur des cas dont je connais le résultat à l'avance. Par exemple, une action qui varie de 2 % par jour doit avoir une volatilité annuelle d'environ 31,7 %, et un krach simulé de −40 % doit être détecté comme le plus gros choc.
- **Contrôle sur les données réelles** : à chaque étape, j'ai vérifié que les résultats étaient cohérents avant de passer à la suite, par exemple en comprenant pourquoi un seul choc crée un « plateau » de 20 jours sur le graphique.
- **Sources des événements** : le contexte de chaque jour de choc a été vérifié dans la presse financière (Reuters, Bloomberg, CNBC).

---

## Limites et prochaines étapes

- **Données** : Yahoo Finance n'est pas une source officielle.
- **Le passé n'est pas une prévision** : la suite logique serait d'ajouter un modèle GARCH pour prévoir la volatilité, et de la comparer à la volatilité implicite des options, qui reflète l'anticipation du marché.
- **Historique court** : environ 6 ans de données, avec deux crises majeures qui pèsent lourd dans la distribution.
- **Pistes** : permettre de choisir n'importe quelle action européenne, ajouter des alertes quand un seuil est franchi, exporter un rapport PDF.

---

*Hind Ait Temghart — Novembre 2026*