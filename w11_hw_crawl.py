import requests
import pandas as pd
import time
from bs4 import BeautifulSoup

DELAY_TIME = 0.01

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

book_urls = []

for i in range(1, 51):
    print('Scraping page', i)
    list_page_url = f"https://books.toscrape.com/catalogue/page-{i}.html"

    res = requests.get(list_page_url, timeout=10)
    res.raise_for_status()    
    soup = BeautifulSoup(res.text, 'html5lib')
    links = soup.find_all('div', class_="image_container")
    for link in links:
        url = "https://books.toscrape.com/catalogue/" + link.find('a')['href']
        print('url', url)
        book_urls.append(url)
    time.sleep(DELAY_TIME)

book_data = []
for url in book_urls:
    print('book_data', url)
    res = requests.get(url, timeout=10)
    res.raise_for_status()    
    soup = BeautifulSoup(res.text, 'html5lib')

    # Get Category
    category = soup.find_all('ul', class_="breadcrumb", recursive=True)[0].find_all('li')[2].find('a').contents[0]

    # Get title
    title = soup.find_all('div', class_='product_main')[0].find('h1').contents[0]

    # Get UPC
    table = soup.find_all('table', class_='table')[0]
    upc = table.find_all('tr')[0].find('td').contents[0]
    
    # Get Price
    price = table.find_all('tr')[3].find('td').contents[0][1:]

    # Get Rate
    star_rating_component = soup.find('p', class_='star-rating')
    star_rating_txt = star_rating_component['class']
    rate = ratingTextToNum(star_rating_txt[1])

    # Get stock_text
    stock_text = str(soup.find('p', class_='availability').contents[2]).strip()


    item = (
        upc,
        title,
        category,
        price,
        rate,
        stock_text,
        url
    )
    book_data.append(item)
    time.sleep(DELAY_TIME)


print(book_data)

df = pd.DataFrame(
    data=book_data,
    columns=['upc', 'title', 'category', 'price', 'rating', 'stock', 'url']
)
df.to_csv('raw_books.csv')
print(df)