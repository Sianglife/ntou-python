import requests

citys = ['taipei', 'keelung', 'taichung', 'kaohsiung']

location_coordinate = {
    'taipei': (25.047407, 121.519379),
    'keelung': (25.131358, 121.741027),
    'taichung': (24.147309, 120.673598),
    'kaohsiung': (22.631184, 120.302056)
}

temperatures = {}

def getReqestURL(lat, lng):
    return f"https://api.open-meteo.com/v1/forecast?latitude={str(lat)}&longitude={str(lng)}&current_weather=true&temperature_unit=celsius&timezone=Asia/Taipei"

def getWeather(city: str):
    global temperatures

    url = getReqestURL(location_coordinate[city][0], location_coordinate[city][1])
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    data = r.json()
    temperatures[city] = data['current_weather']['temperature']
    return (city, data['current_weather'])

def printCityWeather(data: tuple[str, dict]):
    print(f"{data[0]}: temperature {data[1]['temperature']} °C, windspeed {data[1]['windspeed']} km/h")

print("----current weather for each city----")
for city in citys:
    printCityWeather(getWeather(city))

print("----comparet temperature----")
max_city = max(temperatures, key=temperatures.get)
min_city = min(temperatures, key=temperatures.get)
print("Max temperature:", max_city, temperatures[max_city], "°C")
print("Min temperature:", min_city, temperatures[min_city], "°C")
