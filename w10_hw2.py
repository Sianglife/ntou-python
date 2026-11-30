import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

url = "https://quotes.toscrape.com/js/"

# method 1
print("法1: requests")
r = requests.get(url, timeout=30)
r.raise_for_status()
soup = BeautifulSoup(r.text, 'html5lib')
quotes = soup.find_all('div', class_="quote")

requests_count = len(quotes)
print("取得quote數量:", requests_count)

# method2
print("法2: Playwright")
with sync_playwright() as p:
    browser = p.chromium.launch()
    try:
        page = browser.new_page()
        page.goto(url, wait_until="load")
        # 等待 JavaScript 產生語錄元素後，再取得網頁內容。
        page.locator("div.quote").first.wait_for(state="visible")
        soup = BeautifulSoup(page.content(), 'html5lib')
        quotes = soup.find_all('div', class_="quote")
    finally:
        browser.close()

author_counts = {}
for idx, quote in enumerate(quotes, start=1):
    text = quote.find('span', class_="text").get_text(strip=True)
    author = quote.find('small', class_="author").get_text(strip=True)
    print(f"{idx}. {text}")
    print(f"   作者: {author}")
    author_counts[author] = author_counts.get(author, 0) + 1

playwright_count = len(quotes)
print("語錄總數:", playwright_count)

print("\n兩種方法取得的語錄數量比較:")
print(f"requests: {requests_count} 則")
print(f"Playwright: {playwright_count} 則")
print(f"Playwright 比 requests 多 {playwright_count - requests_count} 則")
print("requests 只取得原始 HTML。Playwright 可以執行 JavaScript生成，取得動態產生的語錄。")
