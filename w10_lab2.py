import requests
from bs4 import BeautifulSoup

url = "https://books.toscrape.com/"

res = requests.get(url, timeout=10)
res.raise_for_status()

soup = BeautifulSoup(res.text, 'html5lib')

books = {}

articles = soup.find_all('article', class_="product_pod")
for article in articles:
    name = article.find('h3', recursive=True)
    title = name.find('a')['title']
    price_sec = article.find('div', class_='product_price')
    price = float(str(price_sec.find('p').contents[0])[2:])
    # print(title, price)
    books[title] = price

# print(books)
max_book_name = max(books, key=books.get)
min_book_name = min(books, key=books.get)

print("----analysis of the books----")
print("total count:", len(books))
print("average price:", f"£{round(sum(books.values())/len(books), 2)}")
print()
print("The most expensive book:")
print(max_book_name, f"£{books[max_book_name]}")
print()
print("The cheapest book:")
print(min_book_name, f"£{books[min_book_name]}")