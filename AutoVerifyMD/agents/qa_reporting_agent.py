import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os
from pathlib import Path

# Connect to the DB
def get_connection():
    script_dir = Path(__file__).parent.parent / "data"
    db_path = script_dir / "providers.db"
    return sqlite3.connect(str(db_path))

# Fetch all validated records
def fetch_validated_data():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM providers WHERE status!='Pending'", conn)
    conn.close()
    return df

# Compute summary metrics
def compute_quality_metrics(df):
    total = len(df)
    auto_validated = len(df[df['status'] == 'Auto-Validated'])
    review = len(df[df['status'] == 'Review'])

    avg_conf = round(df['confidence_score'].mean(), 3)
    addr_verified = round(df['address_verified'].mean() * 100, 2)
    phone_verified = round(df['phone_verified'].mean() * 100, 2)

    metrics = {
        "Total Records Validated": total,
        "Auto-Validated": auto_validated,
        "Under Review": review,
        "Average Confidence Score": avg_conf,
        "Address Verification %": addr_verified,
        "Phone Verification %": phone_verified
    }
    return metrics

# Save metrics to file
def save_metrics_report(metrics):
    reports_dir = Path(__file__).parent.parent / "reports"
    reports_dir.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = reports_dir / f"quality_report_{timestamp}.txt"

    with open(str(filepath), "w") as f:
        f.write("=== PROVIDER VALIDATION QUALITY REPORT ===\n\n")
        for k, v in metrics.items():
            f.write(f"{k}: {v}\n")

    print(f"[REPORT] Report saved to: {filepath}")

# Visualization
def plot_quality_charts(df):
    reports_dir = Path(__file__).parent.parent / "reports"
    reports_dir.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    plt.figure(figsize=(8,5))
    sns.histplot(df['confidence_score'], bins=10, kde=True)
    plt.title("Confidence Score Distribution")
    plt.xlabel("Confidence Score")
    plt.ylabel("Frequency")
    plt.savefig(str(reports_dir / f"confidence_distribution_{timestamp}.png"))
    plt.close()

    plt.figure(figsize=(6,4))
    sns.countplot(x='status', data=df)
    plt.title("Validation Status Breakdown")
    plt.savefig(str(reports_dir / f"status_breakdown_{timestamp}.png"))
    plt.close()

    print("[CHARTS] Charts saved in reports/ folder")

# Main function
def run_quality_audit():
    df = fetch_validated_data()
    if df.empty:
        print("[WARNING] No validated records found.")
        return

    metrics = compute_quality_metrics(df)
    print("\n=== QUALITY METRICS ===")
    for k, v in metrics.items():
        print(f"{k}: {v}")

    save_metrics_report(metrics)
    plot_quality_charts(df)

if __name__ == "__main__":
    run_quality_audit()
