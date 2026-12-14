import time
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from tests.pages.login_page import LoginPage
from tests.pages.products_page import ProductsPage
from tests.pages.register_page import RegisterPage
from tests.utils.data_reader import load_csv

register_rows = load_csv("register_data.csv")
login_rows = load_csv("login_data.csv")


@pytest.mark.parametrize("row", register_rows, ids=[r["case_id"] for r in register_rows])
def test_register(driver, config, request, row):
    # 1 create driver (via fixture)
    base_url = config["base_url"]
    timeout = config.get("wait_timeout", 10)
    email = row["email"].format(ts=int(time.time() * 1000))

    # 2 open page
    page = RegisterPage(driver, base_url, timeout)
    page.open()

    # 3 locate elements & 4 act
    page.register(row["name"], email, row["mobile"], row["password"])

    # 5 assert
    if row["expected_outcome"] == "success":
        WebDriverWait(driver, timeout).until(
            EC.visibility_of_element_located((By.ID, "hero-browse-btn"))
        )
        actual = driver.find_element(By.ID, "hero-browse-btn").text
        assert row["expected_text"] in actual
    else:
        actual = page.get_errors_text()
        assert row["expected_text"] in actual

    # 6 report
    request.node.test_meta = {
        "test_id": row["case_id"],
        "description": "User registration validation",
        "input": f"{email}, mobile={row['mobile']}",
        "expected": row["expected_text"],
        "actual": actual,
    }
    # 7 quit (via fixture)


@pytest.mark.parametrize("row", login_rows, ids=[r["case_id"] for r in login_rows])
def test_login(driver, config, request, row):
    # 1 create driver (via fixture)
    base_url = config["base_url"]
    timeout = config.get("wait_timeout", 10)

    # 2 open page
    page = LoginPage(driver, base_url, timeout)
    page.open()

    # 3 locate elements & 4 act
    page.login(row["email"], row["password"])

    # 5 assert
    if row["expected_outcome"] == "success":
        WebDriverWait(driver, timeout).until(
            EC.visibility_of_element_located((By.ID, "hero-browse-btn"))
        )
        actual = driver.find_element(By.ID, "hero-browse-btn").text
        assert row["expected_text"] in actual
    else:
        actual = page.get_error()
        assert row["expected_text"] in actual

    # 6 report
    request.node.test_meta = {
        "test_id": row["case_id"],
        "description": "User login",
        "input": f"email={row['email']}",
        "expected": row["expected_text"],
        "actual": actual,
    }
    # 7 quit (via fixture)


def test_logout(logged_in_driver, config, request):
    # 1 create driver (via fixture)
    base_url = config["base_url"]
    timeout = config.get("wait_timeout", 10)

    # 2 open page
    page = ProductsPage(logged_in_driver, base_url, timeout)
    page.open()

    # 3 locate elements & 4 act
    page.logout()

    # 5 assert
    WebDriverWait(logged_in_driver, timeout).until(
        EC.visibility_of_element_located((By.ID, "login-form"))
    )
    assert "/login" in logged_in_driver.current_url

    # 6 report
    request.node.test_meta = {
        "test_id": "TC08_logout",
        "description": "Logout redirects to login page",
        "input": "Click Logout",
        "expected": "/login",
        "actual": logged_in_driver.current_url,
    }
    # 7 quit (via fixture)
