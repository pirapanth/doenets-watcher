import os
import requests
from playwright.sync_api import sync_playwright

HOST = "applications.doenets.lk"
URL = "https://" + HOST + "/exams"
STATE_FILE = "seen_exams.txt"
BOT_TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

def send_telegram(message):
    tg_host = "api." + "telegram.org"
    api_url = f"https://{tg_host}/bot{BOT_TOKEN}/sendMessage"
    response = requests.post(
        api_url,
        data={"chat_id": CHAT_ID, "text": message},
        timeout=15
    )
    response.raise_for_status()

def fetch_current_exams():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(URL, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(4000)
        lines = [
            line.strip()
            for line in page.inner_text("body").splitlines()
            if len(line.strip()) > 15
        ]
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

    if new_items:
        header = "🚨 New DoE Exam Alert:\n\n" if seen_items else "📋 Current DoE Exams:\n\n"
        body = "\n• ".join(new_items[:15])
        alert_text = f"{header}• {body}\n\nApply here: {URL}"
        send_telegram(alert_text[:4000])

    with open(STATE_FILE, "w", encoding="utf-8") as f:
        for item in current_items:
            f.write(item + "\n")

if __name__ == "__main__":
    main()
