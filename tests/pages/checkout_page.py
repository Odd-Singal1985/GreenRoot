from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class CheckoutPage:
    def __init__(self, driver, base_url, timeout=10):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, timeout)

    def place_order(self, full_name, address, pincode):
        name_el = self.wait.until(EC.visibility_of_element_located((By.ID, "full_name")))
        name_el.clear()
        name_el.send_keys(full_name)

        addr_el = self.driver.find_element(By.ID, "address")
        addr_el.clear()
        addr_el.send_keys(address)

        pin_el = self.driver.find_element(By.ID, "pincode")
        pin_el.clear()
        pin_el.send_keys(pincode)

        self.driver.find_element(By.ID, "place-order-btn").click()

    def get_confirmation_details(self):
        order_id = self.wait.until(EC.visibility_of_element_located((By.ID, "order-id"))).text
        success_msg = self.driver.find_element(By.ID, "order-success-msg").text
        payment = self.driver.find_element(By.ID, "payment-method").text
        return order_id, success_msg, payment
