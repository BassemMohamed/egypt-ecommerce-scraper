# Egypt E-Commerce Scraper 🇪🇬

A Python-based web scraper that collects product data (phones, laptops, TVs, etc.) from **Amazon Egypt**, **Noon Egypt**, and **Jumia Egypt**, and exports results to CSV and SQLite databases, with a simple Tkinter GUI.

## ✨ Features
- Scrapes product names, prices, ratings, and URLs from 3 major Egyptian e-commerce sites
- Smart filtering to exclude accessories (cases, holders, chargers, etc.) and zero-price items
- Deduplicates products per source
- Exports data to CSV and SQLite database
- Simple Tkinter GUI for non-technical users
- Headless Chrome for Amazon & Jumia, visible Chrome for Noon (to bypass bot detection)
- Modular code structure (`scraper.py`, `models.py`, `gui.py`)

## 🛠 Tech Stack
- **Language**: Python 3.x
- **Scraping**: Selenium WebDriver, BeautifulSoup4
- **Data**: Pandas, SQLite
- **GUI**: Tkinter

## 📁 Project Structure
```text
egypt_scraper/
├── scraper.py          # Main scraping logic (Amazon, Noon, Jumia)
├── models.py           # Product model + SQLite Database handler
├── gui.py              # Tkinter GUI interface
├── requirements.txt    # Python dependencies
├── .gitignore          # Git ignore rules
└── README.md           # This file

🚀 Installation
git clone https://github.com/BassemMohamed/egypt-ecommerce-scraper.git
cd egypt-ecommerce-scraper
python -m venv .venv
.venv\Scripts\activate      # On Windows
pip install -r requirements.txt

⚙️ Setup
Download chromedriver.exe matching your Chrome version and place it in the project root.
Install dependencies: pip install -r requirements.txt

▶️ Usage
# Run the scraper from command line
python scraper.py "phones"

# Or run the GUI
python gui.py

📊 Output
CSV file: products_<query>.csv
SQLite database: products.db (table: products)
Console shows the cheapest 10 products found

⚠️ Notes
chromedriver.exe is not included in this repo (due to size and OS-specificity).
Noon Egypt runs with a visible browser because it blocks headless requests.
Websites may change their HTML structure; selectors may need updates.
Random delays are used to reduce the risk of being blocked.

👤 Author
Bassem Mohamed

