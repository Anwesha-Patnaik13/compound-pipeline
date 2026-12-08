def test_open_page_and_check_title(driver):
    driver.get("https://www.saucedemo.com")
    assert "Swag Labs" in driver.title