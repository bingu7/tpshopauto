import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
import allure


# ====== Fixtures ======
@pytest.fixture(scope="class")
def driver_setup():
    """通用浏览器驱动（每个 class 用一次）"""
    options = webdriver.EdgeOptions()
    options.add_argument("--start-maximized")
    driver = webdriver.Edge(options=options)
    wait = WebDriverWait(driver, 10)
    yield driver, wait
    driver.quit()


@pytest.fixture(scope="class")
def logged_in_driver(driver_setup):
    """
    专用于业务流程：确保 standard_user 成功登录
    如果登录失败，整个 TestBusiness 类会被跳过（但 pytest 会报错，所以我们要保证它成功）
    """
    driver, wait = driver_setup
    with allure.step("【前置】使用 standard_user 登录"):
        driver.get("https://www.saucedemo.com/")
        driver.find_element(By.ID, "user-name").send_keys("standard_user")
        driver.find_element(By.ID, "password").send_keys("secret_sauce")
        driver.find_element(By.ID, "login-button").click()
        wait.until(EC.url_contains("inventory.html"))
    return driver, wait


# ====== 测试类 1：登录功能（含失败场景）======
@allure.feature("登录验证")
class TestLogin:
    @pytest.mark.parametrize(
        "username, password, expect_success",
        [
            ("standard_user", "secret_sauce", True),
            ("locked_out_user", "secret_sauce", False),
            ("invalid", "wrong", False),
        ],
        ids=["标准用户", "锁定用户", "无效凭据"]
    )
    def test_login_scenarios(self, driver_setup, username, password, expect_success):
        driver, wait = driver_setup
        with allure.step(f"尝试登录：{username}"):
            driver.get("https://www.saucedemo.com/")
            driver.find_element(By.ID, "user-name").clear()
            driver.find_element(By.ID, "user-name").send_keys(username)
            driver.find_element(By.ID, "password").clear()
            driver.find_element(By.ID, "password").send_keys(password)
            driver.find_element(By.ID, "login-button").click()

        if expect_success:
            wait.until(EC.url_contains("inventory.html"))
            assert "inventory.html" in driver.current_url
        else:
            error = driver.find_element(By.CSS_SELECTOR, "[data-test='error']").text
            assert "Epic sadface" in error


# ====== 测试类 2：业务流程（仅在登录成功后执行，含截图）======
@allure.feature("SauceDemo 业务流程")
@pytest.mark.usefixtures("logged_in_driver")  # 依赖成功登录
class TestBusiness:

    def test_sort_products(self, logged_in_driver):
        driver, wait = logged_in_driver
        with allure.step("按价格从低到高排序"):
            select = Select(driver.find_element(By.CLASS_NAME, "product_sort_container"))
            select.select_by_value("lohi")

    def test_add_to_cart(self, logged_in_driver):
        driver, wait = logged_in_driver
        with allure.step("添加前两个商品到购物车"):
            buttons = driver.find_elements(By.XPATH, "//button[text()='Add to cart']")
            assert len(buttons) >= 2
            buttons[0].click()
            buttons[1].click()

    def test_open_and_close_menu(self, logged_in_driver):
        driver, wait = logged_in_driver
        with allure.step("打开菜单"):
            driver.find_element(By.ID, "react-burger-menu-btn").click()
        with allure.step("关闭菜单"):
            wait.until(EC.element_to_be_clickable((By.ID, "react-burger-cross-btn"))).click()

    def test_checkout_flow(self, logged_in_driver):
        driver, wait = logged_in_driver
        with allure.step("进入购物车并结账"):
            driver.find_element(By.CLASS_NAME, "shopping_cart_link").click()
            driver.find_element(By.ID, "checkout").click()

            # 填写信息
            driver.find_element(By.ID, "first-name").send_keys("Test")
            driver.find_element(By.ID, "last-name").send_keys("User")
            driver.find_element(By.ID, "postal-code").send_keys("10001")
            driver.find_element(By.ID, "continue").click()

            # 完成订单
            driver.find_element(By.ID, "finish").click()

        success_text = driver.find_element(By.CLASS_NAME, "complete-header").text
        assert "Thank you" in success_text

    def test_take_screenshot(self, logged_in_driver):
        driver, _ = logged_in_driver
        with allure.step("保存并附加页面截图到 Allure 报告"):
            screenshot = driver.get_screenshot_as_png()
            allure.attach(screenshot, name="final_page_screenshot", attachment_type=allure.attachment_type.PNG)