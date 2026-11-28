# Dashboard d'analyse de la volatilité — Siemens Energy

Outil web destiné à un gérant de portefeuille pour répondre en quelques secondes à deux questions :

1. **Comment la volatilité du titre a-t-elle évolué ?**
2. **La situation actuelle est-elle inhabituelle par rapport à son historique ?**

Titre étudié : **Siemens Energy (ENR.DE, Xetra)**, comparé à l'**Euro Stoxx 50**.

---

## Lancer l'application

Prérequis : Python 3.10 ou plus récent.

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

L'application s'ouvre sur http://localhost:8501.
Les données sont déjà présentes dans `data/` : l'application fonctionne même hors ligne.
Le bouton **« Mettre à jour les données »** les retélécharge depuis Yahoo Finance.

Lancer les tests :

```bash
python -m pytest -v
```

---

## Structure du projet

```
├── app.py                 # Interface Streamlit : sections, graphiques, lectures
├── src/
│   ├── data.py            # Téléchargement Yahoo Finance + cache CSV local
│   ├── metrics.py         # Calculs : rendements, volatilités, percentile, drawdown, chocs
│   └── style.py           # Identité visuelle : couleurs, typographie, composants
├── tests/
│   └── test_metrics.py    # 11 tests unitaires sur des données au résultat connu
├── data/                  # Données de marché en cache (CSV)
├── .streamlit/config.toml # Thème de l'application
└── requirements.txt
```

Le code sépare **données**, **calculs** et **présentation** : on peut changer de source de données ou d'interface sans toucher aux calculs, qui sont testés indépendamment.

---

## Démarche et choix

### Données
- **Source** : Yahoo Finance via `yfinance`. Gratuite, sans clé API, avec des prix OHLC ajustés. C'est une source non officielle, à remplacer par Bloomberg ou Refinitiv en production.
- **Période** : depuis l'introduction en bourse (28/09/2020), soit tout l'historique disponible. Les statistiques sont toujours calculées sur cette période complète ; le filtre de période ne change que l'affichage.
- **Indice de référence** : Euro Stoxx 50, pour distinguer le risque propre au titre du stress de marché.

### Indicateurs
| Indicateur | Pourquoi |
|---|---|
| Volatilité historique 20j / 60j / 252j | Lecture du risque à 1 mois, 1 trimestre, 1 an |
| EWMA (λ = 0,94, RiskMetrics) | Réagit plus vite aux chocs récents |
| Parkinson 20j | Utilise l'amplitude haut/bas de la séance ; plus efficace, mais ne voit pas les gaps entre séances |
| Percentile et z-score | Répondent directement à « est-ce inhabituel ? » |
| Ratio de volatilité titre / indice | Risque spécifique ou stress de marché ? |
| Drawdown | Le risque tel que le ressent un investisseur |
| Jours de choc | Expliquent les pics de volatilité |

Toutes les volatilités sont annualisées (× √252).

### Présentation
Chaque section répond à une question du gérant et se termine par un encadré **« Lecture »**, une phrase d'interprétation recalculée automatiquement avec les données. Le bandeau en haut donne la conclusion immédiatement, avec une couleur qui suit le régime de volatilité.

---

## Principaux constats (données au 27/11/2026)

- **La volatilité actuelle est inhabituelle** : la Vol 20j atteint **77,1 %**, au **95e percentile** de son historique (médiane : 41,3 %).
- **Le risque s'est accéléré récemment** : la Vol 20j dépasse nettement la Vol 252j (52,3 %). C'est une hausse récente, pas un niveau de fond.
- **Le risque est surtout propre au titre** : Siemens Energy est 3,3 fois plus volatil que l'Euro Stoxx 50, au-dessus de son ratio habituel (2,8).
- **Les pics historiques s'expliquent par des chocs ponctuels**, souvent survenus entre deux séances : retrait des prévisions de Siemens Gamesa (23/06/2023, −37 %), demande de garanties à l'État (26/10/2023, −35 %), choc DeepSeek (27/01/2025, −20 %).
- **Toutes les mesures ne voient pas la même chose** : la volatilité de Parkinson (54 %) est plus basse que la volatilité classique (77 %), car une partie des mouvements récents se produit entre la clôture et l'ouverture suivante. Aucune mesure ne suffit seule.

---

## Utilisation de l'IA

J'ai développé ce projet avec l'assistance de **Claude (Anthropic)**, utilisé comme un binôme de développement : génération de code, explication des concepts financiers, aide au débogage.

**Mon rôle :**
- définir le besoin, choisir le titre, les indicateurs et la structure du dashboard ;
- exécuter et **vérifier chaque étape** sur les données réelles avant de passer à la suivante ;
- interpréter les résultats, par exemple l'écart entre Parkinson et la volatilité classique, ou les « plateaux » de 20 jours créés par un seul choc ;
- **vérifier le contexte des jours de choc** dans la presse financière (Reuters, Bloomberg, CNBC) plutôt que de reprendre une explication générée ;
- concevoir l'identité visuelle.

**Les limites constatées, et comment je les ai gérées :**
- **Le code généré peut être faux sans planter.** J'ai donc écrit des tests sur des cas au résultat connu (par exemple : 2 %/jour doit donner 31,7 %/an).
- **L'IA peut inventer des faits.** Les événements de marché ont été vérifiés dans des sources de presse avant d'être ajoutés.
- **L'IA ne connaît pas l'environnement d'exécution.** Les problèmes d'installation, de terminal (PowerShell ou Git Bash) ou d'emplacement de fichiers ont dû être diagnostiqués à partir des messages d'erreur réels.
- **L'IA propose, l'analyste décide.** Le choix des indicateurs et leur interprétation pour un gérant restent un travail de jugement.

---

## Limites et pistes d'amélioration

- **Données** : Yahoo Finance n'est pas une source officielle. Il faudrait une source institutionnelle en production.
- **Volatilité historique ≠ prévision** : une prochaine étape serait un modèle GARCH pour prévoir la volatilité, et une comparaison avec la **volatilité implicite** des options (la vision du marché).
- **Historique court** (IPO en 2020) : les percentiles reposent sur environ 6 ans, avec deux crises majeures qui pèsent sur la distribution.
- **Extensions possibles** : choisir n'importe quel titre européen, ajouter des alertes automatiques quand un seuil de percentile est franchi, exporter un rapport PDF.

---

*Hind Ait Temghart — Novembre 2026*