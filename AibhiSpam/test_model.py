import pickle

# Load the trained model from a .pkl file
try:
    with open('spam_detector_model.pkl', 'rb') as f:
        model = pickle.load(f)
    print("Model loaded successfully.")
except FileNotFoundError:
    print("Model file not found.")
    exit(1)

# Example input data
sample_messages = [
    "Congratulations! You've won a $1000 Walmart gift card. Click here to claim now!",
    "Hi John, are we still meeting for lunch tomorrow?",
    "Free entry in a weekly contest to win a new iPhone!",
    "Can you send me the notes from today's meeting?"
]

# Preprocess messages (convert to lowercase)
sample_messages = [msg.lower() for msg in sample_messages]

# Predict with the trained model
predictions = model.predict(sample_messages)

# Output the predictions
for message, prediction in zip(sample_messages, predictions):
    print(f"Message: {message}\nPrediction: {'Spam' if prediction == 'spam' else 'Not Spam'}\n")
