import pandas as pd

from biathlon.features.race_features import build_basic_race_features


def test_build_basic_race_features_adds_targets():
    df = pd.DataFrame({"rank": [1, 8, 11]})
    out = build_basic_race_features(df)

    assert "is_top10" in out.columns
    assert out["is_top10"].tolist() == [1, 1, 0]
    assert out["is_podium"].tolist() == [1, 0, 0]
