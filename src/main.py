import requests
import os
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import datetime
import json

headers = {
    "user-agent" : "FlyRankInternshipA9/1.0 (https://github.com/radwasys/python-scraper)" 
}
url = "https://books.toscrape.com/catalogue/category/books_1/index.html"


def get_html(url, file_name):
    if(os.path.exists(file_name)):
        print("CACHE HIT")
        with open(file_name, "r") as f:
            return f.read()
    else:
        print("FETCH")
        r = requests.get(url, timeout=5, headers=headers)
        if(r.status_code == 200):
            with open(file_name, "w") as f:
                f.write(r.text)
            return r.text

def get_book_info(book_url, page_url):
    book_name = book_url.split("/")[-2]

    if(os.path.exists(f"cache/{book_name}.json")):
        return

    r = requests.get(book_url, timeout=5, headers=headers)
    soup = BeautifulSoup(r.text, 'html.parser')
    info = {
        "title" : soup.find("div", "product_main").h1.text,
        "product_url" : book_url,
        "price_text" : soup.find("p", "price_color").text,
        "availability_text" : soup.find("p", "instock").text,
        "rating_text" : soup.find("p", "star-rating")["class"][-1],
        "description" : soup.find("div", id="product_description").next_sibling.next_sibling.text,
        "source_page" : page_url,
        "fetched_at" : str(datetime.datetime.now())
    }
    with open(f"cache/{book_name}.json", "w") as f:
        f.write(json.dumps(info, indent=4))


book_links = []
pages = ["cache/catalogue-page-1.html", 
         "cache/catalogue-page-2.html",
         "cache/catalogue-page-3.html"]

all_book_urls = 0
for page in pages:
    html_text = get_html(url, page)
    soup = BeautifulSoup(html_text, 'html.parser')

    for book in soup.find_all("article", "product_pod"):
        all_book_urls+=1
        book_url = urljoin(url, book.div.a.get("href"))
        if book_url not in book_links:
            book_links.append(book_url)
            get_book_info(book_url, url)
    
    next_link = soup.find("li", "next").a.get("href")
    url = urljoin(url, next_link) 

print("catalogue pages=", len(pages))
print("discovered=", all_book_urls)
print("unique_urls=", len(book_links))
print("detail_pages=", len(book_links))
