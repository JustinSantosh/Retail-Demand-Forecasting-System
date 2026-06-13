from app.config import DEFAULT_DATA_PATH
from app.forecasting.features import aggregation_diagnostics, aggregate_daily, choose_aggregation_level
from app.forecasting.parser import load_and_parse


def main() -> None:
    parsed = load_and_parse(DEFAULT_DATA_PATH)
    selected_level = choose_aggregation_level(parsed.records)
    daily = aggregate_daily(parsed.records, selected_level)
    diagnostics = aggregation_diagnostics(parsed.records)
    target = parsed.records["target"]
    by_category = parsed.records.groupby("category")["target"].sum().sort_values(ascending=False).head(8)
    by_store = parsed.records.groupby("store_key")["target"].sum().sort_values(ascending=False).head(8)
    print("RetailIQ India dataset verification")
    print(f"rows loaded: {len(parsed.raw)}")
    print(f"rows after cleaning: {len(parsed.records)}")
    print(f"detected columns: {parsed.detected_columns}")
    print(f"target column: {parsed.target_column} ({parsed.target_label})")
    print(f"date range: {parsed.records['date'].min().date()} to {parsed.records['date'].max().date()}")
    print(f"number of stores: {parsed.records['store_key'].nunique()}")
    print(f"number of products/categories: {parsed.records['product_key'].nunique()}")
    print(f"missing values: {int(parsed.records.isna().sum().sum())}")
    print(f"target min: {target.min():.3f}")
    print(f"target max: {target.max():.3f}")
    print(f"target mean: {target.mean():.3f}")
    print(f"target median: {target.median():.3f}")
    print(f"zero or near-zero target values: {(target <= 1).mean() * 100:.2f}%")
    print("sales distribution by product/category:")
    for name, value in by_category.items():
        print(f"  {name}: {value:.2f}")
    print("sales distribution by store/region:")
    for name, value in by_store.items():
        print(f"  {name}: {value:.2f}")
    print("aggregation diagnostics:")
    for level, values in diagnostics.items():
        sparse = values["density"] < 0.35 or values["near_zero_pct"] >= 45
        print(
            f"  {level}: rows={values['rows']} combinations={values['combinations']} "
            f"density={values['density']:.2f} near_zero={values['near_zero_pct']:.2f}% sparse={sparse}"
        )
    print(f"selected aggregation level: {selected_level} ({diagnostics[selected_level]['label']})")
    print(f"aggregated rows: {len(daily)}")
    for warning in parsed.warnings or []:
        print(f"warning: {warning}")


if __name__ == "__main__":
    main()
