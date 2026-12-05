import pandas as pd
import numpy as np
import pickle
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Embedding, LSTM, Dense
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from negation_preprocess import tag_negation

# 1. Load the data, tag negations, and map labels to numbers
df = pd.read_csv("combined_reviews.csv")
df["review"] = df["review"].apply(tag_negation)
label_map = {"negative": 0, "neutral": 1, "positive": 2}
df["label_num"] = df["sentiment"].map(label_map)

# 2. Split into training and test sets
X_train, X_test, y_train, y_test = train_test_split(
    df["review"], df["label_num"], test_size=0.2, random_state=42
)

# 3. Turn words into numbers
MAX_WORDS = 10000
MAX_LEN = 50
tokenizer = Tokenizer(num_words=MAX_WORDS)
tokenizer.fit_on_texts(X_train)
X_train_seq = pad_sequences(tokenizer.texts_to_sequences(X_train), maxlen=MAX_LEN)
X_test_seq = pad_sequences(tokenizer.texts_to_sequences(X_test), maxlen=MAX_LEN)

# 4. Build the model: embedding, then LSTM, then 3 output scores
model = Sequential([
    Embedding(MAX_WORDS, 64),
    LSTM(64),
    Dense(3, activation="softmax")
])
model.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["accuracy"])

# 5. Train
model.fit(X_train_seq, y_train, epochs=3, batch_size=32, validation_split=0.1)

# 6. Evaluate
pred = np.argmax(model.predict(X_test_seq), axis=1)
print(classification_report(y_test, pred, target_names=["Negative", "Neutral", "Positive"]))

from sklearn.metrics import confusion_matrix

cm = confusion_matrix(y_test, pred)
print(cm)
labels = ["Negative", "Neutral", "Positive"]
pd.DataFrame(cm, index=labels, columns=labels).to_csv("confusion_matrix.csv")

# 7. Save the model and tokenizer
model.save("sentiment_lstm.keras")
with open("tokenizer.pickle", "wb") as f:
    pickle.dump(tokenizer, f)