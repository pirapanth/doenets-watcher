import os
import urllib.parse
import requests
from playwright.sync_api import sync_playwright

URL = "https://applications.doenets.lk/exams"
STATE_FILE = "seen_exams.txt"
PHONE = os.environ["WHATSAPP_PHONE"]   # Format: +947XXXXXXXX
API_KEY = os.environ["CALLMEBOT_KEY"]

def send_whatsapp(message):
    encoded_msg = urllib.parse.quote(message)
    api_url = f"https://callmebot.com{PHONE}&text={encoded_msg}&apikey={API_KEY}"
    requests.get(api_url, timeout=15)

def fetch_current_exams():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(URL, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(3000)  # Allow dynamic cards/rows to render
        
        # Extract text lines from the main exam list container
        lines = [line.strip() for line in page.inner_text("body").splitlines() if len(line.strip()) > 15]
        browser.close()
        return list(dict.fromkeys(lines))

def main():
    current_items = fetch_current_exams()
    
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            seen_items = set(line.strip() for line in f)
    else:
        seen_items = set()

    new_items = [item for item in current_items if item not in seen_items]

    if new_items and seen_items:
        alert_text = "🚨 New DoE Exam / Vacancy Alert:\n\n" + "\n".join(new_items[:5]) + f"\n\nApply: {URL}"
        send_whatsapp(alert_text)

    with open(STATE_FILE, "w", encoding="utf-8") as f:
        for item in current_items:
            f.write(item + "\n")

if __name__ == "__main__":
    main()
