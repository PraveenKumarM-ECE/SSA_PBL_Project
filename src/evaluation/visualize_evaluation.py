
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = PROJECT_ROOT / "data" / "evaluation" / "multi_sample_results.csv"
OUTPUT_DIR = PROJECT_ROOT / "data" / "evaluation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load evaluation results
if not DATA_FILE.exists():
    raise FileNotFoundError(f"Evaluation file not found: {DATA_FILE}")

df = pd.read_csv(DATA_FILE)

# Calculate average performance for each algorithm
summary = df.groupby("Algorithm").mean(numeric_only=True)

print("\nAVERAGE SCHEDULER PERFORMANCE")
print("=" * 45)
print(summary.round(3))


def create_bar_chart(column, title, ylabel, filename):
    plt.figure(figsize=(8, 5))

    plt.bar(summary.index, summary[column])

    plt.title(title)
    plt.xlabel("Scheduling Algorithm")
    plt.ylabel(ylabel)
    plt.xticks(rotation=10)
    plt.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / filename, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"Saved: {filename}")


# 1. Mission priority comparison
create_bar_chart(
    "Mission_Priority",
    "Average Mission Priority Comparison",
    "Average Mission Priority",
    "mission_priority_comparison.png"
)

# 2. Bandwidth utilization comparison
create_bar_chart(
    "Bandwidth_Utilization",
    "Average Bandwidth Utilization Comparison",
    "Bandwidth Utilization (%)",
    "bandwidth_utilization_comparison.png"
)

# 3. Images selected comparison
create_bar_chart(
    "Images_Selected",
    "Average Number of Images Selected",
    "Average Images Selected",
    "images_selected_comparison.png"
)

print("\nAll evaluation graphs generated successfully.")
