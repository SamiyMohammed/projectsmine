import pickle
import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences
from negation_preprocess import tag_negation

MAX_LEN = 50
labels = ["Negative", "Neutral", "Positive"]
colors = ["#d9534f", "#f0ad4e", "#5cb85c"]

@st.cache_resource
def load_assets():
    with open("tokenizer.pickle", "rb") as f:
        tokenizer = pickle.load(f)
    model = load_model("sentiment_lstm.keras")
    return tokenizer, model

tokenizer, model = load_assets()

def predict(texts):
    if not texts:
        return np.zeros((0, 3))
    tagged = [tag_negation(t) for t in texts]
    seqs = pad_sequences(tokenizer.texts_to_sequences(tagged), maxlen=MAX_LEN)
    return model.predict(seqs, verbose=0)

def split_sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p for p in parts if p]

def overall_rating(probs):
    # Each item scores +1 (fully positive) to -1 (fully negative), weighted by probability
    scores = probs[:, 2] - probs[:, 0]
    avg = float(np.mean(scores))
    if avg > 0.2:
        label = "Positive"
    elif avg < -0.2:
        label = "Negative"
    else:
        label = "Neutral"
    return avg, label

def show_results(texts, probs, item_name):
    if len(texts) == 0:
        st.warning("Nothing to analyze.")
        return

    preds = np.argmax(probs, axis=1)

    # 1. Label for each item
    table = pd.DataFrame({
        item_name: texts,
        "Sentiment": [labels[p] for p in preds],
    })
    st.dataframe(table)

    # 2. Percentage of each sentiment
    counts = pd.Series([labels[p] for p in preds]).value_counts().reindex(labels, fill_value=0)
    percent = counts / counts.sum() * 100
    st.write(f"Percentage of {item_name.lower()}s per sentiment ({len(texts)} total):")
    fig, ax = plt.subplots()
    ax.bar(labels, percent.values, color=colors)
    ax.set_ylabel(f"Percent of {item_name.lower()}s")
    ax.set_ylim(0, max(percent.values) + 10)
    for i, p in enumerate(percent.values):
        ax.text(i, p + 1, f"{p:.1f}%", ha="center")
    st.pyplot(fig)

    # 3. Overall rating
    avg, overall = overall_rating(probs)
    st.write(f"**Overall score:** {avg:+.2f} (range -1 to +1)")
    st.write(f"**Overall sentiment:** {overall}")

st.title("Customer Review Sentiment Analysis")

tab_paragraph, tab_csv, tab_eval = st.tabs(["Paragraph", "CSV file", "Confusion matrix"])

# Tab 1: paragraph, scored sentence by sentence
with tab_paragraph:
    paragraph = st.text_area("Paste a review or paragraph", height=200)
    if st.button("Analyze paragraph") and paragraph.strip():
        sentences = split_sentences(paragraph)
        show_results(sentences, predict(sentences), "Sentence")

# Tab 2: CSV, scored review by review
with tab_csv:
    st.write("Upload a CSV with a column named 'review'. Each row is scored as one review.")
    uploaded = st.file_uploader("Upload CSV", type="csv")
    if uploaded is not None:
        df = pd.read_csv(uploaded)
        if "review" not in df.columns:
            st.error("The CSV needs a column named 'review'.")
        else:
            reviews = df["review"].dropna().astype(str).tolist()
            show_results(reviews, predict(reviews), "Review")

# Tab 3: confusion matrix from the test set
with tab_eval:
    try:
        cm = pd.read_csv("confusion_matrix.csv", index_col=0)
        st.write("Rows are the true labels, columns are the predicted labels.")
        st.dataframe(cm)

        fig, ax = plt.subplots()
        ax.imshow(cm.values, cmap="Blues")
        ax.set_xticks(range(3))
        ax.set_yticks(range(3))
        ax.set_xticklabels(labels)
        ax.set_yticklabels(labels)
        ax.set_xlabel("Predicted")
        ax.set_ylabel("True")
        for i in range(3):
            for j in range(3):
                ax.text(j, i, int(cm.values[i, j]), ha="center", va="center")
        st.pyplot(fig)
    except FileNotFoundError:
        st.info("Run train_lstm.py to create confusion_matrix.csv.")