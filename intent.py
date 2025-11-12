
import re
from datetime import datetime, timedelta
import dateutil.parser

def parse_meeting_intent(text: str, default_tz: str = "Asia/Kolkata"):
    if "schedule a meeting" in text.lower():
        name_match = re.search(r"with\s+([A-Z][a-zA-Z]+)", text)
        email_match = re.search(r"([\w\.-]+@[\w\.-]+)", text)
        when_phrase = None
        m_when = re.search(r"(today|tomorrow|on\s+\w+day|\d{1,2}\s*\w+\s*\d{4}|\d{1,2}/\d{1,2}/\d{2,4}).*?(\d{1,2}(:\d{2})?\s*(am|pm)?)", text, re.IGNORECASE)
        if m_when:
            when_phrase = m_when.group(0)
        else:
            m_t = re.search(r"(tomorrow|today).*?(\d{1,2}(:\d{2})?\s*(am|pm)?)", text, re.IGNORECASE)
            when_phrase = m_t.group(0) if m_t else "tomorrow 10 am"
        try:
            dt = dateutil.parser.parse(when_phrase, fuzzy=True, default=datetime.now())
        except Exception:
            dt = datetime.now() + timedelta(days=1)
            dt = dt.replace(hour=10, minute=0, second=0, microsecond=0)
        return {
            "intent": "schedule_meeting",
            "name": name_match.group(1) if name_match else "Guest",
            "email": email_match.group(1) if email_match else None,
            "when_text": when_phrase,
            "start_dt": dt
        }
    return None
