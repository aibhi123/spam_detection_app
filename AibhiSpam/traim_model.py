import pickle
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

# Load your dataset
data = pd.read_csv('spam.tsv', delimiter='\t', on_bad_lines='skip')
X = data['message']
y = data['label']

# Split the data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Create and train the model
model = Pipeline([
    ('tfidf', TfidfVectorizer()),
    ('clf', MultinomialNB())
])
model.fit(X_train, y_train)

# Save the model to a .pkl file
with open('spam_detector_model.pkl', 'wb') as f:
    pickle.dump(model, f)

print("Model saved successfully as spam_detector_model.pkl")
