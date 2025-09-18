# read_token.py
import os
import pickle
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow

# 1️⃣ Define Gmail API scope
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def gmail_authenticate():
    creds = None

    # 2️⃣ Load token.pkl if it exists
    if os.path.exists("token.pkl"):
        with open("token.pkl", "rb") as token_file:
            creds = pickle.load(token_file)
        print("✅ Loaded token.pkl successfully!")
    else:
        print("⚠️ token.pkl not found. Starting authentication flow...")

    # 3️⃣ If creds are invalid or expired, refresh or authenticate
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            print("🔄 Token refreshed successfully!")
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
            print("✅ New token created!")

        # Save token for next time
        with open("token.pkl", "wb") as token_file:
            pickle.dump(creds, token_file)
            print("💾 token.pkl saved!")

    # 4️⃣ Build Gmail API service
    service = build("gmail", "v1", credentials=creds)
    return service

# 5️⃣ Test fetching emails
if __name__ == "__main__":
    service = gmail_authenticate()
    
    # Fetch first 5 emails
    results = service.users().messages().list(userId="me", maxResults=5).execute()
    messages = results.get("messages", [])
    
    if not messages:
        print("No emails found.")
    else:
        print(f"Found {len(messages)} emails. Listing snippets:\n")
        for msg in messages:
            txt = service.users().messages().get(userId="me", id=msg["id"]).execute()
            snippet = txt.get("snippet", "")
            print(f"- {snippet}\n{'-'*50}")
