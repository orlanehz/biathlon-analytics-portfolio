# Data Dictionary (MVP)

## Sources

- Database: `Analysis`
  - `OverallRecords`, `OverallRecordsTitles`
  - `Athletes`
  - `Trends`
  - `PrizeMoney`
  - `SeasonStatistics`
  - `TeamStatistics`
  - `Teams`, `NationsLists`
  - `VenuesRaces`, `VenuesTotals`, `VenuesList`
  - `SeasonScores`

- Database: `Results`
  - `Races`, `RacesList`

## Analytical outputs

- `data/processed/dim_athlete.parquet`
- `data/processed/fact_races.parquet`
- `data/processed/dim_race_list.parquet`
