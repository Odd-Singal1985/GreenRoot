# GreenRoot Nursery - Project Report

## 1. Abstract
GreenRoot is a local web application for an online plant and gardening store, built with Python, Flask, and SQLite. It includes an automated end-to-end test suite using Selenium 4, pytest, and the Page Object Model.

## 2. Introduction
Small local nurseries often rely on phone orders or walk-in visits. I built GreenRoot to model a simple online storefront for a family-run nursery in Pune, where customers can browse plants, check care tips, add items to a cart, and place Cash on Delivery orders.

## 3. Objectives
- Build a clean, server-rendered web store using Flask and Jinja2.
- Store users, products, cart items, and orders in SQLite using parameterized queries.
- Automate core user flows (registration, login, search, filtering, cart, checkout, logout) using Selenium 4 and data-driven CSV files.

## 4. Architecture
```
+-------------------+       HTTP        +-------------------+
|   Web Browser /   | <---------------> |    Flask App      |
|  Selenium Driver  |   HTML / JSON     |    (app.py)       |
+-------------------+                   +-------------------+
                                                  |
                                                  | sqlite3 (SQL)
                                                  v
                                        +-------------------+
                                        |  SQLite Database  |
                                        |  (greenroot.db)   |
                                        +-------------------+
```

## 5. Database Tables and Relationships
I used SQLite because it requires no separate database server and stores everything in a single file (`greenroot.db`).
- `users`: `id` (PK), `name`, `email` (UNIQUE), `mobile`, `password_hash`, `created_at`
- `products`: `id` (PK), `sku` (UNIQUE), `name`, `botanical_name`, `pot_size`, `stock`, `price`, `mrp`, `description`, `category`, `rating`, `care_tip`, `image`
- `cart_items`: `id` (PK), `user_id` (FK -> users.id), `product_id` (FK -> products.id), `quantity`
- `orders`: `id` (PK), `order_number` (UNIQUE), `user_id` (FK -> users.id), `full_name`, `address`, `pincode`, `subtotal`, `delivery_charge`, `total`, `payment_method`, `expected_delivery`, `created_at`
- `order_items`: `id` (PK), `order_id` (FK -> orders.id), `product_id` (FK -> products.id), `product_name`, `price`, `quantity`

## 6. Modules
- `database.py`: creates tables and seeds 8 products plus a demo user on first run.
- `app.py`: handles routes, session authentication, Indian Rupee formatting, cart totals, and order creation.
- `download_images.py`: downloads real plant/pot photos and crops them to 600x600 (and 1600x600 for the hero).
- `tests/`: contains `conftest.py`, Page Object classes (`tests/pages/`), CSV/JSON test data (`tests/test_data/`), and test scripts (`test_auth.py`, `test_shop.py`).

## 7. Testing Methodology
I used pytest with Selenium 4 and the Page Object Model. Each test reads its inputs from CSV files in `tests/test_data/`. `conftest.py` starts a temporary Flask server on port 5055 with a fresh `test_greenroot.db` so tests never touch the main database.

## 8. Test Results
All 14 test cases (covering TC01 through TC08) passed in both consecutive test runs. Results are saved in `reports/test_report.html` and `reports/test_results.csv`.

## 9. Limitations
- Only Cash on Delivery is supported; online payment gateways are not integrated.
- Admin product management is done directly in SQLite rather than through a web admin panel.

## 10. Conclusion
GreenRoot meets the mini-project goals by combining a working Flask + SQLite web store with an automated, data-driven Selenium test suite.
