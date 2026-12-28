import os
import requests

api_key = os.environ.get('API_KEY')
bot_token = os.environ.get('TELEGRAM_BOT_TOKEN')
chat_id = os.environ.get('TELEGRAM_CHAT_ID')

params = {
    'lat': '-6.408491',
    'lon': '106.780291',
    'appid': api_key,
    'cnt': 8,
}

response = requests.get('https://api.openweathermap.org/data/2.5/forecast', params=params)
response.raise_for_status()

listnya = response.json()['list']
akan_hujan = False
detail_cuaca = []

for x in listnya:
    dt = x['dt_txt']
    for y in x['weather']:
        if y['id'] < 700:
            akan_hujan = True
        detail_cuaca.append(f"- {dt}: {y['description']} (ID: {y['id']})")

kesimpulan = "☔ Bawalah Payung/Jas Hujan" if akan_hujan else "☀️ Tak Perlu Bawa Payung/Jas Hujan"
pesan = f"{kesimpulan}\n\nDetail Prakiraan (24 Jam):\n" + "\n".join(detail_cuaca)

# Kirim ke Telegram
telegram_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
res_tg= requests.post(telegram_url, data={'chat_id': chat_id, 'text': pesan})
print("Status Telegram:", res_tg.status_code)
print("Respon Telegram:", res_tg.text)
