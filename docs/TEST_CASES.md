# GreenRoot Test Cases

| Test ID | Module | Description | Pre-conditions | Test Data (file & row) | Steps | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TC01_valid | Auth | Register with valid details | On `/register` | `register_data.csv` row 1 | Enter name, timestamped email, 10-digit mobile, 6+ char password, click Register | Redirects to `/products`, shows Browse Plants | Browse Plants shown | PASS |
| TC01_duplicate_email | Auth | Reject duplicate email | `anita@greenroot.in` exists | `register_data.csv` row 2 | Enter existing email and submit | Shows "already registered" error | Error shown: This email is already registered. | PASS |
| TC01_bad_mobile | Auth | Reject invalid mobile | On `/register` | `register_data.csv` row 3 | Enter 5-digit mobile and submit | Shows "10 digits" error | Error shown: Mobile number must be exactly 10 digits. | PASS |
| TC01_short_password | Auth | Reject short password | On `/register` | `register_data.csv` row 4 | Enter 3-char password and submit | Shows "at least 6 characters" error | Error shown: Password must be at least 6 characters. | PASS |
| TC02_valid | Auth | Login with valid credentials | User exists | `login_data.csv` row 1 | Enter valid email and password, click Login | Redirects to `/products` | Browse Plants shown | PASS |
| TC02_wrong_password | Auth | Reject wrong password | On `/login` | `login_data.csv` row 2 | Enter wrong password, click Login | Shows "Invalid email or password" | Error shown: Invalid email or password. | PASS |
| TC02_empty_fields | Auth | Reject empty login fields | On `/login` | `login_data.csv` row 3 | Leave email and password blank, click Login | Shows "Please enter both email and password" | Error shown: Please enter both email and password. | PASS |
| TC03_search_existing | Shop | Search for existing plant | Logged in | `shop_data.csv` row 1 | Type "Snake Plant" in search bar and submit | "Snake Plant" appears in results | Snake Plant displayed | PASS |
| TC03_search_missing | Shop | Search for missing product | Logged in | `shop_data.csv` row 2 | Type "Bonsai Tree" in search bar and submit | Shows "No products matched" | No products matched message displayed | PASS |
| TC04_category_pots | Shop | Filter by Pots category | Logged in | `shop_data.csv` row 3 | Click "Pots" filter button | Shows "Ceramic Planter" | Ceramic Planter displayed | PASS |
| TC05_add_to_cart | Shop | Add product to cart | Logged in, empty cart | `shop_data.csv` row 4 | Click Add to Cart on first product | Cart badge updates to `1` | Cart badge showed `1` | PASS |
| TC06_update_remove | Shop | Increase qty and remove item | Logged in, 1 item in cart | `shop_data.csv` row 5 | Click `+`, verify total changes, click Remove | Cart becomes empty ("Your cart is empty") | Total updated, then cart showed empty | PASS |
| TC07_checkout | Shop | Place order with valid details | Logged in, 1 item in cart | `shop_data.csv` row 6 | Go to checkout, enter name, address, 6-digit pincode, Place Order | Confirmation page shows `GR-` order ID and Cash on Delivery | Order ID `GR-...` and Cash on Delivery shown | PASS |
| TC08_logout | Auth | Logout redirects to login | Logged in | N/A | Click Logout in navbar | Redirects to `/login` | Redirected to `/login` | PASS |
