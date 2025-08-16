import os
import requests
from bs4 import BeautifulSoup
import time

# === Config depuis variables Render ===
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# Recherche fixée sur "Nike Running Division"
SEARCH_QUERY = "Nike Running Division"
INTERVAL = int(os.getenv("INTERVAL", "60"))  # délai en secondes entre 2 checks

# === Fonction pour envoyer un message Telegram avec photo ===
def send_message(title, price, url, img_url):
    api_url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendPhoto"
    payload = {
        "chat_id": CHAT_ID,
        "photo": img_url,
        "caption": f"🆕 {title}\n💸 {price}\n🔗 {url}"
    }
    requests.post(api_url, data=payload)

# === Fonction pour chercher sur Vinted UK ===
def search_vinted(query):
    url = f"https://www.vinted.co.uk/catalog?search_text={query.replace(' ', '+')}"
    headers = {"User-Agent": "Mozilla/5.0"}
    r = requests.get(url, headers=headers)
    soup = BeautifulSoup(r.text, "html.parser")

    items = []
    for box in soup.find_all("div", class_="web_ui__ItemBox__itemBox"):
        link_tag = box.find("a", class_="web_ui__ItemBox__mainContent")
        if not link_tag:
            continue

        title = link_tag.get("title", "No title")
        href = "https://www.vinted.co.uk" + link_tag.get("href")

        # Récup prix
        price_tag = box.find("div", class_="web_ui__ItemBox__titleAndPrice")
        price = price_tag.get_text(strip=True) if price_tag else "N/A"

        # Récup image
        img_tag = box.find("img")
        img_url = img_tag["src"] if img_tag else ""

        items.append({"title": title, "url": href, "price": price, "img": img_url})
    return items

# === Boucle principale ===
def main():
    print("Bot started for Nike Running Division on Vinted UK...")
    seen = set()

    while True:
        try:
            items = search_vinted(SEARCH_QUERY)
            for item in items:
                if item["url"] not in seen:
                    seen.add(item["url"])
                    send_message(item["title"], item["price"], item["url"], item["img"])
                    print("Sent:", item)
        except Exception as e:
            print("Error:", e)

        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()
