#!/usr/bin/env python3
"""
Text Analysis Pipeline for Fintech Review Analytics.
Processes existing raw bank CSVs to compute sentiment polarities 
and map app-specific thematic categories using DistilBERT and spaCy.
"""

import os
import sys
import glob
import pandas as pd
import torch
import spacy
from transformers import pipeline

def load_and_merge_raw_data():
    """
    Scans data/raw/ for any raw CSV files (like cbe_reviews_raw.csv, boa_reviews_raw.csv)
    and merges them into a standardized DataFrame.
    """
    raw_dir = os.path.join("data", "raw")
    # Find all CSV files in the data/raw folder
    csv_files = glob.glob(os.path.join(raw_dir, "*.csv"))
    
    if not csv_files:
        print(f"[-] Error: No CSV files found in {raw_dir}.")
        print("[*] Please ensure 'boa_reviews_raw.csv' and 'cbe_reviews_raw.csv' are in data/raw/")
        sys.exit(1)
        
    print(f"[+] Found {len(csv_files)} raw data files to process: {csv_files}")
    
    combined_dfs = []
    for file_path in csv_files:
        file_name = os.path.basename(file_path).lower()
        df_temp = pd.read_csv(file_path)
        
        # Determine the bank name based on the filename if not explicitly present
        if 'cbe' in file_name:
            df_temp['bank'] = "Commercial Bank of Ethiopia Mobile"
        elif 'boa' in file_name or 'abyssinia' in file_name:
            df_temp['bank'] = "Bank of Abyssinia Mobile"
        elif 'dashen' in file_name:
            df_temp['bank'] = "Dashen Bank Mobile"
        else:
            if 'bank' not in df_temp.columns:
                df_temp['bank'] = "Unknown Bank"
                
        combined_dfs.append(df_temp)
        
    df_all = pd.concat(combined_dfs, ignore_index=True)
    
    # Standardize column mappings dynamically to handle varied raw formats
    rename_dict = {}
    for col in df_all.columns:
        if col.lower() in ['content', 'review', 'text', 'review_text']:
            rename_dict[col] = 'review_text'
        elif col.lower() in ['score', 'rating']:
            rename_dict[col] = 'rating'
        elif col.lower() in ['at', 'date', 'review_date']:
            rename_dict[col] = 'date'
        elif col.lower() in ['reviewid', 'id', 'review_id']:
            rename_dict[col] = 'review_id'
            
    df_all = df_all.rename(columns=rename_dict)
    
    # Ensure fallback unique IDs exist if missing
    if 'review_id' not in df_all.columns:
        df_all['review_id'] = [f"rev_{i}" for i in range(len(df_all))]
        
    if 'source' not in df_all.columns:
        df_all['source'] = "Google Play"
        
    # Drop rows missing text or rating as required by preprocessing guidelines
    df_all = df_all.dropna(subset=['review_text', 'rating'])
    
    return df_all

def clean_and_tokenize(text, nlp):
    """Applies lowercasing, stop-word removal, and lemmatization."""
    if not isinstance(text, str) or text.strip() == "":
        return ""
    doc = nlp(text.lower())
    clean_tokens = [token.lemma_ for token in doc if not token.is_stop and not token.is_punct and not token.is_space]
    return " ".join(clean_tokens)

def rule_based_thematic_mapper(tokenized_text):
    """Maps tokenized lemmas to business-relevant financial themes."""
    if not tokenized_text:
        return "General Feedback"
        
    account_access = ["login", "password", "otp", "code", "sign", "register", "account", "lock", "activation"]
    transactions = ["transfer", "money", "send", "receive", "birr", "cbebirr", "amole", "payment", "fail", "deduct", "slow", "pending"]
    ui_design = ["ui", "interface", "app", "update", "slow", "crash", "freeze", "screen", "beautiful", "smooth", "look"]
    support = ["support", "call", "help", "customer", "agent", "bank", "branch", "service", "complain", "respond"]

    if any(word in tokenized_text for word in account_access):
        return "Account Access Issues"
    elif any(word in tokenized_text for word in transactions):
        return "Transaction Performance"
    elif any(word in tokenized_text for word in ui_design):
        return "UI & Design"
    elif any(word in tokenized_text for word in support):
        return "Customer Support"
    else:
        return "General Feedback"

def main():
    print("=== Starting Task 2: Sentiment & Thematic Analysis Pipeline ===")
    
    # Load and clean the existing local data files automatically
    df = load_and_merge_raw_data()
    print(f"[+] Merged and prepared {len(df)} records for NLP processing.")

    # Load spaCy
    print("[*] Loading spaCy 'en_core_web_sm' model...")
    nlp = spacy.load("en_core_web_sm")

    # Load Hugging Face Pipeline (DistilBERT)
    print("[*] Deploying Transformer model 'distilbert-base-uncased-finetuned-sst-2-english'...")
    device = 0 if torch.cuda.is_available() else -1
    classifier = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english", device=device)

    sentiment_labels = []
    sentiment_scores = []
    themes = []

    print("[*] Processing analytics layers (this may take a moment)...")
    for idx, row in df.iterrows():
        review_text = str(row['review_text'])
        
        # 1. Preprocessing & Tokenization
        processed_tokens = clean_and_tokenize(review_text, nlp)
        
        # 2. Thematic Analysis mapping
        assigned_theme = rule_based_thematic_mapper(processed_tokens)
        themes.append(assigned_theme)
        
        # 3. Sentiment scoring
        truncated_text = review_text[:512]
        try:
            res = classifier(truncated_text)[0]
            sentiment_labels.append(res['label'])
            sentiment_scores.append(res['score'])
        except Exception:
            sentiment_labels.append("NEUTRAL")
            sentiment_scores.append(0.5)

    # Assign columns back to the DataFrame
    df['sentiment_label'] = sentiment_labels
    df['sentiment_score'] = sentiment_scores
    df['identified_theme'] = themes
    
    # Format dates to YYYY-MM-DD safely
    try:
        df['date'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d')
    except Exception:
        pass

    # Filter into final schema requested by Task 2
    final_cols = ['review_id', 'review_text', 'sentiment_label', 'sentiment_score', 'identified_theme']
    output_df = df[final_cols]
    
    # Save output to data/processed
    os.makedirs(os.path.join("data", "processed"), exist_ok=True)
    processed_csv_path = os.path.join("data", "processed", "analyzed_reviews.csv")
    output_df.to_csv(processed_csv_path, index=False)
    
    print("\n=== Task 2 Pipeline Execution Complete ===")
    print(f"[#] Analyzed records saved successfully to: {processed_csv_path}")
    print("\nSentiment Distribution Summary:")
    print(df['sentiment_label'].value_counts())
    print("\nTheme Discovery Summary:")
    print(df['identified_theme'].value_counts())

if __name__ == "__main__":
    main()