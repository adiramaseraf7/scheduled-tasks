import os
from datetime import datetime, timedelta
import requests

api_key = os.environ.get('API_KEY')
bot_token = os.environ.get('TELEGRAM_BOT_TOKEN')
chat_id = os.environ.get('TELEGRAM_CHAT_ID')

lat = '-6.408491'
lon = '106.780291'

# 1. Cek Cuaca Saat Ini (Real-time / Current Weather)
url_now = "https://api.openweathermap.org/data/2.5/weather"
res_now = requests.get(url_now, params={'lat': lat, 'lon': lon, 'appid': api_key, 'units': 'metric'})
res_now.raise_for_status()
data_now = res_now.json()

cuaca_sekarang = data_now['weather'][0]['description']
id_sekarang = data_now['weather'][0]['id']
suhu_sekarang = data_now['main']['temp']

# 2. Cek Prakiraan 12 Jam ke Depan (cnt=4 -> 4 x 3 jam)
url_forecast = "https://api.openweathermap.org/data/2.5/forecast"
res_fc = requests.get(url_forecast, params={'lat': lat, 'lon': lon, 'appid': api_key, 'cnt': 4, 'units': 'metric'})
res_fc.raise_for_status()
listnya = res_fc.json()['list']

akan_hujan = id_sekarang < 700
detail_cuaca = []

for x in listnya:
    # Konversi waktu UTC dari OpenWeatherMap ke WIB (+7 jam)
    dt_utc = datetime.strptime(x['dt_txt'], '%Y-%m-%d %H:%M:%S')
    dt_wib = (dt_utc + timedelta(hours=7)).strftime('%H:%M WIB')
    suhu = x['main']['temp']

    for y in x['weather']:
        if y['id'] < 700:
            akan_hujan = True
        detail_cuaca.append(f"- {dt_wib}: {y['description']} ({suhu}°C)")

kesimpulan = "☔ Bawalah Payung/Jas Hujan" if akan_hujan else "☀️ Tak Perlu Bawa Payung/Jas Hujan"

pesan = (
    f"{kesimpulan}\n\n"
    f"📍 Saat ini: {cuaca_sekarang} ({suhu_sekarang}°C)\n\n"
    f"🕒 Prakiraan 12 Jam ke Depan:\n" + "\n".join(detail_cuaca)
)

# Kirim ke Telegram
host = "api.telegram.org"
telegram_url = f"https://{host}/bot{bot_token}/sendMessage"
res_tg = requests.post(telegram_url, data={'chat_id': chat_id, 'text': pesan})
res_tg.raise_for_status()
