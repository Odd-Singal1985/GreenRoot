import csv
import sys
import threading
from datetime import datetime
from pathlib import Path
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from werkzeug.serving import make_server

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app import create_app
from tests.pages.cart_page import CartPage
from tests.pages.login_page import LoginPage
from tests.utils.data_reader import load_config

REPORTS_DIR = ROOT_DIR / "reports"
SCREENSHOTS_DIR = REPORTS_DIR / "screenshots"
TEST_DB_PATH = ROOT_DIR / "test_greenroot.db"

test_results = []


@pytest.fixture(scope="session")
def config():
    return load_config()


@pytest.fixture(scope="session", autouse=True)
def flask_server(config):
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()

    app = create_app(db_path=TEST_DB_PATH)
    server = make_server("127.0.0.1", 5055, app)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield
    server.shutdown()
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()


@pytest.fixture
def driver(config):
    # 1 create driver
    options = Options()
    if config.get("headless", True):
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1280,900")
    options.add_experimental_option(
        "prefs",
        {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
        },
    )
    drv = webdriver.Chrome(options=options)
    yield drv
    # 7 quit
    drv.quit()


@pytest.fixture
def logged_in_driver(driver, config):
    base_url = config["base_url"]
    timeout = config.get("wait_timeout", 10)
    user = config["valid_user"]

    login_page = LoginPage(driver, base_url, timeout)
    login_page.open()
    login_page.login(user["email"], user["password"])

    cart_page = CartPage(driver, base_url, timeout)
    cart_page.clear_cart()
    return driver


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()

    if rep.when == "call":
        status = "PASS" if rep.passed else "FAIL"
        meta = getattr(item, "test_meta", {})
        test_results.append(
            {
                "Test ID": meta.get("test_id", item.name),
                "Description": meta.get("description", item.name),
                "Input": meta.get("input", ""),
                "Expected": meta.get("expected", ""),
                "Actual": meta.get("actual", "Passed" if rep.passed else str(rep.longrepr)),
                "Status": status,
                "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
        )

        if rep.failed:
            drv = item.funcargs.get("driver") or item.funcargs.get("logged_in_driver")
            if drv:
                SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
                safe_name = item.name.replace("[", "_").replace("]", "")
                shot_path = SCREENSHOTS_DIR / f"{safe_name}.png"
                drv.save_screenshot(str(shot_path))
                pytest_html = item.config.pluginmanager.getplugin("html")
                if pytest_html:
                    extra = getattr(rep, "extra", [])
                    rel_path = f"screenshots/{safe_name}.png"
                    extra.append(pytest_html.extras.image(rel_path))
                    rep.extra = extra


def pytest_sessionfinish(session, exitstatus):
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = REPORTS_DIR / "test_results.csv"
    fieldnames = [
        "Test ID",
        "Description",
        "Input",
        "Expected",
        "Actual",
        "Status",
        "Timestamp",
    ]
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(test_results)

    passed = sum(1 for r in test_results if r["Status"] == "PASS")
    failed = sum(1 for r in test_results if r["Status"] == "FAIL")
    print(f"\n--- GreenRoot Test Summary: {passed} PASSED, {failed} FAILED (Total {len(test_results)}) ---")
