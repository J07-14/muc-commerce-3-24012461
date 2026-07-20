from pathlib import Path

import pandas as pd


def _read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, encoding="utf-8-sig")


def load_dashboard_data(base_dir: Path, selected_category: str = "全部") -> dict:
    data_dir = base_dir / "data"
    metrics_df = _read_csv(data_dir / "overall_metrics.csv")
    category_df = _read_csv(data_dir / "category_analysis.csv")
    segment_df = _read_csv(data_dir / "segment_analysis.csv")

    metric_map = dict(zip(metrics_df["指标"], metrics_df["数值"]))
    metrics = [
        {"label": "总用户数", "value": f"{int(metric_map['用户数']):,}", "note": "人"},
        {"label": "流失用户", "value": f"{int(metric_map['流失人数']):,}", "note": "人"},
        {"label": "总体流失率", "value": f"{metric_map['流失率']:.1%}", "note": "%"},
        {"label": "平均订单数", "value": f"{metric_map['平均订单数']:.2f}", "note": "单"},
    ]

    categories = ["全部", *category_df["PreferedOrderCat"].tolist()]
    table_df = category_df.copy()
    if selected_category != "全部":
        table_df = table_df[table_df["PreferedOrderCat"] == selected_category]

    table_df = table_df.rename(
        columns={
            "PreferedOrderCat": "偏好品类",
            "用户数": "用户数",
            "流失率": "流失率",
            "平均订单数": "平均订单数",
        }
    )[["偏好品类", "用户数", "流失率", "平均订单数"]]
    table_df["流失率"] = table_df["流失率"].map(lambda value: f"{value:.1%}")
    table_df["平均订单数"] = table_df["平均订单数"].map(lambda value: f"{value:.2f}")

    worst_stage = segment_df.loc[segment_df["流失率"].idxmax(), "TenureGroup"]
    worst_rate = segment_df["流失率"].max()
    insight = f'生命周期各阶段中，"{worst_stage}"的流失率最高（{worst_rate:.1%}），需重点关注新用户引导与早期留存。'

    return {
        "metrics": metrics,
        "categories": categories,
        "category_rows": table_df.to_dict("records"),
        "insight": insight,
    }


def load_segment_data(base_dir: Path) -> dict:
    data_dir = base_dir / "data"
    segment_df = _read_csv(data_dir / "segment_analysis.csv")

    rows = segment_df.rename(
        columns={
            "TenureGroup": "生命周期阶段",
            "用户数": "用户数",
            "流失人数": "流失人数",
            "流失率": "流失率",
        }
    ).to_dict("records")

    for row in rows:
        row["流失率"] = f"{float(row['流失率']):.1%}"

    worst = segment_df.loc[segment_df["流失率"].idxmax()]
    insight = (
        f'生命周期各阶段中，"{worst["TenureGroup"]}"的流失风险最高，'
        f'流失率达{worst["流失率"]:.1%}（共{int(worst["流失人数"]):,}人），'
        f'建议优化新用户引导流程以提升早期留存。'
    )

    return {"rows": rows, "insight": insight}
