from twilio.rest import Client
from dotenv import load_dotenv
import os

load_dotenv()

# Load from your .env file
ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_NUMBER = os.getenv("TWILIO_NUMBER")  # e.g., +1XXXXXXXXXX
MY_NUMBER = os.getenv("MY_NUMBER")          # e.g., +91XXXXXXXXXX (must be verified if on trial)

client = Client(ACCOUNT_SID, AUTH_TOKEN)

call = client.calls.create(
    to=MY_NUMBER,
    from_=TWILIO_NUMBER,
    url="https://nondedicative-john-accordant.ngrok-free.dev/voice"  # your Function URL
)

print(f"📞 Call started! SID: {call.sid}")
