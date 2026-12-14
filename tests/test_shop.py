import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from tests.pages.cart_page import CartPage
from tests.pages.checkout_page import CheckoutPage
from tests.pages.products_page import ProductsPage
from tests.utils.data_reader import load_csv

shop_rows = {r["case_id"]: r for r in load_csv("shop_data.csv")}


@pytest.mark.parametrize(
    "case_id",
    ["TC03_search_existing"],
)
def test_search(logged_in_driver, config, request, case_id):
    row = shop_rows[case_id]
    # 1 create driver (via fixture)
    base_url = config["base_url"]
    timeout = config.get("wait_timeout", 10)

    # 2 open page
    page = ProductsPage(logged_in_driver, base_url, timeout)
    page.open()

    # 3 locate elements & 4 act
    page.search(row["query"])

    # 5 assert
    body_text = logged_in_driver.find_element(By.TAG_NAME, "main").text
    assert row["expected_text"] in body_text

    # 6 report
    request.node.test_meta = {
        "test_id": case_id,
        "description": "Search products",
        "input": row["query"],
        "expected": row["expected_text"],
        "actual": "Matched" if row["expected_text"] in body_text else "Not matched",
    }
    # 7 quit (via fixture)


def test_category_filter(logged_in_driver, config, request):
    row = shop_rows["TC04_category_pots"]
    # 1 create driver (via fixture)
    base_url = config["base_url"]
    timeout = config.get("wait_timeout", 10)

    # 2 open page
    page = ProductsPage(logged_in_driver, base_url, timeout)
    page.open()

    # 3 locate elements & 4 act
    page.filter_category(row["category"])

    # 5 assert
    names = page.get_product_names()
    assert row["expected_text"] in names

    # 6 report
    request.node.test_meta = {
        "test_id": "TC04_category_pots",
        "description": "Filter products by category",
        "input": row["category"],
        "expected": row["expected_text"],
        "actual": ", ".join(names),
    }
    # 7 quit (via fixture)


def test_add_to_cart(logged_in_driver, config, request):
    row = shop_rows["TC05_add_to_cart"]
    # 1 create driver (via fixture)
    base_url = config["base_url"]
    timeout = config.get("wait_timeout", 10)

    # 2 open page
    page = ProductsPage(logged_in_driver, base_url, timeout)
    page.open()

    # 3 locate elements & 4 act
    page.add_first_product_to_cart()

    # 5 assert
    count = page.get_cart_count()
    assert count == row["expected_text"]

    # 6 report
    request.node.test_meta = {
        "test_id": "TC05_add_to_cart",
        "description": "Add product to cart",
        "input": "First product",
        "expected": row["expected_text"],
        "actual": count,
    }
    # 7 quit (via fixture)


def test_update_and_remove_cart(logged_in_driver, config, request):
    row = shop_rows["TC06_update_remove"]
    # 1 create driver (via fixture)
    base_url = config["base_url"]
    timeout = config.get("wait_timeout", 10)

    # 2 open page
    products = ProductsPage(logged_in_driver, base_url, timeout)
    products.open()
    products.add_first_product_to_cart()

    cart = CartPage(logged_in_driver, base_url, timeout)
    cart.open()

    # 3 locate elements & 4 act
    before_total = cart.get_total_text()
    cart.increase_first_item()
    WebDriverWait(logged_in_driver, timeout).until(
        lambda d: cart.get_total_text() != before_total
    )
    after_inc_total = cart.get_total_text()
    cart.remove_first_item()

    # 5 assert
    WebDriverWait(logged_in_driver, timeout).until(
        EC.visibility_of_element_located((By.ID, "empty-cart"))
    )
    empty_text = logged_in_driver.find_element(By.ID, "empty-cart").text
    assert row["expected_text"] in empty_text
    assert before_total != after_inc_total

    # 6 report
    request.node.test_meta = {
        "test_id": "TC06_update_remove",
        "description": "Update quantity and remove item",
        "input": "inc then remove",
        "expected": row["expected_text"],
        "actual": f"{before_total} -> {after_inc_total} -> Empty",
    }
    # 7 quit (via fixture)


def test_checkout(logged_in_driver, config, request):
    row = shop_rows["TC07_checkout"]
    # 1 create driver (via fixture)
    base_url = config["base_url"]
    timeout = config.get("wait_timeout", 10)

    # 2 open page
    products = ProductsPage(logged_in_driver, base_url, timeout)
    products.open()
    products.add_first_product_to_cart()

    cart = CartPage(logged_in_driver, base_url, timeout)
    cart.open()
    cart.proceed_to_checkout()

    # 3 locate elements & 4 act
    checkout = CheckoutPage(logged_in_driver, base_url, timeout)
    checkout.place_order(row["full_name"], row["address"], row["pincode"])

    # 5 assert
    order_id, success_msg, payment = checkout.get_confirmation_details()
    assert order_id.startswith("GR-")
    assert "confirmed" in success_msg.lower()
    assert row["expected_text"] in payment

    # 6 report
    request.node.test_meta = {
        "test_id": "TC07_checkout",
        "description": "Checkout with valid details",
        "input": f"{row['full_name']}, {row['pincode']}",
        "expected": row["expected_text"],
        "actual": f"{order_id} ({payment})",
    }
    # 7 quit (via fixture)
