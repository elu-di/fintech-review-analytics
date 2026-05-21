#!/usr/bin/env python3
"""
Insights and Visualization Suite for Fintech Review Analytics.
Queries the local SQLite database to plot sentiment breakdowns 
and core thematic customer pain points.
"""

import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def main():
    print("=== Starting Task 4: Visualizations & Analytics Suite ===")
    
    db_path = os.path.join("database", "bank_reviews.db")
    output_dir = "static"
    os.makedirs(output_dir, exist_ok=True)
    
    if not os.path.exists(db_path):
        print(f"[-] Error: Database file not found at {db_path}. Run Task 3 first.")
        return

    # 1. Read data directly from SQL tables
    conn = sqlite3.connect(db_path)
    query = """
        SELECT r.review_id, b.bank_name, r.rating, r.sentiment_label, r.identified_theme 
        FROM reviews r
        JOIN banks b ON r.bank_id = b.bank_id;
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    if df.empty:
        print("[-] Error: Query returned 0 rows from database tables.")
        return

    print(f"[+] Loaded {len(df)} records from SQL for chart visualization.")
    
    # Set standard seaborn design theme layout
    sns.set_theme(style="whitegrid")
    
    # --- CHART 1: Sentiment Distribution Breakdown ---
    plt.figure(figsize=(10, 6))
    sentiment_plot = sns.countplot(
        data=df, 
        x="bank_name", 
        hue="sentiment_label", 
        palette={"POSITIVE": "#2ecc71", "NEGATIVE": "#e74c3c", "NEUTRAL": "#95a5a6"}
    )
    plt.title("Customer Sentiment Distribution Across Ethiopian Fintech Apps", fontsize=14, fontweight='bold', pad=15)
    plt.xlabel("Banking Platform App", fontsize=12)
    plt.ylabel("Number of App Reviews", fontsize=12)
    plt.xticks(rotation=10)
    plt.legend(title="Sentiment Classification")
    plt.tight_layout()
    
    chart1_path = os.path.join(output_dir, "sentiment_distribution.png")
    plt.savefig(chart1_path, dpi=300)
    plt.close()
    print(f"[+] Chart 1 exported successfully: {chart1_path}")

    # --- CHART 2: Thematic Pain Points Discovery ---
    plt.figure(figsize=(12, 6))
    # Focus heavily on isolating thematic structural feedback
    theme_plot = sns.countplot(
        data=df,
        y="identified_theme",
        hue="bank_name",
        palette="viridis",
        order=df["identified_theme"].value_counts().index
    )
    plt.title("Core Operational & Usability Themes Identified in Reviews", fontsize=14, fontweight='bold', pad=15)
    plt.xlabel("Review Counts", fontsize=12)
    plt.ylabel("Discovered System Themes", fontsize=12)
    plt.legend(title="Bank", loc="lower right")
    plt.tight_layout()
    
    chart2_path = os.path.join(output_dir, "thematic_pain_points.png")
    plt.savefig(chart2_path, dpi=300)
    plt.close()
    print(f"[+] Chart 2 exported successfully: {chart2_path}")
    
    print("\n=== Task 4 Insight Synthesis Ready ===")
    print(f"[#] Visual artifacts saved successfully in standard repository directories.")

if __name__ == "__main__":
    main()