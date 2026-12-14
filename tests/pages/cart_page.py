
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class CartPage:
    def __init__(self, driver, base_url, timeout=10):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, timeout)

    def open(self):
        self.driver.get(f"{self.base_url}/cart")
        self.wait.until(
            EC.visibility_of_element_located((By.TAG_NAME, "h1"))
        )

    def is_empty(self):
        return len(
            self.driver.find_elements(By.ID, "empty-cart")
        ) > 0

    def increase_first_item(self):
        btn = self.wait.until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, "[id^='inc-']")
            )
        )
        btn.click()

    def remove_first_item(self):
        buttons = self.driver.find_elements(
            By.CSS_SELECTOR, "[id^='remove-']"
        )

        if not buttons:
            return False

        self.wait.until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, "[id^='remove-']")
            )
        ).click()

        return True

    def clear_cart(self):
        self.open()

        while not self.is_empty():
            if not self.remove_first_item():
                break

            self.wait.until(
                lambda driver: self.is_empty()
                or len(driver.find_elements(
                    By.CSS_SELECTOR, "[id^='remove-']"
                )) > 0
            )

    def get_total_text(self):
        return self.wait.until(
            EC.visibility_of_element_located((By.ID, "cart-total"))
        ).text

    def proceed_to_checkout(self):
        self.wait.until(
            EC.element_to_be_clickable((By.ID, "checkout-btn"))
        ).click()
