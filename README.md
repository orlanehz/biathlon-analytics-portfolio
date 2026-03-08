# Biathlon Analytics Portfolio

Projet portfolio data autour du biathlon avec trois axes:
- BI / exploration (`feature/dashboard-biathlon-analytics`)
- ML prédiction de performance (`feature/ml-race-outcome-prediction`)
- Modélisation tactique (`feature/tactical-tradeoff-model`)

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
make extract
make validate
make dashboard
```

## MongoDB (sources)

Deux bases sont utilisées:
- `Analysis`
- `Results`

Les collections sont configurées dans `.env` et centralisées dans `src/biathlon/config.py`.

## Roadmap des branches

- `main`: fondation data + docs
- `feature/dashboard-biathlon-analytics`: dashboard Streamlit
- `feature/ml-race-outcome-prediction`: baseline ML + évaluation
- `feature/tactical-tradeoff-model`: simulateur vitesse/précision tir
- `feature/deep-learning-sequence-modeling`: modèles séquentiels

## Commandes utiles

```bash
make extract          # extrait MongoDB -> data/raw
make validate         # contrôles qualité de base
make build-marts      # construit des tables analytiques simplifiées
make metadata         # génère docs/metadata_report.md (stats + schéma)
make dashboard        # lance l'app Streamlit
make test             # exécute les tests
```
