from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class LoginPage:
    def __init__(self, driver, base_url, timeout=10):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, timeout)

    def open(self):
        self.driver.get(f"{self.base_url}/login")
        self.wait.until(EC.visibility_of_element_located((By.ID, "login-form")))

    def login(self, email, password):
        email_el = self.wait.until(EC.visibility_of_element_located((By.ID, "email")))
        pass_el = self.driver.find_element(By.ID, "password")
        btn = self.driver.find_element(By.ID, "login-btn")
        email_el.clear()
        email_el.send_keys(email)
        pass_el.clear()
        pass_el.send_keys(password)
        btn.click()

    def get_error(self):
        el = self.wait.until(EC.visibility_of_element_located((By.ID, "login-error")))
        return el.text
