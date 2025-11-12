import os, requests, json
from utils.logger import log
CAL_URL = "https://api.cal.com/v2/bookings"
def create_booking(name: str, email: str, start_iso: str, event_type_id: int, timezone: str):
    token = os.getenv("CALCOM_API_KEY")
    api_version = os.getenv("CALCOM_API_VERSION", "2024-08-12")
    if not token:
        raise RuntimeError("CALCOM_API_KEY missing")
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "cal-api-version": api_version
    }
    payload = {
        "eventTypeId": int(event_type_id),
        "start": start_iso,
        "responses": {"name": name or "Guest", "email": email or "guest@example.com"},
        "timezone": timezone,
    }
    log("ACTION", f"cal.com create_booking payload: {payload}")
    r = requests.post(CAL_URL, headers=headers, data=json.dumps(payload), timeout=30)
    if r.status_code not in (200, 201):
        log("ACTION", f"cal.com error {r.status_code}: {r.text}")
        raise RuntimeError(f"Cal.com error: {r.text}")
    data = r.json()
    booking_uid = data.get("booking", {}).get("uid") or data.get("uid")
    join_url = data.get("booking", {}).get("metadata", {}).get("videoCallUrl") or data.get("videoCallUrl")
    log("ACTION", f"cal.com response: bookingUid={booking_uid}, join_url={join_url}")
    return data
