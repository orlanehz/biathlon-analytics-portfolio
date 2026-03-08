from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class MongoConfig:
    uri: str
    db_analysis: str
    db_results: str


@dataclass(frozen=True)
class CollectionsConfig:
    analysis: dict[str, str]
    results: dict[str, str]


def get_mongo_config() -> MongoConfig:
    uri = os.getenv("MONGO_URI", "")
    if not uri:
        raise ValueError("MONGO_URI is missing. Copy .env.example to .env and set credentials.")

    return MongoConfig(
        uri=uri,
        db_analysis=os.getenv("MONGO_DB_ANALYSIS", "Analysis"),
        db_results=os.getenv("MONGO_DB_RESULTS", "Results"),
    )


def get_collections_config() -> CollectionsConfig:
    return CollectionsConfig(
        analysis={
            "overall_records": os.getenv("COLL_OVERALL_RECORDS", "OverallRecords"),
            "overall_records_titles": os.getenv(
                "COLL_OVERALL_RECORDS_TITLES", "OverallRecordsTitles"
            ),
            "athletes": os.getenv("COLL_ATHLETES", "Athletes"),
            "trends": os.getenv("COLL_TRENDS", "Trends"),
            "prize_money": os.getenv("COLL_PRIZE_MONEY", "PrizeMoney"),
            "season_stats_athletes": os.getenv("COLL_SEASON_STATS_ATHLETES", "SeasonStatistics"),
            "season_stats_teams": os.getenv("COLL_SEASON_STATS_TEAMS", "TeamStatistics"),
            "teams": os.getenv("COLL_TEAMS", "Teams"),
            "nations_lists": os.getenv("COLL_NATIONS_LISTS", "NationsLists"),
            "venues_races": os.getenv("COLL_VENUES_RACES", "VenuesRaces"),
            "venues_totals": os.getenv("COLL_VENUES_TOTALS", "VenuesTotals"),
            "venues_list": os.getenv("COLL_VENUES_LIST", "VenuesList"),
            "season_scores": os.getenv("COLL_SEASON_SCORES", "SeasonScores"),
        },
        results={
            "races": os.getenv("COLL_RACES", "Races"),
            "races_list": os.getenv("COLL_RACES_LIST", "RacesList"),
        },
    )
