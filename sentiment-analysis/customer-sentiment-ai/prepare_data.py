import pandas as pd
from datasets import load_dataset

label_names = {0: "negative", 1: "neutral", 2: "positive"}

# 1. Load the original CRSD dataset
crsd = load_dataset("InfinitodeLTD/CRSD", split="train").to_pandas()
crsd = crsd.dropna(subset=["sentiment"])
crsd = crsd[["review", "sentiment"]]

# 2. Load the Saeed Khalid dataset and convert its labels to words
saeed = load_dataset("syedkhalid076/Sentiment-Analysis", split="train").to_pandas()
saeed = saeed.rename(columns={"text": "review", "label": "sentiment"})
saeed["sentiment"] = saeed["sentiment"].map(label_names)
saeed = saeed[["review", "sentiment"]].dropna()

# 3. Combine both datasets
df = pd.concat([crsd, saeed], ignore_index=True)
df = df.dropna(subset=["review", "sentiment"])
df = df[df["review"].astype(str).str.strip() != ""]
print("Combined rows before balancing:")
print(df["sentiment"].value_counts())

# 4. Balance so every class has the same number of rows
min_size = df["sentiment"].value_counts().min()
df_balanced = df.groupby("sentiment").sample(n=min_size, random_state=42)
df_balanced = df_balanced.sample(frac=1, random_state=42).reset_index(drop=True)

print(f"\nBalanced to {min_size} per class, total {len(df_balanced)} rows")

# 5. Save
df_balanced.to_csv("combined_reviews.csv", index=False)
print("Saved to combined_reviews.csv")