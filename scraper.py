"""
Egypt E-commerce Scraper
Scrapes Amazon Egypt, Noon Egypt, and Jumia Egypt
"""
import time
import sys
import random
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from models import Product, Database


# ==========================================
# 1. Setup Browsers
# ==========================================
def setup_driver_headless():
    """متصفح مخفي لأمازون وجوميا."""
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--lang=en-US")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    service = Service("./chromedriver.exe")
    driver = webdriver.Chrome(service=service, options=options)
    driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
        'source': '''
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            })
        '''
    })
    return driver


def setup_driver_visible():
    """متصفح ظاهر لنون عشان تعدي الحماية."""
    options = Options()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--lang=en-US")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    service = Service("./chromedriver.exe")
    driver = webdriver.Chrome(service=service, options=options)
    driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
        'source': '''
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            })
        '''
    })
    return driver


# ==========================================
# Smart Filter (بقوة أكبر)
# ==========================================
def is_relevant_product(title: str, search_query: str) -> bool:
    title_lower = title.lower()
    query_lower = search_query.lower()
    base_query = query_lower[:-1] if query_lower.endswith('s') else query_lower

    if base_query not in title_lower:
        return False

    blocked = [
        "case", "cover", "holder", "stand", "strap", "chain", "cable", "charger",
        "adapter", "protector", "skin", "sticker", "ring", "pouch", "bag",
        "screen", "glass", "lens", "mount", "dock", "pad",
        "for car", "for desk", "controller", "gamepad", "trigger",
        "remote", "book", "books", "would you rather",
        "شنطة", "حقيبة", "كفر", "غطاء", "جراب", "شاحن", "محول", "كيبل", "سلك", "حامل", "ستاند"
    ]
    for kw in blocked:
        if kw in title_lower:
            return False
    return True


# ==========================================
# 2. Amazon Egypt (Headless)
# ==========================================
def scrape_amazon_eg(driver, search_query, max_pages=5):
    print(f"\nSearching Amazon Egypt for: {search_query}...")
    products_data = []
    base_url = f"https://www.amazon.eg/s?k={search_query.replace(' ', '+')}"

    for page in range(1, max_pages + 1):
        url = f"{base_url}&page={page}"
        print(f"  Page {page}...")
        try:
            driver.get(url)
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div[data-component-type='s-search-result']"))
            )
            time.sleep(random.uniform(3.0, 7.0))
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
            time.sleep(random.uniform(2.0, 4.0))

            soup = BeautifulSoup(driver.page_source, "html.parser")
            results = soup.find_all("div", {"data-component-type": "s-search-result"})

            if not results:
                print(f"  No results on page {page}, stopping.")
                break

            page_count = 0
            for item in results:
                try:
                    title_elem = item.find("h2")
                    title = title_elem.get_text(strip=True) if title_elem else "N/A"
                    if title == "N/A":
                        continue

                    price_elem = item.find("span", class_="a-price-whole")
                    price = price_elem.get_text(strip=True) if price_elem else "N/A"
                    if price != "N/A":
                        price = f"{price} EGP"
                        if price.startswith("0"):
                            continue

                    rating_elem = item.find("span", class_="a-icon-alt")
                    rating = rating_elem.get_text(strip=True) if rating_elem else "N/A"

                    link_elem = item.find("a", class_="a-link-normal")
                    link = f"https://www.amazon.eg{link_elem.get('href')}" if link_elem else "N/A"

                    products_data.append(Product(
                        source="Amazon Egypt",
                        title=title,
                        price=price,
                        rating=rating,
                        url=link
                    ))
                    page_count += 1
                except Exception:
                    continue
            print(f"  Page {page} - {page_count} products")
            time.sleep(random.uniform(3.0, 7.0))
        except Exception as e:
            print(f"  Failed page {page}: {e}")
            break

    seen = set()
    unique = []
    for p in products_data:
        if p.title not in seen and p.title != "N/A":
            seen.add(p.title)
            unique.append(p)

    unique = [p for p in unique if is_relevant_product(p.title, search_query)]
    print(f"Total Amazon Egypt: {len(unique)} unique products")
    return unique


