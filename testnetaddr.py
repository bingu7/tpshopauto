from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import Select


import time
import os

class SauceDemoTest:
    def __init__(self):
        print("初始化浏览器驱动...")
        try:
            # 设置浏览器驱动

            self.driver = webdriver.Edge()
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

            # 增加等待时间
            self.wait = WebDriverWait(self.driver, 15)
            self.actions = ActionChains(self.driver)
            print("浏览器驱动初始化成功!")
        except Exception as e:
            print(f"浏览器驱动初始化失败: {e}")
            raise

    def setup(self):
        """测试前置条件"""
        print("启动浏览器...")
        try:
            self.driver.maximize_window()
            self.driver.get("https://www.saucedemo.com/")
            print("浏览器启动成功!")
        except Exception as e:
            print(f"浏览器启动失败: {e}")
            raise

    def teardown(self):
        """测试后置处理"""
        print("测试完成，关闭浏览器...")
        try:
            self.driver.quit()
        except:
            pass  # 如果已经关闭，忽略错误

    def test_login(self):
        """测试登录功能"""
        print("测试登录功能...")

        try:
            # 查找元素 - 通过ID定位
            username_field = self.driver.find_element(By.ID, "user-name")
            password_field = self.driver.find_element(By.ID, "password")
            login_button = self.driver.find_element(By.ID, "login-button")

            # 键盘操作 - 输入用户名和密码
            username_field.send_keys("standard_user")
            password_field.send_keys("secret_sauce")

            # 点击登录按钮
            login_button.click()

            # 等待页面加载完成
            self.wait.until(EC.presence_of_element_located((By.CLASS_NAME, "inventory_list")))

            # 验证登录成功
            assert "inventory" in self.driver.current_url
            print("✅ 登录成功!")
            return True

        except Exception as e:
            print(f"❌ 登录测试失败: {e}")
            return False

    def test_sort_products(self):
        """测试产品排序功能"""
        print("测试产品排序功能...")

        try:
            # 下拉菜单处理
            sort_dropdown = Select(self.driver.find_element(By.CLASS_NAME, "product_sort_container"))

            # 按价格从低到高排序
            sort_dropdown.select_by_value("lohi")

            # 等待排序完成
            time.sleep(2)

            # 验证排序结果
            prices = self.driver.find_elements(By.CLASS_NAME, "inventory_item_price")
            price_values = [float(price.text.replace('$', '')) for price in prices]

            # 检查价格是否按升序排列
            assert price_values == sorted(price_values), "价格排序不正确"
            print("✅ 产品排序测试通过!")
            return True

        except Exception as e:
            print(f"❌ 产品排序测试失败: {e}")
            return False

    def test_add_to_cart(self):
        """测试添加商品到购物车"""
        print("测试添加商品到购物车...")

        try:
            # 查找多个元素
            add_to_cart_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Add to cart')]")

            # 添加前两个商品到购物车
            add_to_cart_buttons[0].click()
            add_to_cart_buttons[1].click()

            # 等待购物车更新
            time.sleep(1)

            # 验证购物车数量
            cart_badge = self.driver.find_element(By.CLASS_NAME, "shopping_cart_badge")
            assert cart_badge.text == "2", "购物车商品数量不正确"
            print("✅ 添加商品到购物车测试通过!")
            return True

        except Exception as e:
            print(f"❌ 添加商品到购物车测试失败: {e}")
            return False

    def test_mouse_operations(self):
        """测试鼠标操作 - 修复版本"""
        print("测试鼠标操作...")

        try:
            # 鼠标点击菜单按钮
            menu_button = self.driver.find_element(By.ID, "react-burger-menu-btn")
            menu_button.click()

            # 等待菜单展开
            self.wait.until(EC.visibility_of_element_located((By.ID, "inventory_sidebar_link")))

            # 测试关闭菜单，而不是跳转到外部网站
            close_button = self.driver.find_element(By.ID, "react-burger-cross-btn")
            close_button.click()

            # 等待菜单关闭
            self.wait.until(EC.invisibility_of_element_located((By.ID, "inventory_sidebar_link")))

            print("✅ 鼠标操作测试通过!")
            return True

        except Exception as e:
            print(f"❌ 鼠标操作测试失败: {e}")
            return False

    def test_checkout_process(self):
        """测试结账流程"""
        print("测试结账流程...")

        try:
            # 进入购物车
            cart_icon = self.driver.find_element(By.CLASS_NAME, "shopping_cart_link")
            cart_icon.click()

            # 等待购物车页面加载
            self.wait.until(EC.presence_of_element_located((By.ID, "checkout")))

            # 点击结账按钮
            checkout_button = self.driver.find_element(By.ID, "checkout")
            checkout_button.click()

            # 等待结账信息页面加载
            self.wait.until(EC.presence_of_element_located((By.ID, "first-name")))

            # 填写结账信息
            first_name = self.driver.find_element(By.ID, "first-name")
            last_name = self.driver.find_element(By.ID, "last-name")
            postal_code = self.driver.find_element(By.ID, "postal-code")

            # 键盘操作 - 清空并输入文本
            first_name.clear()
            first_name.send_keys("Test")
            last_name.clear()
            last_name.send_keys("User")
            postal_code.clear()
            postal_code.send_keys("12345")

            # 继续结账
            continue_button = self.driver.find_element(By.ID, "continue")
            continue_button.click()

            # 等待订单概览页面加载
            self.wait.until(EC.presence_of_element_located((By.ID, "finish")))

            # 完成订单
            finish_button = self.driver.find_element(By.ID, "finish")
            finish_button.click()

            # 验证订单完成
            complete_message = self.wait.until(EC.presence_of_element_located((By.CLASS_NAME, "complete-header")))
            assert "Thank you for your order!" in complete_message.text
            print("✅ 结账流程测试通过!")
            return True

        except Exception as e:
            print(f"❌ 结账流程测试失败: {e}")
            return False

    def test_screenshot(self):
        """测试截图功能"""
        print("测试截图功能...")

        try:
            # 截图
            screenshot_dir = "screenshots"
            if not os.path.exists(screenshot_dir):
                os.makedirs(screenshot_dir)

            screenshot_path = os.path.join(screenshot_dir, "test_complete.png")
            self.driver.save_screenshot(screenshot_path)
            print(f"✅ 截图已保存到: {screenshot_path}")
            return True

        except Exception as e:
            print(f"❌ 截图测试失败: {e}")
            return False

    def run_all_tests(self):
        """运行所有测试"""
        test_results = []

        try:
            self.setup()

            # 运行各个测试并收集结果
            test_results.append(self.test_login())

            # 如果登录成功，继续其他测试
            if test_results[0]:
                test_results.append(self.test_sort_products())
                test_results.append(self.test_add_to_cart())
                test_results.append(self.test_mouse_operations())
                test_results.append(self.test_checkout_process())
                test_results.append(self.test_screenshot())

            # 统计测试结果
            passed_tests = sum(test_results)
            total_tests = len(test_results)

            print("\n" + "=" * 50)
            print(f"测试完成! 通过: {passed_tests}/{total_tests}")

            if all(test_results):
                print("🎉 所有测试通过!")
            else:
                print("❌ 部分测试失败")

        except Exception as e:
            print(f"💥 测试执行过程中发生错误: {str(e)}")
            # 出错时截图
            try:
                self.driver.save_screenshot("error_screenshot.png")
                print("📸 错误截图已保存")
            except:
                print("⚠️ 无法保存错误截图")
        finally:
            self.teardown()


# 运行测试
if __name__ == "__main__":
    print("开始执行Selenium自动化测试...")
    test_suite = SauceDemoTest()
    test_suite.run_all_tests()