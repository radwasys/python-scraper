import requests
r = requests.get("https://books.toscrape.com/robots.txt")

if r.status_code == 404:
    print("no robots file found")

