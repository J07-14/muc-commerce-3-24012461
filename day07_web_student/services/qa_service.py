from pathlib import Path

import pandas as pd


def answer_question(base_dir: Path, question: str) -> str:
    data_dir = base_dir / "data"
    metrics_df = pd.read_csv(data_dir / "overall_metrics.csv", encoding="utf-8-sig")
    metrics = dict(zip(metrics_df["指标"], metrics_df["数值"]))
    normalized = question.replace(" ", "").lower()

    if any(word in normalized for word in ["多少用户", "用户数", "总用户"]):
        return f"数据集中共有{int(metrics['用户数']):,}名用户。"
    if any(word in normalized for word in ["流失率", "流失比例"]):
        return f"总体流失率为{metrics['流失率']:.1%}，共{int(metrics['流失人数']):,}名用户已流失。"
    if any(word in normalized for word in ["品类", "偏好", "类别", "分类"]):
        category_df = pd.read_csv(data_dir / "category_analysis.csv", encoding="utf-8-sig")
        top_cat = category_df.loc[category_df["用户数"].idxmax(), "PreferedOrderCat"]
        worst_cat = category_df.loc[category_df["流失率"].idxmax(), "PreferedOrderCat"]
        return (
            f"共有5个偏好品类。用户数最多的品类是{top_cat}；"
            f"流失率最高的品类是{worst_cat}（{category_df['流失率'].max():.1%}）。"
        )
    if any(word in normalized for word in ["生命周期", "阶段风险", "新用户", "留存"]):
        seg_df = pd.read_csv(data_dir / "segment_analysis.csv", encoding="utf-8-sig")
        worst = seg_df.loc[seg_df["流失率"].idxmax()]
        return (
            f"生命周期中流失风险最高的是{worst['TenureGroup']}，"
            f"流失率达{worst['流失率']:.1%}（共{int(worst['流失人数']):,}人流失）。"
        )
    if any(word in normalized for word in ["订单", "平均订单", "人均订单"]):
        return f"用户平均订单数为{metrics['平均订单数']:.2f}，订单数中位数为{int(metrics['订单数中位数'])}。"

    return (
        "请问你想了解什么？我可以回答总用户数、流失率、偏好品类、生命周期风险和订单情况。"
    )
