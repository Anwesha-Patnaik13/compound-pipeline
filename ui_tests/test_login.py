from ui_tests.pages.login_page import LoginPage
from ui_tests.pages.products_page import ProductsPage


def test_locked_out_user_sees_error(driver):
    login_page = LoginPage(driver)
    login_page.open()
    login_page.login("locked_out_user", "secret_sauce")
    assert "locked out" in login_page.get_error_text()


def test_valid_user_sees_products(driver):
    login_page = LoginPage(driver)
    login_page.open()
    login_page.login("standard_user", "secret_sauce")

    products_page = ProductsPage(driver)
    assert products_page.get_title() == "Products"
    assert products_page.count_products() == 6