"""
scraper.py — Google Play Store Review Scraper

Scrapes user reviews for three Ethiopian bank mobile apps from the Google Play Store
using the google-play-scraper library.

Target Banks:
    - Commercial Bank of Ethiopia (CBE)
    - Bank of Abyssinia (BOA)
    - Dashen Bank

Output: Raw CSV files saved to data/raw/
"""

import os
import sys
import csv
import time
from datetime import datetime

from google_play_scraper import Sort, reviews
from tqdm import tqdm

# ============================================================================
# Configuration: App IDs for the three Ethiopian banks
# ============================================================================
BANK_APPS = {
    "Commercial Bank of Ethiopia": {
        "app_id": "com.combanketh.mobilebanking",
        "short_name": "CBE"
    },
    "Bank of Abyssinia": {
        "app_id": "com.boa.boaMobileBanking",
        "short_name": "BOA"
    },
    "Dashen Bank": {
        "app_id": "com.dashenbank.mobilebanking",
        "short_name": "Dashen"
    }
}

# Minimum reviews to collect per bank
MIN_REVIEWS_PER_BANK = 400

# Output directory
RAW_DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "raw")


def scrape_reviews_for_app(app_id: str, bank_name: str, count: int = 500) -> list:
    """
    Scrape reviews for a single app from the Google Play Store.

    Args:
        app_id: The Google Play Store package name (e.g., 'com.combanketh.mobilebanking')
        bank_name: Human-readable name of the bank
        count: Number of reviews to attempt to collect

    Returns:
        List of dictionaries containing review data
    """
    print(f"\n{'='*60}")
    print(f"  Scraping reviews for: {bank_name}")
    print(f"  App ID: {app_id}")
    print(f"  Target count: {count}")
    print(f"{'='*60}")

    all_reviews = []
    continuation_token = None
    batch_size = 200  # Max per request

    try:
        while len(all_reviews) < count:
            # Calculate how many more reviews we need
            remaining = count - len(all_reviews)
            current_batch = min(batch_size, remaining)

            # Fetch a batch of reviews
            result, continuation_token = reviews(
                app_id,
                lang="en",
                country="et",       # Ethiopia
                sort=Sort.NEWEST,
                count=current_batch,
                continuation_token=continuation_token
            )

            if not result:
                print(f"  ⚠ No more reviews available. Collected: {len(all_reviews)}")
                break

            all_reviews.extend(result)
            print(f"  ✓ Fetched batch: {len(result)} reviews (Total: {len(all_reviews)})")

            # Respect rate limits
            time.sleep(1)

            # If no continuation token, we've exhausted available reviews
            if continuation_token is None:
                print(f"  ⚠ No more pages available. Collected: {len(all_reviews)}")
                break

    except Exception as e:
        print(f"  ✗ Error scraping {bank_name}: {str(e)}")
        print(f"  Collected {len(all_reviews)} reviews before error")

    return all_reviews


def format_review(review: dict, bank_name: str) -> dict:
    """
    Format a raw review into a standardized dictionary.

    Args:
        review: Raw review dictionary from google-play-scraper
        bank_name: Name of the bank

    Returns:
        Formatted review dictionary with standardized fields
    """
    # Extract and normalize the date
    review_date = review.get("at", None)
    if isinstance(review_date, datetime):
        date_str = review_date.strftime("%Y-%m-%d")
    elif review_date:
        date_str = str(review_date)[:10]
    else:
        date_str = None

    return {
        "review_id": review.get("reviewId", ""),
        "review": review.get("content", ""),
        "rating": review.get("score", None),
        "date": date_str,
        "bank": bank_name,
        "source": "Google Play",
        "thumbs_up": review.get("thumbsUpCount", 0),
        "app_version": review.get("reviewCreatedVersion", ""),
    }


def save_raw_reviews(reviews_list: list, bank_short_name: str) -> str:
    """
    Save raw scraped reviews to a CSV file.

    Args:
        reviews_list: List of formatted review dictionaries
        bank_short_name: Short name for the bank (used in filename)

    Returns:
        Path to the saved CSV file
    """
    os.makedirs(RAW_DATA_DIR, exist_ok=True)
    filepath = os.path.join(RAW_DATA_DIR, f"{bank_short_name.lower()}_reviews_raw.csv")

    if not reviews_list:
        print(f"  ⚠ No reviews to save for {bank_short_name}")
        return filepath

    fieldnames = reviews_list[0].keys()
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(reviews_list)

    print(f"  ✓ Saved {len(reviews_list)} reviews to: {filepath}")
    return filepath


def main():
    """
    Main scraping pipeline:
    1. Iterate over each bank app
    2. Scrape reviews from Google Play Store
    3. Format and save raw reviews as CSV
    """
    print("\n" + "=" * 60)
    print("  FINTECH REVIEW SCRAPER")
    print("  Customer Experience Analytics Pipeline")
    print("=" * 60)

    total_reviews = 0
    summary = []

    for bank_name, config in BANK_APPS.items():
        app_id = config["app_id"]
        short_name = config["short_name"]

        # Scrape reviews
        raw_reviews = scrape_reviews_for_app(
            app_id=app_id,
            bank_name=bank_name,
            count=MIN_REVIEWS_PER_BANK + 100  # Buffer for duplicates
        )

        # Format reviews
        formatted = [format_review(r, bank_name) for r in raw_reviews]

        # Save raw data
        save_raw_reviews(formatted, short_name)

        total_reviews += len(formatted)
        summary.append({
            "bank": bank_name,
            "count": len(formatted),
            "short_name": short_name
        })

    # Print summary
    print("\n" + "=" * 60)
    print("  SCRAPING SUMMARY")
    print("=" * 60)
    for s in summary:
        status = "✓" if s["count"] >= MIN_REVIEWS_PER_BANK else "⚠"
        print(f"  {status} {s['bank']}: {s['count']} reviews")
    print(f"\n  Total reviews collected: {total_reviews}")
    print(f"  Target: {MIN_REVIEWS_PER_BANK * 3} (minimum)")

    if total_reviews < MIN_REVIEWS_PER_BANK * 3:
        print("\n  ⚠ WARNING: Below target. Consider expanding date range.")

    print("=" * 60)


if __name__ == "__main__":
    main()
