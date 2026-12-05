import pickle
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences
from negation_preprocess import tag_negation

MAX_LEN = 50
labels = ["Negative", "Neutral", "Positive"]

with open("tokenizer.pickle", "rb") as f:
    tokenizer = pickle.load(f)
model = load_model("sentiment_lstm.keras")

# Reads a CSV that has a column named "review"
path = sys.argv[1] if len(sys.argv) > 1 else "my_reviews.csv"
reviews = pd.read_csv(path)["review"].dropna().astype(str).tolist()

tagged = [tag_negation(r) for r in reviews]
seqs = pad_sequences(tokenizer.texts_to_sequences(tagged), maxlen=MAX_LEN)
preds = np.argmax(model.predict(seqs, verbose=0), axis=1)

counts = pd.Series([labels[p] for p in preds]).value_counts().reindex(labels, fill_value=0)
percent = counts / counts.sum() * 100

print(f"Reviews analyzed: {len(reviews)}")
for label in labels:
    print(f"{label}: {counts[label]} ({percent[label]:.1f}%)")

colors = ["#d9534f", "#f0ad4e", "#5cb85c"]
plt.figure(figsize=(7, 4.5))
bars = plt.bar(labels, percent.values, color=colors)
for bar, p in zip(bars, percent.values):
    plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
             f"{p:.1f}%", ha="center")
plt.ylabel("Percent of reviews")
plt.title(f"Sentiment breakdown ({len(reviews)} reviews)")
plt.ylim(0, max(percent.values) + 10)
plt.tight_layout()
plt.savefig("sentiment_chart.png", dpi=150)
plt.show()