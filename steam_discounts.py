import requests
import time
import json
import os

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID")
SITE_URL = "https://gamesalepro.ru"
MIN_DISCOUNT = 50

GAMES = [
    {"app_id": "1091500", "title": "Cyberpunk 2077"},
    {"app_id": "292030", "title": "The Witcher 3"},
    {"app_id": "271590", "title": "Grand Theft Auto V"},
    {"app_id": "1174180", "title": "Red Dead Redemption 2"},
    {"app_id": "1245620", "title": "ELDEN RING"},
    {"app_id": "289070", "title": "Civilization VI"},
    {"app_id": "588650", "title": "Dead Cells"},
    {"app_id": "2050650", "title": "Resident Evil 4"},
    {"app_id": "1551360", "title": "Forza Horizon 5"},
    {"app_id": "990080", "title": "Hogwarts Legacy"},
    {"app_id": "413150", "title": "Stardew Valley"},
    {"app_id": "782330", "title": "DOOM Eternal"},
]

def get_price(app_id):
    for cc in ['ru', None, 'us']:
        params = f"?appids={app_id}&l=ru"
        if cc:
            params += f"&cc={cc}"
        url = "https://store.steampowered.com/api/appdetails" + params
        try:
            response = requests.get(url, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
                'Accept-Language': 'ru-RU,ru;q=0.9'
            }, timeout=10)
        except requests.RequestException:
            continue
        data = response.json().get(str(app_id), {})
        if data.get('success'):
            game = data['data']
            return {
                'name': game.get('name'),
                'price': game.get('price_overview')
            }
    return None

def send_to_channel(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": int(CHANNEL_ID),
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": False
    }
    
    for attempt in range(1, 4):  # 3 попытки
        try:
            r = requests.post(url, json=payload, timeout=15)
            print(f"Telegram: {r.status_code} (попытка {attempt})")
            if r.status_code == 200:
                return True
        except requests.RequestException as e:
            print(f"⚠️ Попытка {attempt} не удалась: {e}")
            time.sleep(2)  # пауза перед повтором
    
    print("❌ Не удалось отправить сообщение после 3 попыток.")
    return False

def main():
    print("🚀 Проверка скидок...")
    for game in GAMES:
        result = get_price(game["app_id"])
        if not result or not result['price']:
            continue
        price = result['price']
        discount = price.get('discount_percent', 0)
        if discount >= MIN_DISCOUNT:
            final_price = price.get('final_formatted', '—')
            initial_price = price.get('initial_formatted', '')
            encoded_name = requests.utils.quote(result['name'])
            calc_url = f"{SITE_URL}/calc.html?game={encoded_name}&price={price.get('final', 0)/100:.0f}"
            text = (
                f"🔥 <b>{result['name']} — скидка {discount}%!</b>\n\n"
                f"💰 Цена: <b>{final_price}</b> <s>{initial_price}</s>\n\n"
                f"👉 <a href='{calc_url}'>Купить на GameSALE</a>"
            )
            send_to_channel(text)
            print(f"   ✅ {result['name']} ({discount}%)")
        else:
            print(f"   {result['name']}: {discount}%")
    print("✅ Готово.")

if __name__ == "__main__":
    main()
