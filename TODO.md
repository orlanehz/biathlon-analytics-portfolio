# TODO - Biathlon Analytics Portfolio

## High Priority
- [ ] Improve future race detection logic in `src/biathlon/data/build_future_races.py`
  - Current rule: `startTime > today (UTC date)`
  - Target rule: `startTime > now (UTC datetime)`
  - Handle timezone edge cases (local race timezone vs UTC)
  - Add a fallback/report when `startTime` is missing

## ML Improvements
- [ ] Add a lightweight feature store (`data/features/` + manifest + build script)
- [ ] Add threshold tuning (`recall@precision>=X`) on validation year
- [ ] Add class imbalance strategy (`class_weight='balanced'` and benchmark)
- [ ] Add rolling athlete features (last 3/5 races)
- [ ] Add feature importance export and chart for portfolio

## Data Quality
- [ ] Add null-rate report per feature for training_set
- [ ] Add duplicate race-athlete checks before training
- [ ] Add schema drift check between train and future_races

## Dashboard
- [ ] Add a model page with top predicted athletes for future races
- [ ] Add filters by discipline, nation, season
