import requests
import time
from bs4 import BeautifulSoup


urls = [
    "https://books.toscrape.com/",
    "https://books.toscrape.com/catalogue/page-2.html",
    "https://books.toscrape.com/catalogue/page-3.html"
]
prices = {}
rates = {}

def ratingTextToNum(txt):
    if txt == "One":
        return 1
    elif txt == "Two":
        return 2
    elif txt == "Three":
        return 3
    elif txt == "Four":
        return 4
    elif txt == "Five":
        return 5
    else:
        return -1

def getList(url):
    global prices
    res = requests.get(url, timeout=10)
    res.raise_for_status()

    soup = BeautifulSoup(res.text, 'html5lib')


    articles = soup.find_all('article', class_="product_pod")
    for article in articles:
        name = article.find('h3', recursive=True)
        title = name.find('a')['title']
        price_sec = article.find('div', class_='product_price')
        price = float(str(price_sec.find('p').contents[0])[2:])
        # print(title, price)
        star_rating_component = article.find('p', class_='star-rating')
        star_rating_txt = star_rating_component['class']
        rate = ratingTextToNum(star_rating_txt[1])
        # rate = star_rating_txt
        prices[title] = price
        rates[title] = rate
        

for idx, url in enumerate(urls):
    print(f"crawling page {idx + 1}...")
    getList(url)
    time.sleep(1)

print("total count:", len(prices))

# for book in prices:
#     print(book, prices[book])


max_price = float(input('Please input max price:'))

available_books = [
    name for name, price in prices.items() if price <= max_price
]
available_books.sort(key=lambda x: prices[x])

print("===搜尋結果===")
print("共找到", len(available_books), "本書籍")

for idx, book in enumerate(available_books):
    print()
    print(f"{idx}. {book}")
    print(f"   價格: £{prices[book]}")
    print(f"   評分: {rates[book]}星")
if not available_books:
    print("查無符合條件的書籍")
