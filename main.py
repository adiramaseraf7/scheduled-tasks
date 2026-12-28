import requests
import os
api_key = os.environ.get('API_KEY')
params = {
    'lat':'-6.408491',
    'lon':'106.780291',
    'appid':api_key,
    'cnt':8,
}
response = requests.get('https://api.openweathermap.org/data/2.5/forecast',params=params)

response.status_code
status = 'Tak Perlu Bawa Payung/Jas Hujan'
listnya = response.json()['list']
for x in listnya:
    datetime = x['dt_txt']
    for y in x['weather']:
        if y['id']<700:
            status = 'Bawalah Payung/Jas Hujan'
        else:
            status = 'Tak Perlu Bawa Payung/Jas Hujan'
        print(f'Datetime: {datetime}, ID : {y["id"]},Description : {y["description"]} status : {status}')




