import numpy as np
import pickle
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences
from negation_preprocess import tag_negation

MAX_LEN = 50
labels = ["Negative", "Neutral", "Positive"]

# Load the same tokenizer that training saved
with open("tokenizer.pickle", "rb") as f:
    tokenizer = pickle.load(f)

model = load_model("sentiment_lstm.keras")

print("Paste a review and press Enter. Type 'quit' to stop.\n")
while True:
    raw = input("Review: ")
    if raw.strip().lower() == "quit":
        break
    if not raw.strip():
        continue
    review = tag_negation(raw)
    seq = pad_sequences(tokenizer.texts_to_sequences([review]), maxlen=MAX_LEN)
    probs = model.predict(seq, verbose=0)[0]
    print(f"Sentiment: {labels[np.argmax(probs)]}\n")