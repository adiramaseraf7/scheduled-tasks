import os
from datetime import datetime, timedelta
import requests

# Ambil environment variables dari GitHub Secrets
api_key = os.environ.get('API_KEY')
bot_token = os.environ.get('TELEGRAM_BOT_TOKEN')
chat_id = os.environ.get('TELEGRAM_CHAT_ID')

if not all([api_key, bot_token, chat_id]):
    raise ValueError("Pastikan API_KEY, TELEGRAM_BOT_TOKEN, dan TELEGRAM_CHAT_ID sudah diisi di GitHub Secrets!")

# Daftar titik koordinat rute/lokasi
lokasi_list = [
    {"nama": "Sawangan Permai, Depok", "lat": "-6.40688", "lon": "106.77605"},
    {"nama": "Ciganjur / Jagakarsa, Jaksel", "lat": "-6.33556", "lon": "106.80750"},
    {"nama": "Gedung Tifa, Kuningan Jaksel", "lat": "-6.23518", "lon": "106.82052"},
    {"nama": "Cisarua Puncak, Bogor", "lat": "-6.68000", "lon": "106.94000"},
    {"nama": "Sentul, Bogor", "lat": "-6.56300", "lon": "106.85600"},
    {"nama": "PIK, Jakarta Utara", "lat": "-6.10900", "lon": "106.74000"},
    {"nama": "Ancol / Lodan Raya, Jakut", "lat": "-6.12800", "lon": "106.81800"},
]

owm_host = "api.openweathermap.org"
owm_path = "/data/2.5"
url_now = "https://" + owm_host + owm_path + "/weather"
url_forecast = "https://" + owm_host + owm_path + "/forecast"
lokasi_hujan = []
perlu_payung_total = False
laporan_lokasi = []

for lok in lokasi_list:
    # 1. Cek Cuaca Saat Ini (Current Weather)
    res_now = requests.get(
        url_now,
        params={'lat': lok['lat'], 'lon': lok['lon'], 'appid': api_key, 'units': 'metric'}
    )
    res_now.raise_for_status()
    data_now = res_now.json()

    cuaca_skrg = data_now['weather'][0]['description']
    id_skrg = data_now['weather'][0]['id']
    suhu_skrg = round(data_now['main']['temp'])

    # 2. Cek Prakiraan 12 Jam ke Depan (cnt=4 -> 4 x 3 jam)
    res_fc = requests.get(
        url_forecast,
        params={'lat': lok['lat'], 'lon': lok['lon'], 'appid': api_key, 'cnt': 4, 'units': 'metric'}
    )
    res_fc.raise_for_status()
    list_fc = res_fc.json()['list']

    hujan_di_lokasi = id_skrg < 700 and (id_skrg != 500)
    detail_jam = []

    for slot in list_fc:
        dt_utc = datetime.strptime(slot['dt_txt'], '%Y-%m-%d %H:%M:%S')
        dt_wib = (dt_utc + timedelta(hours=7)).strftime('%H:%M WIB')
        suhu = round(slot['main']['temp'])
        peluang_hujan = round(slot.get('pop', 0) * 100)  # Persentase peluang hujan (0-100%)

        kondisi = slot['weather'][0]['description']
        kode_cuaca = slot['weather'][0]['id']

        # Tandai hujan jika kode hujan (< 700) DAN peluang hujan minimal 50%
        if kode_cuaca < 700 and (kode_cuaca != 500) and peluang_hujan >= 50:
            hujan_di_lokasi = True

        detail_jam.append(f"  • {dt_wib}: {kondisi} ({suhu}°C, hujan {peluang_hujan}%)")

    if hujan_di_lokasi:
        lokasi_hujan.append(lok['nama'])

    ikon_lokasi = "🌧️" if hujan_di_lokasi else "🌤️"
    blok_teks = (
        f"{ikon_lokasi} *{lok['nama']}*\n"
        f"Saat ini: {cuaca_skrg} ({suhu_skrg}°C)\n"
        + "\n".join(detail_jam)
    )
    laporan_lokasi.append(blok_teks)

# Susun kesimpulan utama & pesan lengkap
if lokasi_hujan:
    header = "☔ *KESIMPULAN: Bawa Payung / Jas Hujan!*\nHujan di: " + "; ".join(lokasi_hujan)
else:
    header = "☀️ *KESIMPULAN: Aman, Tak Perlu Bawa Payung*"

pesan_final = f"{header}\n\n" + "\n\n".join(laporan_lokasi)

# Kirim notifikasi ke Telegram
tg_host = "api.telegram.org"
telegram_url = f"https://{tg_host}/bot{bot_token}/sendMessage"

res_tg = requests.post(
    telegram_url,
    data={
        'chat_id': chat_id,
        'text': pesan_final,
        'parse_mode': 'Markdown'
    }
)
res_tg.raise_for_status()
print(f"Notifikasi cuaca {len(lokasi_list)} lokasi berhasil terkirim ke Telegram!")
