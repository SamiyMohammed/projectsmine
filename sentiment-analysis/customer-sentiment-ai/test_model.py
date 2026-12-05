import joblib

model = joblib.load("sentiment_model.joblib")
labels = ["Negative", "Neutral", "Positive"]

print("Paste a review and press Enter. Type 'quit' to stop.\n")
while True:
    review = input("Review: ")
    if review.strip().lower() == "quit":
        break
    if not review.strip():
        continue
    prediction = model.predict([review])[0]
    print(f"Sentiment: {labels[prediction]}\n")