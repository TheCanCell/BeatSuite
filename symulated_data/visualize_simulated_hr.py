import json
import argparse
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

def load_sim_json(path: Path) -> pd.DataFrame:
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    rows = []
    for day in data:
        mrn = day.get("mrn")
        date = day.get("date")
        interval = day.get("interval_seconds", 1)
        for s in day.get("samples", []):
            rows.append({
                "mrn": mrn,
                "date": date,
                "sec_of_day": int(s.get("sec_of_day", 0)),
                "hhmmss": s.get("hhmmss"),
                "heart_rate": float(s.get("heart_rate", np.nan)),
                "hrv_rmssd": float(s.get("hrv_rmssd", np.nan)),
                "movement_index": float(s.get("movement_index", np.nan)),
                "activity": s.get("activity"),
                "activity_level": float(s.get("activity_level", np.nan)) if s.get("activity_level") is not None else np.nan,
            })
    df = pd.DataFrame(rows)
    # derived columns
    df["hour"] = (df["sec_of_day"] // 3600).astype(int)
    df["time_fraction"] = df["sec_of_day"] / 86400.0
    df["time_str"] = pd.to_timedelta(df["sec_of_day"], unit="s")
    return df

def plot_hr_by_activity(df: pd.DataFrame, out_dir: Path):
    plt.figure(figsize=(10,6))
    order = df.groupby("activity")["heart_rate"].median().sort_values().index
    sns.boxplot(x="activity", y="heart_rate", data=df, order=order)
    sns.stripplot(x="activity", y="heart_rate", data=df.sample(min(len(df), 2000)), color=".3", size=2, jitter=True, order=order)
    plt.title("Heart rate distribution by activity")
    plt.ylabel("Heart rate (bpm)")
    plt.xlabel("Activity")
    plt.tight_layout()
    plt.savefig(out_dir/"hr_by_activity.png", dpi=150)
    plt.close()

def plot_mean_hr_over_day(df: pd.DataFrame, out_dir: Path, top_n=5):
    # take top N activities by count
    top_acts = df["activity"].value_counts().nlargest(top_n).index.tolist()
    df_top = df[df["activity"].isin(top_acts)].copy()
    # hourly mean
    mean_hr = df_top.groupby(["hour","activity"])["heart_rate"].mean().reset_index()
    plt.figure(figsize=(12,6))
    sns.lineplot(data=mean_hr, x="hour", y="heart_rate", hue="activity", marker="o")
    plt.xticks(range(0,25))
    plt.title("Mean heart rate by hour (top activities)")
    plt.ylabel("Mean HR (bpm)")
    plt.xlabel("Hour of day")
    plt.tight_layout()
    plt.savefig(out_dir/"mean_hr_by_time_activity.png", dpi=150)
    plt.close()

def plot_hr_vs_movement(df: pd.DataFrame, out_dir: Path):
    plt.figure(figsize=(8,6))
    sample = df.sample(min(len(df), 5000))
    sns.scatterplot(x="movement_index", y="heart_rate", hue="activity", data=sample, alpha=0.7, s=20, palette="tab10")
    plt.title("Heart rate vs movement index (sample)")
    plt.xlabel("Movement index")
    plt.ylabel("Heart rate (bpm)")
    plt.legend(bbox_to_anchor=(1.05,1), loc="upper left", borderaxespad=0)
    plt.tight_layout()
    plt.savefig(out_dir/"hr_vs_movement.png", dpi=150)
    plt.close()

def plot_activity_hour_heatmap(df: pd.DataFrame, out_dir: Path):
    pivot = df.pivot_table(index="activity", columns="hour", values="heart_rate", aggfunc="mean")
    # sort activities by median HR for nicer ordering
    order = pivot.median(axis=1).sort_values().index
    pivot = pivot.reindex(order)
    plt.figure(figsize=(12,6))
    sns.heatmap(pivot, cmap="rocket_r", center=None, annot=False, fmt=".0f")
    plt.title("Mean heart rate heatmap (activity × hour)")
    plt.ylabel("Activity")
    plt.xlabel("Hour of day")
    plt.tight_layout()
    plt.savefig(out_dir/"activity_hour_heatmap.png", dpi=150)
    plt.close()

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--in", dest="path_in", required=True, help="Path to simulated JSON file (array of day objects)")
    p.add_argument("--out-dir", dest="out_dir", default="viz_out", help="Output directory for plots")
    args = p.parse_args()

    path_in = Path(args.path_in)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = load_sim_json(path_in)
    if df.empty:
        print("No samples found in file.")
        return

    # quick stats print
    print("Samples:", len(df))
    print("Activities:", df["activity"].value_counts().to_dict())
    print("Heart rate: mean %.1f, median %.1f, min %.1f, max %.1f" % (
        df["heart_rate"].mean(), df["heart_rate"].median(), df["heart_rate"].min(), df["heart_rate"].max()
    ))

    plot_hr_by_activity(df, out_dir)
    plot_mean_hr_over_day(df, out_dir)
    plot_hr_vs_movement(df, out_dir)
    plot_activity_hour_heatmap(df, out_dir)

    print("Plots written to", out_dir)

if __name__ == "__main__":
    main()