# ==========================================
# 3. Noon Egypt (Visible)
# ==========================================
def scrape_noon_eg(driver, search_query, max_pages=5):
    print(f"\nSearching Noon Egypt for: {search_query}...")
    products_data = []
    base_url = f"https://www.noon.com/egypt-ar/search/?q={search_query.replace(' ', '+')}"

    for page in range(1, max_pages + 1):
        url = f"{base_url}&page={page}"
        print(f"  Page {page}...")
        try:
            driver.get(url)
            WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div[data-qa='product-block'], div[class*='productContainer'], div[class*='ProductBox'], div[class*='productBlock']"))
            )
            time.sleep(random.uniform(3.0, 7.0))
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
            time.sleep(random.uniform(2.0, 4.0))

            soup = BeautifulSoup(driver.page_source, "html.parser")
            results = soup.find_all("div", {"data-qa": "product-block"})
            if not results:
                results = soup.find_all("div", class_=lambda x: x and "productContainer" in x)
            if not results:
                results = soup.find_all("div", class_=lambda x: x and "productBlock" in x)
            if not results:
                results = soup.find_all("div", class_=lambda x: x and "ProductBox" in x)

            if not results:
                print(f"  No results on page {page}, stopping.")
                break

            page_count = 0
            for item in results:
                try:
                    title_elem = item.find("h2")
                    title = title_elem.get_text(strip=True) if title_elem else "N/A"
                    if title == "N/A":
                        continue

                    price_elem = item.find("span", class_="priceNow") or item.find("span", class_="price")
                    price = price_elem.get_text(strip=True) if price_elem else "N/A"
                    if price != "N/A":
                        price = price.replace("EGP", "").strip() + " EGP"
                        if price.startswith("0"):
                            continue

                    rating_elem = item.find("span", class_="rating")
                    rating = rating_elem.get_text(strip=True) if rating_elem else "N/A"

                    link_elem = item.find("a")
                    link = f"https://www.noon.com{link_elem.get('href')}" if link_elem else "N/A"

                    products_data.append(Product(
                        source="Noon Egypt",
                        title=title,
                        price=price,
                        rating=rating,
                        url=link
                    ))
                    page_count += 1
                except Exception:
                    continue
            print(f"  Page {page} - {page_count} products")
            time.sleep(random.uniform(3.0, 7.0))
        except Exception as e:
            print(f"  Failed page {page}: {e}")
            break

    seen = set()
    unique = []
    for p in products_data:
        if p.title not in seen and p.title != "N/A":
            seen.add(p.title)
            unique.append(p)
    unique = [p for p in unique if is_relevant_product(p.title, search_query)]
    print(f"Total Noon Egypt: {len(unique)} unique products")
    return unique


