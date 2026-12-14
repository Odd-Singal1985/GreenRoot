# GreenRoot Nursery

GreenRoot is a small online plant and gardening store built as a college mini project. It models a family-run nursery in Pune started in 2015, with a Flask web application, SQLite database, and Selenium 4 automated tests.

## Features
- User registration and login with server-side validation and hashed passwords
- Product catalog with 8 seeded items (indoor plants, pots, tools)
- Category filtering and keyword search
- Product detail pages with botanical names and care tips
- Cart with quantity +/- controls, item removal, and automatic delivery calculation (free above Rs. 999, otherwise Rs. 60)
- Cash on Delivery checkout with 6-digit pincode validation and order ID generation (`GR-YYYYMMDD-0001`)
- Data-driven Selenium 4 tests using Page Object Model, `pytest`, and `pytest-html`

## Tech Stack
- Python 3, Flask 3.1.0, Jinja2
- SQLite3 (auto-created and seeded on first run)
- HTML5, CSS3, Vanilla JavaScript
- Selenium 4.29.0 (with Selenium Manager), pytest 8.3.5, pytest-html 4.1.1
- Pillow 13.0.0, requests 2.34.2

## Folder Structure
```
greenroot/
|-- app.py
|-- database.py
|-- download_images.py
|-- pytest.ini
|-- requirements.txt
|-- run_all.bat
|-- README.md
|-- static/
|   |-- css/style.css
|   |-- js/main.js
|   |-- images/
|-- templates/
|-- tests/
|   |-- conftest.py
|   |-- test_auth.py
|   |-- test_shop.py
|   |-- pages/
|   |-- test_data/
|   |-- utils/
|-- reports/
|   |-- test_report.html
|   |-- test_results.csv
|   |-- screenshots/
|-- docs/
    |-- TEST_CASES.md
    |-- PROJECT_REPORT.md
```

## Setup and How to Run
1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Download product and hero images:
   ```
   python download_images.py
   ```
3. Run the web app manually:
   ```
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser. Default demo user: `anita@greenroot.in` / `plant123`.
4. Run automated tests:
   ```
   pytest
   ```
   Or run everything in one click on Windows with `run_all.bat`.

## How Data-Driven Testing Works
All test inputs live in `tests/test_data/`:
- `config.json`: base URL, headless mode, wait timeout, and valid login credentials.
- `register_data.csv`, `login_data.csv`, `shop_data.csv`: test rows loaded by `tests/utils/data_reader.py` and passed to `@pytest.mark.parametrize`.
- `conftest.py` starts Flask on port 5055 with a fresh `test_greenroot.db` for each run, and writes `reports/test_results.csv` and `reports/test_report.html`.

## Viewing the Database in DB Browser for SQLite
1. Open **DB Browser for SQLite**.
2. Click **Open Database** and select `greenroot.db` in the `greenroot/` folder.
3. Go to **Browse Data** and pick a table (`users`, `products`, `cart_items`, `orders`, `order_items`) to inspect the rows.

## Photo Credits
Product and nursery shelf photos were downloaded from Pexels contributors and cropped locally into `static/images/` using `download_images.py`.
