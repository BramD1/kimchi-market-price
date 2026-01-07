from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import pandas as pd

# =========================
# Setup Driver
# =========================
options = Options()
options.add_argument("--start-maximized")

driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 15)

url = "https://www.tokopedia.com/search?st=&q=kimchi%201%20kg&srp_component_id=02.01.00.00&srp_page_id=&srp_page_title=&navsource="
driver.get(url)

# =========================
# Infinite Scroll Logic
# =========================
last_height = driver.execute_script("return document.body.scrollHeight")
same_height_count = 0

while True:
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)

    new_height = driver.execute_script("return document.body.scrollHeight")

    if new_height == last_height:
        same_height_count += 1
        if same_height_count >= 3:  # stop setelah 3x tidak ada perubahan
            break
    else:
        same_height_count = 0

    last_height = new_height

# =========================
# Parse HTML
# =========================
soup = BeautifulSoup(driver.page_source, "html.parser")
products = soup.find_all("div", {"class": "WABnq4pXOYQihv0hUfQwOg=="})

print(f"Total products scraped: {len(products)}")

# =========================
# Data Containers
# =========================
data = {
    "Nama Produk": [],
    "Harga Produk": [],
    "Nama Penjual": [],
    "Kota Toko": [],
    "Total Terjual": [],
    "Rating": []
}

# =========================
# Extract Data
# =========================
for product in products:
    def safe_find(tag, attrs):
        el = product.find(tag, attrs)
        return el.get_text(strip=True) if el else None

    data["Nama Produk"].append(
        safe_find("span", {"class": "_0T8-iGxMpV6NEsYEhwkqEg=="})
    )
    data["Harga Produk"].append(
        safe_find("div", {"class": "_67d6E1xDKIzw+i2D2L0tjw=="})
    )
    data["Nama Penjual"].append(
        safe_find("span", {"class": "T0rpy-LEwYNQifsgB-3SQw=="})
    )
    data["Kota Toko"].append(
        safe_find("span", {"class": "pC8DMVkBZGW7-egObcWMFQ=="})
    )
    data["Total Terjual"].append(
        safe_find("span", {"class": "se8WAnkjbVXZNA8mT+Veuw=="})
    )
    data["Rating"].append(
        safe_find("span", {"class": "_9jWGz3C-GX7Myq-32zWG9w=="})
    )

driver.quit()

# =========================
# Save to CSV
# =========================
df = pd.DataFrame(data)
df.to_csv("tokped_kimchi_scroll.csv", index=False)