# ==========================================
# 4. Jumia Egypt (Headless)
# ==========================================
def scrape_jumia_eg(driver, search_query, max_pages=5):
    print(f"\nSearching Jumia Egypt for: {search_query}...")
    products_data = []
    base_url = f"https://www.jumia.com.eg/catalog/?q={search_query.replace(' ', '+')}"

    for page in range(1, max_pages + 1):
        url = f"{base_url}&page={page}#catalog-listing"
        print(f"  Page {page}...")
        try:
            driver.get(url)
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "article.prd"))
            )
            time.sleep(random.uniform(3.0, 7.0))
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
            time.sleep(random.uniform(2.0, 4.0))

            soup = BeautifulSoup(driver.page_source, "html.parser")
            results = soup.find_all("article", class_="prd")

            if not results:
                print(f"  No results on page {page}, stopping.")
                break

            page_count = 0
            for item in results:
                try:
                    title_elem = item.select_one(".name")
                    title = title_elem.get_text(strip=True) if title_elem else "N/A"
                    if title == "N/A":
                        continue

                    price_elem = item.select_one(".prc")
                    price = price_elem.get_text(strip=True) if price_elem else "N/A"
                    if price != "N/A":
                        price = price.replace("EGP", "").strip() + " EGP"
                        if price.startswith("0"):
                            continue

                    old_price_elem = item.select_one(".old")
                    old_price = old_price_elem.get_text(strip=True) if old_price_elem else ""

                    rating_elem = item.select_one(".stars")
                    rating = rating_elem.get_text(strip=True) if rating_elem else "N/A"

                    link_elem = item.select_one("a.core")
                    link = f"https://www.jumia.com.eg{link_elem.get('href')}" if link_elem else "N/A"

                    products_data.append(Product(
                        source="Jumia Egypt",
                        title=title,
                        price=price,
                        rating=rating,
                        old_price=old_price,
                        url=link
                    ))
                    page_count += 1
                except Exception:
                    continue
            print(f"  Page {page} - {page_count} products")
            time.sleep(random.uniform(3.0, 7.0))
        except Exception as e:
            print(f"  Failed page {page}: {e}")
            break

    seen = set()
    unique = []
    for p in products_data:
        if p.title not in seen and p.title != "N/A":
            seen.add(p.title)
            unique.append(p)
    unique = [p for p in unique if is_relevant_product(p.title, search_query)]
    print(f"Total Jumia Egypt: {len(unique)} unique products")
    return unique


# ==========================================
# 5. Main
# ==========================================
def main():
    if len(sys.argv) > 1:
        search_query = sys.argv[1]
    else:
        search_query = input("Enter product name: ").strip()

    if not search_query:
        search_query = "laptop"

    # أمازون وجوميا مخفيين
    driver_headless = setup_driver_headless()
    all_products = []

    try:
        try:
            amazon_data = scrape_amazon_eg(driver_headless, search_query, max_pages=5)
        except Exception as e:
            print(f"Amazon failed: {e}")
            amazon_data = []

        time.sleep(random.uniform(8.0, 12.0))

        try:
            jumia_data = scrape_jumia_eg(driver_headless, search_query, max_pages=5)
        except Exception as e:
            print(f"Jumia failed: {e}")
            jumia_data = []

    finally:
        driver_headless.quit()
        print("Headless browser closed.")

    # نون بمتصفح ظاهر
    driver_visible = setup_driver_visible()
    try:
        try:
            noon_data = scrape_noon_eg(driver_visible, search_query, max_pages=5)
        except Exception as e:
            print(f"Noon failed: {e}")
            noon_data = []
    finally:
        driver_visible.quit()
        print("Visible browser closed.")

    all_products.extend(amazon_data)
    all_products.extend(noon_data)
    all_products.extend(jumia_data)

    if all_products:
        df = pd.DataFrame([p.to_dict() for p in all_products])
        filename = f"products_{search_query.replace(' ', '_')}.csv"
        try:
            df.to_csv(filename, index=False, encoding='utf-8-sig')
            print(f"Results saved to: {filename}")
        except PermissionError:
            print(f"File {filename} is open in another program.")
            filename = f"products_{search_query.replace(' ', '_')}_new.csv"
            df.to_csv(filename, index=False, encoding='utf-8-sig')
            print(f"Results saved to: {filename}")
        print(f"Total products: {len(all_products)}")

        db = Database()
        db.save_products(all_products)

        print("\n" + "=" * 50)
        print("Cheapest 10 products:")
        print("=" * 50)
        cheapest = db.get_cheapest_for_query(search_query)
        for i, (source, title, price, url) in enumerate(cheapest, 1):
            print(f"{i}. [{source}] {title[:60]}")
            print(f"   Price: {price}\n")

    else:
        print("\nNo products found.")


if __name__ == "__main__":
    main()