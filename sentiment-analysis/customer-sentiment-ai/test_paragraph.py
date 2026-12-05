import numpy as np
import pickle
import re
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences
from negation_preprocess import tag_negation

MAX_LEN = 50
labels = ["Negative", "Neutral", "Positive"]

with open("tokenizer.pickle", "rb") as f:
    tokenizer = pickle.load(f)

model = load_model("sentiment_lstm.keras")

def split_sentences(text):
    parts = re.split(r'(?<=[.!?])\s+', text.strip())
    return [p for p in parts if p]

print("Paste a paragraph and press Enter. Type 'quit' to stop.\n")
while True:
    paragraph = input("Paragraph: ")
    if paragraph.strip().lower() == "quit":
        break
    if not paragraph.strip():
        continue

    sentences = split_sentences(paragraph)
    counts = {"Negative": 0, "Neutral": 0, "Positive": 0}
    for s in sentences:
        seq = pad_sequences(tokenizer.texts_to_sequences([tag_negation(s)]), maxlen=MAX_LEN)
        probs = model.predict(seq, verbose=0)[0]
        label = labels[np.argmax(probs)]
        counts[label] += 1
        print(f"  [{label}] {s}")

    overall = max(counts, key=counts.get)
    print(f"\nCounts: {counts}")
    print(f"Overall: {overall}\n")