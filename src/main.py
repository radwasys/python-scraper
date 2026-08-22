import requests
import os

headers = {
    "user-agent" : "FlyRankInternshipA9/1.0 (https://github.com/radwasys/python-scraper)" 
}
url = "https://books.toscrape.com/catalogue/category/books/travel_2/index.html"

r = requests.get(url, timeout=5)

if(r.status_code == 200):
    if(os.path.exists("cache/catalogue-page-1.html")):
        print("CACHE HIT")
    else:
        print("FETCH")
        with open("cache/catalogue-page-1.html", "w") as f:
            f.write(r.text)


