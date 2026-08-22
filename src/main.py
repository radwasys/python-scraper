import requests
import os
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import datetime
import json
from pydantic import BaseModel
from jsonschema import validate
from jsonschema.exceptions import ValidationError

headers = {
    "user-agent" : "FlyRankInternshipA9/1.0 (https://github.com/radwasys/python-scraper)" 
}
url = "https://books.toscrape.com/catalogue/category/books_1/index.html"

class Book(BaseModel):
    title: str
    product_url: str
    price_text: str
    price_gbp: float
    availability_text: str
    rating_text: str
    description: str | None
    source_page: str
    fetched_at: str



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


def get_book_info(book_url, page_url, valid_books, error_books):

    r = requests.get(book_url, timeout=5, headers=headers)
    soup = BeautifulSoup(r.text, 'html.parser')
    price_text = soup.find("p", "price_color").text
    price = float(price_text[2:7])
    info = {
        "title" : soup.find("div", "product_main").h1.text,
        "product_url" : book_url,
        "price_text" : price_text,
        "price_gbp" : price,
        "availability_text" : soup.find("p", "instock").text,
        "rating_text" : soup.find("p", "star-rating")["class"][-1],
        "description" : soup.find("div", id="product_description").next_sibling.next_sibling.text,
        "source_page" : page_url,
        "fetched_at" : str(datetime.datetime.now())
    }

    try:
        schema = Book.model_json_schema()
        validate(info, schema)
        valid_books.append(info)

    except ValidationError as error:
        info["error"] = str(error)
        error_books.append(info)



book_links = []
valid_books = []
error_books = []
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
            get_book_info(book_url, url, valid_books, error_books)
    
    next_link = soup.find("li", "next").a.get("href")
    url = urljoin(url, next_link) 

with open("output/books.json", "w") as f:
    f.write(json.dumps(valid_books, indent=3))

with open("errors.json", "w") as f:
    f.write(json.dumps(error_books, indent=3))

print("catalogue pages=", len(pages))
print("discovered=", all_book_urls)
print("unique_urls=", len(book_links))
print("detail_pages=", len(book_links))
