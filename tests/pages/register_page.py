from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class RegisterPage:
    def __init__(self, driver, base_url, timeout=10):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, timeout)

    def open(self):
        self.driver.get(f"{self.base_url}/register")
        self.wait.until(EC.visibility_of_element_located((By.ID, "register-form")))

    def register(self, name, email, mobile, password):
        self.wait.until(EC.visibility_of_element_located((By.ID, "name"))).send_keys(name)
        self.driver.find_element(By.ID, "email").send_keys(email)
        self.driver.find_element(By.ID, "mobile").send_keys(mobile)
        self.driver.find_element(By.ID, "password").send_keys(password)
        self.driver.find_element(By.ID, "register-btn").click()

    def get_errors_text(self):
        errors = self.wait.until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "field-error"))
        )
        return " ".join(e.text for e in errors)
