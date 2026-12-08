from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class ProductsPage:
    TITLE = (By.CSS_SELECTOR, '[data-test="title"]')
    INVENTORY_ITEMS = (By.CSS_SELECTOR, '[data-test="inventory-item"]')

    def __init__(self, driver):
        self.driver = driver

    def get_title(self):
        wait = WebDriverWait(self.driver, 10)
        title = wait.until(EC.visibility_of_element_located(self.TITLE))
        return title.text

    def count_products(self):
        return len(self.driver.find_elements(*self.INVENTORY_ITEMS))