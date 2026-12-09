import pandas as pd

df = pd.read_csv('./w11_lab.csv')


def one():
    print('平均AQI:', df[['aqi']].mean(axis=0).round(1).to_list()[0])
    print('最高AQI:', df[['aqi']].max(axis=0).round(1).to_list()[0])
    print('最低AQI:', df[['aqi']].min(axis=0).round(1).to_list()[0])
    print('AQI標準差:', df[['aqi']].std(axis=0).round(1).to_list()[0])
    print()

def two():
    print('平均PM2.5:', df[['pm2.5']].mean(axis=0).round(1).to_list()[0])
    print('最高PM2.5:', df[['pm2.5']].max(axis=0).round(1).to_list()[0])
    print('最低PM2.5:', df[['pm2.5']].min(axis=0).round(1).to_list()[0])
    print('PM2.5標準差:', df[['pm2.5']].std(axis=0).round(1).to_list()[0])
    print()

def three():
    print('平均AQI排名')
    avg_aqi_groupby_county = df.groupby('county')['aqi'].mean().round(1).sort_values(ascending=False).to_dict()
    for county, avg_aqi in avg_aqi_groupby_county.items():
        print(f"{county}: {avg_aqi}")
    print()

def four():
    idxs = df.groupby('county')['aqi'].idxmax().to_list()
    county, aqi, sitename, time =df.round(1).loc[df.groupby('county')['aqi'].idxmax(),
                                    ['county', 'aqi', 'sitename', 'datacreationdate']].to_dict().values()

    for idx in idxs:
        print(f"{county[idx]} {sitename[idx]} {aqi[idx]} {time[idx]}")

while True:
    try:
        inp = input('請輸入1-4: ')
        if inp == "1":
            one()
        elif inp == "2":
            two()
        elif inp == "3":
            three()
        elif inp == "4":
            four()
        else:
            print("Error")
    except EOFError:
        break