import pandas as pd


def add_india_seasonality(df: pd.DataFrame, date_col: str = "date") -> pd.DataFrame:
    dates = pd.to_datetime(df[date_col])
    month = dates.dt.month
    day = dates.dt.day
    out = df.copy()
    out["is_diwali_season"] = month.isin([10, 11]).astype(int)
    out["is_holi_season"] = (month == 3).astype(int)
    out["is_eid_season"] = month.isin([3, 4, 5]).astype(int)
    out["is_navratri_season"] = month.isin([9, 10]).astype(int)
    out["is_christmas_newyear_season"] = (((month == 12) & (day >= 20)) | ((month == 1) & (day <= 7))).astype(int)
    out["is_festival_month"] = (
        out[["is_diwali_season", "is_holi_season", "is_eid_season", "is_navratri_season", "is_christmas_newyear_season"]]
        .max(axis=1)
        .astype(int)
    )
    out["is_salary_week"] = (day <= 7).astype(int)
    out["is_summer"] = month.isin([3, 4, 5, 6]).astype(int)
    out["is_monsoon"] = month.isin([6, 7, 8, 9]).astype(int)
    out["is_winter"] = month.isin([11, 12, 1, 2]).astype(int)
    return out

