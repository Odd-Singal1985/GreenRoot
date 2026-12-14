import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class ProductsPage:
    def __init__(self, driver, base_url, timeout=10):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, timeout)

    def open(self):
        self.driver.get(f"{self.base_url}/products")
        self.wait.until(EC.visibility_of_element_located((By.ID, "hero-browse-btn")))

    def search(self, query):
        box = self.wait.until(EC.visibility_of_element_located((By.ID, "search-input")))
        box.clear()
        box.send_keys(query)
        self.driver.find_element(By.ID, "search-btn").click()
        time.sleep(1)

    def filter_category(self, category_name):
        mapping = {
            "All": "cat-all",
            "Indoor Plants": "cat-indoor",
            "Pots": "cat-pots",
            "Tools": "cat-tools",
        }
        btn = self.wait.until(EC.element_to_be_clickable((By.ID, mapping[category_name])))
        btn.click()
        time.sleep(1)

    def add_first_product_to_cart(self):
        btn = self.wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".add-to-cart-btn:not([disabled])"))
        )
        btn.click()
        time.sleep(1)
        self.wait.until(EC.visibility_of_element_located((By.ID, "toast")))

    def get_cart_count(self):
        el = self.wait.until(EC.visibility_of_element_located((By.ID, "cart-count")))
        return el.text.strip()

    def get_product_names(self):
        cards = self.driver.find_elements(By.CSS_SELECTOR, ".product-card")
        return [c.get_attribute("data-product-name") for c in cards]

    def logout(self):
        self.wait.until(EC.element_to_be_clickable((By.ID, "logout-link"))).click()
        time.sleep(1)
