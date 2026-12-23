"""Downloads the 4 Olist CSV files into the data folder.

The original is on Kaggle, which needs a login. This uses a copy on Hugging Face
and checks that each file is exactly the one this project was built with.
"""
import hashlib
import urllib.request
from pathlib import Path

URL = "https://huggingface.co/datasets/bulutttt/olist-raw-data/resolve/5acf1f37d7197d4979e714721a1ec13a7c3da728/"
FILES = {
    "olist_customers_dataset.csv": "983a422239e1712ded753b3bf9ecf47dc73f144d306029dcfa99e70a226883d2",
    "olist_order_items_dataset.csv": "0bc4d068c4fe38cbb01bd90e8746e3c613fe7b4baef75fab7b0e329701c3e279",
    "olist_order_reviews_dataset.csv": "012b61c7593e34f51fa614efdf802b9c7056ce6aae5307ddb93236e7cfc797d7",
    "olist_orders_dataset.csv": "8df58ef3d2d7e9944010f7beecd9b75367f5588ec6e3c91cec19ae3345ef9ecf",
}

DATA = Path(__file__).parent / "data"
DATA.mkdir(exist_ok=True)

for name, expected in FILES.items():
    content = urllib.request.urlopen(URL + name, timeout=120).read()
    if hashlib.sha256(content).hexdigest() != expected:
        raise SystemExit(f"{name} is different from the expected file.")
    (DATA / name).write_bytes(content)
    print(f"Downloaded {name}")
