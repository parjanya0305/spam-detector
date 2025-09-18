import os
import pickle
import re
import nltk
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from nltk.corpus import stopwords

nltk.download('stopwords')

# Gmail API setup
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def gmail_authenticate():
    creds = None
    if os.path.exists("token.pkl"):
        with open("token.pkl", "rb") as token:
            creds = pickle.load(token)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.pkl", "wb") as token:
            pickle.dump(creds, token)
    return build("gmail", "v1", credentials=creds)

# Get emails from Gmail
def get_emails(service, max_results=50):
    result = service.users().messages().list(userId="me", maxResults=max_results).execute()
    messages = result.get("messages", [])
    email_texts = []
    for msg in messages:
        txt = service.users().messages().get(userId="me", id=msg["id"]).execute()
        try:
            snippet = txt["snippet"]
            email_texts.append(snippet)
        except:
            pass
    return email_texts

# Preprocess text
def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z]', ' ', text)
    tokens = [word for word in text.split() if word not in stopwords.words('english')]
    return " ".join(tokens)

# Train a simple spam detection model
def train_model():
    data = [
        ("Win money now!!!", "spam"),
        ("Hello, how are you?", "ham"),
        ("Get cheap meds today", "spam"),
        ("Meeting scheduled at 10 AM", "ham"),
    ]
    X = [clean_text(text) for text, label in data]
    y = [1 if label == "spam" else 0 for text, label in data]

    vectorizer = TfidfVectorizer()
    X_vec = vectorizer.fit_transform(X)

    model = MultinomialNB()
    model.fit(X_vec, y)
    return model, vectorizer

# Main
if __name__ == "__main__":
    service = gmail_authenticate()
    emails = get_emails(service, max_results=20)
    
    if not emails:
        print("No emails found!")
        exit()

    model, vectorizer = train_model()

    spam_count = 0
    ham_count = 0

    for email in emails:
        cleaned = clean_text(email)
        vec = vectorizer.transform([cleaned])
        prediction = model.predict(vec)[0]
        label = "SPAM 🚨" if prediction == 1 else "HAM ✅"

        if prediction == 1:
            spam_count += 1
        else:
            ham_count += 1

        print(f"Email Snippet: {email}\nPrediction: {label}\n{'-'*50}")

    print(f"\n✅ Total Emails Processed: {len(emails)}")
    print(f"✅ Total HAM Emails: {ham_count}")
    print(f"✅ Total SPAM Emails: {spam_count}")
