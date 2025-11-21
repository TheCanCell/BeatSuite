import json
from pathlib import Path
import argparse

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

sns.set(style="whitegrid")

def load_one_day(path: Path) -> pd.DataFrame:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not data:
        return pd.DataFrame()
    day = data[0]
    rows = []
    for s in day.get("samples", []):
        rows.append({
            "sec_of_day": int(s.get("sec_of_day", 0)),
            "time": pd.to_timedelta(int(s.get("sec_of_day", 0)), unit="s"),
            "heart_rate": float(s.get("heart_rate", np.nan)),
            "hrv_rmssd": float(s.get("hrv_rmssd", np.nan)),
            "movement_index": float(s.get("movement_index", np.nan)),
            "activity": s.get("activity", "unknown"),
            "activity_level": float(s.get("activity_level", np.nan)) if s.get("activity_level") is not None else np.nan,
        })
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df["hour"] = (df["sec_of_day"] // 3600).astype(int)
    df["time_float"] = df["sec_of_day"] / 3600.0  # hours for plotting
    return df

def plot_hr_time(df: pd.DataFrame, out_dir: Path):
    plt.figure(figsize=(14,4))
    # line plot of HR over day; color by activity using alpha for readability
    activities = df["activity"].unique()
    palette = sns.color_palette("tab10", n_colors=len(activities))
    for i, act in enumerate(sorted(activities)):
        sub = df[df["activity"] == act]
        plt.plot(sub["time_float"], sub["heart_rate"], label=act, alpha=0.9, color=palette[i])
    plt.xlabel("Hour of day")
    plt.ylabel("Heart rate (bpm)")
    plt.xticks(range(0,25))
    plt.title("Heart rate over the day (by activity)")
    plt.legend(loc="upper right")
    plt.tight_layout()
    plt.savefig(out_dir / "hr_over_time.png", dpi=150)
    plt.close()

def plot_hr_by_activity(df: pd.DataFrame, out_dir: Path):
    plt.figure(figsize=(8,5))
    order = df.groupby("activity")["heart_rate"].median().sort_values().index
    sns.boxplot(x="activity", y="heart_rate", data=df, order=order)
    sns.stripplot(x="activity", y="heart_rate", data=df.sample(min(len(df), 1000)), color=".3", size=3, jitter=True, order=order)
    plt.title("Heart rate distribution by activity")
    plt.ylabel("Heart rate (bpm)")
    plt.xlabel("Activity")
    plt.tight_layout()
    plt.savefig(out_dir / "hr_by_activity.png", dpi=150)
    plt.close()

def plot_hr_vs_movement(df: pd.DataFrame, out_dir: Path):
    plt.figure(figsize=(8,6))
    sample = df.sample(min(len(df), 3000))
    sns.scatterplot(data=sample, x="movement_index", y="heart_rate", hue="activity", alpha=0.7, s=20, palette="tab10")
    plt.title("Heart rate vs movement index (sample)")
    plt.xlabel("Movement index")
    plt.ylabel("Heart rate (bpm)")
    plt.legend(bbox_to_anchor=(1.05,1), loc="upper left")
    plt.tight_layout()
    plt.savefig(out_dir / "hr_vs_movement.png", dpi=150)
    plt.close()

def plot_activity_hour_heatmap(df: pd.DataFrame, out_dir: Path):
    pivot = df.pivot_table(index="activity", columns="hour", values="heart_rate", aggfunc="mean")
    if pivot.empty:
        return
    order = pivot.median(axis=1).sort_values().index
    pivot = pivot.reindex(order)
    plt.figure(figsize=(12, max(3, 0.5 * len(pivot))))
    sns.heatmap(pivot, cmap="rocket_r", annot=False, cbar_kws={"label":"mean HR"})
    plt.title("Mean heart rate heatmap (activity × hour)")
    plt.ylabel("Activity")
    plt.xlabel("Hour of day")
    plt.tight_layout()
    plt.savefig(out_dir / "activity_hour_heatmap.png", dpi=150)
    plt.close()

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--in", dest="path_in", required=True, help="Path to one_day JSON file")
    p.add_argument("--out-dir", dest="out_dir", default="viz_one_day", help="Output directory for plots")
    args = p.parse_args()

    path_in = Path(args.path_in)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = load_one_day(path_in)
    if df.empty:
        print("No samples found in file:", path_in)
        return

    print(f"Samples: {len(df)}, Activities: {df['activity'].value_counts().to_dict()}")
    print(f"HR mean {df['heart_rate'].mean():.1f}, median {df['heart_rate'].median():.1f}, min {df['heart_rate'].min():.1f}, max {df['heart_rate'].max():.1f}")

    plot_hr_time(df, out_dir)
    plot_hr_by_activity(df, out_dir)
    plot_hr_vs_movement(df, out_dir)
    plot_activity_hour_heatmap(df, out_dir)

    print("Plots written to", out_dir)

if __name__ == "__main__":
    main()