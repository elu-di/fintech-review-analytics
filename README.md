# Fintech Review Analytics

**Customer Experience Analytics for Ethiopian Fintech Apps**

A data engineering pipeline that scrapes, analyzes, and visualizes Google Play Store reviews for three Ethiopian banks: **Commercial Bank of Ethiopia (CBE)**, **Bank of Abyssinia (BOA)**, and **Dashen Bank**.

> 10 Academy: Artificial Intelligence Mastery — Week 2 Challenge

---

## 📋 Project Overview

This project builds an end-to-end analytics pipeline that transforms raw Play Store reviews into actionable insights for bank product teams. The pipeline covers:

1. **Data Collection & Preprocessing** — Scraping 1,200+ reviews and cleaning them into a structured dataset
2. **Sentiment & Thematic Analysis** — Classifying sentiment using VADER/TextBlob and extracting recurring themes via TF-IDF
3. **Database Engineering** — Storing processed data in a PostgreSQL relational database
4. **Insights & Recommendations** — Generating visualizations and bank-specific product recommendations

## 🏗️ Project Structure

```
fintech-review-analytics/
├── .vscode/settings.json
├── .github/workflows/unittests.yml
├── .gitignore
├── requirements.txt
├── README.md
├── data/
│   └── raw/                    # Raw scraped CSVs (gitignored)
├── notebooks/
│   └── README.md
├── src/
│   ├── __init__.py
│   ├── sentiment_analysis.py   # VADER + TextBlob sentiment scoring
│   ├── thematic_analysis.py    # TF-IDF keyword extraction + theme mapping
│   └── visualizations.py       # Matplotlib/Seaborn plots
├── scripts/
│   ├── __init__.py
│   ├── scraper.py              # Google Play Store scraper
│   ├── preprocess.py           # Data cleaning pipeline
│   ├── schema.sql              # PostgreSQL schema
│   └── db_insert.py            # Database insertion script
├── tests/
│   ├── __init__.py
│   └── test_pipeline.py        # Unit tests
└── plots/                      # Generated visualizations
```

## 🚀 Setup & Installation

### Prerequisites
- Python 3.9+
- PostgreSQL 14+ (for Task 3)
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/fintech-review-analytics.git
cd fintech-review-analytics

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Download spaCy model (optional, falls back to NLTK)
python -m spacy download en_core_web_sm
```

## 📊 Usage — Running the Pipeline

### Task 1: Data Collection & Preprocessing

```bash
# Step 1: Scrape reviews from Google Play Store
python scripts/scraper.py

# Step 2: Clean and preprocess the data
python scripts/preprocess.py
```

**Output:** `data/reviews_cleaned.csv` with columns: `review`, `rating`, `date`, `bank`, `source`

### Task 2: Sentiment & Thematic Analysis

```bash
# Step 3: Run sentiment analysis (VADER + TextBlob)
python -m src.sentiment_analysis

# Step 4: Run thematic analysis (TF-IDF + keyword themes)
python -m src.thematic_analysis
```

**Output:** `data/reviews_with_themes.csv` with sentiment labels, scores, and identified themes

### Task 3: Database Storage

```bash
# Step 5: Create PostgreSQL database and insert data
# First, create the database manually:
#   CREATE DATABASE bank_reviews;
# Then update DB_CONFIG in scripts/db_insert.py with your credentials

python scripts/db_insert.py
```

### Task 4: Visualizations & Insights

```bash
# Step 6: Generate all plots
python -m src.visualizations
```

**Output:** 5 plots saved to `plots/` directory

### Running Tests

```bash
pytest tests/ -v
```

## 🔍 Scraping Methodology

- **Library:** `google-play-scraper` v1.2.7
- **Target Apps:**
  - CBE: `com.combanketh.mobilebanking`
  - BOA: `com.boa.boaMobileBanking`
  - Dashen: `com.dashenbank.mobilebanking`
- **Reviews per bank:** 400+ (target: 500 with buffer for duplicates)
- **Language:** English
- **Region:** Ethiopia (`et`)
- **Sort:** Newest first
- **Rate limiting:** 1-second delay between batches

### Limitations
- Review availability depends on Google Play Store API limits
- Non-English reviews are included but sentiment analysis is English-optimized
- Historical reviews may be limited by the Play Store's retention policy

## 🧠 Sentiment Analysis Approach

**Primary Tool: VADER** (Valence Aware Dictionary and Sentiment Reasoner)
- Designed for social media and user-generated text
- Handles informal language, emojis, and abbreviations
- Compound score thresholds: ≥0.05 = positive, ≤-0.05 = negative

**Secondary Tool: TextBlob**
- Provides polarity comparison for validation
- Agreement rate between tools is documented in output

## 🏷️ Thematic Categories

| Theme | Example Keywords |
|-------|-----------------|
| Account Access Issues | login, OTP, password, fingerprint, biometric |
| Transaction Performance | transfer, slow, loading, payment, timeout |
| UI & Design | interface, design, easy to use, navigation |
| App Stability | crash, bug, freeze, not working, update |
| Customer Support | support, help, complaint, response |
| Feature Requests | feature, add, need, suggestion, improve |

## 📈 Database Schema

**Banks Table:** `bank_id` (PK), `bank_name`, `app_name`

**Reviews Table:** `review_id` (PK), `bank_id` (FK), `review_text`, `rating`, `review_date`, `sentiment_label`, `sentiment_score`, `identified_theme`, `source`

## 👤 Author

10 Academy — Week 2 Challenge

## 📄 License

This project is for educational purposes as part of the 10 Academy AI Mastery program.
