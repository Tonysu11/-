import unittest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import platform
import json
import os
from dotenv import load_dotenv

# 載入環境變數
load_dotenv()

class TestPro360Login(unittest.TestCase):
    def setUp(self):
        # 設置Chrome選項
        chrome_options = Options()
        # chrome_options.add_argument('--headless')  # 無頭模式，如果需要可以取消註釋
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-web-security')  # 禁用同源策略
        chrome_options.add_argument('--allow-running-insecure-content')
        
        # 檢查是否為Apple Silicon
        is_arm = platform.processor() == 'arm'
        
        # 初始化WebDriver，針對M1/M2 Mac特別處理
        if is_arm:
            chrome_options.add_argument('--disable-gpu')
            chrome_options.binary_location = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.implicitly_wait(3)  # 縮短隱式等待時間
        
        # 從環境變數讀取配置
        self.base_url = os.getenv('BASE_URL', 'https://staging.pro360.com.tw')
        self.email = os.getenv('EMAIL')
        self.password = os.getenv('PASSWORD')
        
        # 檢查必要的環境變數是否存在
        if not self.email or not self.password:
            raise ValueError("請確保在 .env 文件中設置了 EMAIL 和 PASSWORD 環境變數")

    def wait_and_find_element(self, by, value, timeout=3):
        """等待並找到元素（縮短等待時間）"""
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.element_to_be_clickable((by, value))
            )
            return element
        except Exception as e:
            return None

    def test_login_with_credentials(self):
        """測試使用帳號密碼登入"""
        try:
            # 訪問登入頁面
            self.driver.get(f"{self.base_url}/login")
            print("成功訪問登入頁面")

            # 等待頁面加載完成（等待body元素可見）
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            # 打印當前頁面中所有的input元素
            inputs = self.driver.find_elements(By.TAG_NAME, "input")
            print("\n找到的input元素:")
            for input_elem in inputs:
                try:
                    print(f"Type: {input_elem.get_attribute('type')}, Name: {input_elem.get_attribute('name')}, ID: {input_elem.get_attribute('id')}")
                except:
                    pass

            # 打印當前頁面中所有的button元素
            buttons = self.driver.find_elements(By.TAG_NAME, "button")
            print("\n找到的button元素:")
            for button in buttons:
                try:
                    print(f"Text: {button.text}, Type: {button.get_attribute('type')}, Class: {button.get_attribute('class')}")
                except:
                    pass

            # 嘗試不同的選擇器來找到輸入框
            email_selectors = [
                "input[type='email']",
                "input[name='email']",
                "#email",
                "input[placeholder*='mail']",
                "input[placeholder*='郵件']"
            ]

            password_selectors = [
                "input[type='password']",
                "input[name='password']",
                "#password",
                "input[placeholder*='密碼']"
            ]

            # 尋找並填寫電子郵件（快速嘗試多個選擇器）
            email_input = None
            for selector in email_selectors:
                try:
                    email_input = WebDriverWait(self.driver, 2).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    print(f"找到電子郵件輸入框: {selector}")
                    break
                except:
                    continue

            if not email_input:
                raise Exception("無法找到電子郵件輸入框")

            email_input.clear()
            email_input.send_keys(self.email)
            print("已輸入電子郵件")

            # 尋找並填寫密碼（快速嘗試多個選擇器）
            password_input = None
            for selector in password_selectors:
                try:
                    password_input = WebDriverWait(self.driver, 2).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    print(f"找到密碼輸入框: {selector}")
                    break
                except:
                    continue

            if not password_input:
                raise Exception("無法找到密碼輸入框")

            password_input.clear()
            password_input.send_keys(self.password)
            print("已輸入密碼")

            # 快速找到登入按鈕（避免點到第三方登入）
            login_button = None
            
            # 定義第三方登入關鍵字（用於排除）
            third_party_keywords = ['facebook', 'google', 'line', 'apple', 'twitter', 'github', 'microsoft']
            
            def is_third_party_button(button):
                """檢查是否為第三方登入按鈕"""
                try:
                    button_text = (button.text or '').lower()
                    button_class = (button.get_attribute('class') or '').lower()
                    button_id = (button.get_attribute('id') or '').lower()
                    
                    # 檢查是否包含第三方關鍵字
                    for keyword in third_party_keywords:
                        if keyword in button_text or keyword in button_class or keyword in button_id:
                            return True
                    return False
                except:
                    return False
            
            # 方法1: 找到密碼輸入框所在的表單，然後找 submit 元素（button 或 input）
            try:
                form = password_input.find_element(By.XPATH, "./ancestor::form")
                # 先找 input[type='submit']
                submit_inputs = form.find_elements(By.CSS_SELECTOR, "input[type='submit']")
                print(f"在表單內找到 {len(submit_inputs)} 個 input[type='submit']")
                if submit_inputs:
                    login_button = submit_inputs[0]
                    print(f"找到登入按鈕: input[type='submit'] - value='{login_button.get_attribute('value')}'")
                else:
                    # 如果沒有 input，再找 button
                    submit_buttons = form.find_elements(By.CSS_SELECTOR, "button[type='submit']")
                    print(f"在表單內找到 {len(submit_buttons)} 個 button[type='submit']")
                    for btn in submit_buttons:
                        if not is_third_party_button(btn):
                            login_button = btn
                            print(f"找到登入按鈕: 表單內的 submit 按鈕 - {btn.text}")
                            break
            except Exception as e:
                print(f"方法1失敗: {e}")
            
            # 方法2: 在密碼輸入框的父容器內找按鈕（包括沒有文字的按鈕）
            if not login_button:
                try:
                    parent = password_input.find_element(By.XPATH, "./ancestor::div[contains(@class, 'form') or contains(@class, 'login')]")
                    buttons = parent.find_elements(By.TAG_NAME, "button")
                    print(f"在父容器內找到 {len(buttons)} 個按鈕")
                    for button in buttons:
                        if not is_third_party_button(button) and button.is_displayed() and button.is_enabled():
                            button_text = button.text.strip()
                            aria_label = button.get_attribute('aria-label') or ''
                            title = button.get_attribute('title') or ''
                            print(f"  檢查按鈕: text='{button_text}', aria-label='{aria_label}', title='{title}'")
                            
                            # 檢查文字、aria-label 或 title 是否包含「登入」
                            if ("登入" in button_text or "login" in button_text.lower() or
                                "登入" in aria_label or "login" in aria_label.lower() or
                                "登入" in title or "login" in title.lower() or
                                (not button_text and not aria_label and not title)):  # 或者是空按鈕（可能是圖標按鈕）
                                login_button = button
                                print(f"找到登入按鈕: 表單容器內的按鈕")
                                break
                except Exception as e:
                    print(f"方法2失敗: {e}")
            
            # 方法3: 抓所有按鈕並篩選（排除第三方登入）
            if not login_button:
                buttons = self.driver.find_elements(By.TAG_NAME, "button")
                print(f"全域找到 {len(buttons)} 個按鈕，開始篩選...")
                for button in buttons:
                    try:
                        button_text = button.text.strip()
                        is_third_party = is_third_party_button(button)
                        print(f"  按鈕: '{button_text}' - 第三方: {is_third_party}")
                        if button_text and ("登入" in button_text or "login" in button_text.lower()) and \
                           not is_third_party:
                            login_button = button
                            print(f"找到登入按鈕: {button_text}")
                            break
                    except:
                        continue

            if not login_button:
                print("所有方法都無法找到登入按鈕，嘗試用 JavaScript 在表單內找...")
                # 最後手段: 用 JavaScript 在密碼框的表單或父容器內找第一個非第三方的按鈕
                try:
                    login_button = self.driver.execute_script("""
                        var passwordInput = arguments[0];
                        var thirdPartyKeywords = arguments[1];
                        
                        // 找到表單或父容器
                        var parent = passwordInput.closest('form') || passwordInput.closest('div');
                        var buttons = parent.querySelectorAll('button');
                        
                        // 檢查按鈕是否為第三方登入
                        function isThirdParty(btn) {
                            var text = (btn.textContent || '').toLowerCase();
                            var className = (btn.className || '').toLowerCase();
                            var id = (btn.id || '').toLowerCase();
                            
                            for (var i = 0; i < thirdPartyKeywords.length; i++) {
                                var keyword = thirdPartyKeywords[i];
                                if (text.indexOf(keyword) !== -1 || 
                                    className.indexOf(keyword) !== -1 || 
                                    id.indexOf(keyword) !== -1) {
                                    return true;
                                }
                            }
                            return false;
                        }
                        
                        // 找第一個可見且非第三方的按鈕
                        for (var i = 0; i < buttons.length; i++) {
                            if (buttons[i].offsetParent !== null && !isThirdParty(buttons[i])) {
                                return buttons[i];
                            }
                        }
                        return null;
                    """, password_input, third_party_keywords)
                    
                    if login_button:
                        print(f"通過 JavaScript 找到按鈕: {login_button.text}")
                except Exception as e:
                    print(f"JavaScript 方法失敗: {e}")
            
            if not login_button:
                print("嘗試最終方案：用 JavaScript 直接提交表單或點擊密碼框後的按鈕...")
                try:
                    # 嘗試直接提交表單
                    self.driver.execute_script("""
                        var passwordInput = arguments[0];
                        var form = passwordInput.closest('form');
                        if (form) {
                            form.submit();
                            return true;
                        }
                        return false;
                    """, password_input)
                    print("已通過 JavaScript 提交表單")
                    # 不設置 login_button，直接跳過點擊步驟
                except Exception as e:
                    print(f"提交表單失敗: {e}")
                    raise Exception("無法找到登入按鈕，請檢查上方的按鈕列表")
            
            # 只有找到按鈕才點擊
            if login_button:
                # 立即點擊登入按鈕
                login_button.click()
                print("已點擊登入按鈕")
            else:
                print("未找到按鈕，但已嘗試提交表單")

            # 等待登入完成並跳轉（使用智能等待，最多等待10秒）
            try:
                WebDriverWait(self.driver, 10).until(
                    lambda driver: "/login" not in driver.current_url
                )
                print("登入成功，已跳轉")
            except:
                print("等待跳轉超時，檢查是否仍在登入頁面")

            # 打印當前URL，用於確認登入狀態
            print(f"當前URL: {self.driver.current_url}")

            # 如果還在登入頁面，則登入失敗
            if "/login" in self.driver.current_url:
                # 獲取錯誤信息（如果有的話）
                try:
                    error_message = self.driver.find_element(By.CSS_SELECTOR, ".error-message").text
                    raise Exception(f"登入失敗：{error_message}")
                except:
                    raise Exception("登入失敗：未知原因")

            # 嘗試訪問個人資料頁面
            self.driver.get(f"{self.base_url}/dashboard")
            print("正在訪問個人資料頁面")
            
            # 等待頁面加載完成（等待body元素可見）
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            # 再次確認URL，確保沒有被重定向到登入頁面
            if "/login" in self.driver.current_url:
                raise Exception("訪問個人資料頁面失敗：被重定向到登入頁面")

            # 打印頁面標題
            print(f"頁面標題: {self.driver.title}")

            # 獲取並打印localStorage中的token（如果有的話）
            storage = self.driver.execute_script("""
            let items = {};
            for (let i = 0; i < localStorage.length; i++) {
                const key = localStorage.key(i);
                items[key] = localStorage.getItem(key);
            }
            return items;
            """)
            print("localStorage內容:", json.dumps(storage, indent=2))

            print("測試完成")
            
            # 等待一段時間再關閉瀏覽器，讓你可以看到登入後的畫面
            print("\n等待 5 秒後關閉瀏覽器...")
            time.sleep(5)

        except Exception as e:
            print(f"\n{'='*60}")
            print(f"測試過程中發生錯誤: {str(e)}")
            print(f"錯誤類型: {type(e).__name__}")
            print(f"{'='*60}")
            
            # 打印當前 URL
            try:
                print(f"當前 URL: {self.driver.current_url}")
            except:
                pass
            
            # 嘗試截圖
            try:
                screenshot_path = "error_screenshot.png"
                self.driver.save_screenshot(screenshot_path)
                print(f"已保存錯誤截圖: {screenshot_path}")
            except Exception as screenshot_error:
                print(f"無法保存截圖: {screenshot_error}")
            
            # 打印完整的錯誤堆疊
            import traceback
            print("\n完整錯誤堆疊:")
            traceback.print_exc()
            
            # 如果發生錯誤，打印頁面源代碼以幫助調試
            try:
                print("\n頁面源代碼 (前2000字元):")
                print(self.driver.page_source[:2000])
            except:
                print("無法獲取頁面源代碼")
            
            raise

    def test_login_with_invalid_email(self):
        """測試使用錯誤的郵件地址登入"""
        try:
            # 訪問登入頁面
            self.driver.get(f"{self.base_url}/login")
            print("\n開始測試：錯誤郵件登入")
            print("成功訪問登入頁面")

            # 等待頁面加載完成
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            # 找到電子郵件輸入框
            email_input = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='email']"))
            )
            print("找到電子郵件輸入框")

            # 找到密碼輸入框
            password_input = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='password']"))
            )
            print("找到密碼輸入框")

            # 輸入錯誤的郵件地址和正確的密碼
            wrong_email = "wrong_email@example.com"
            email_input.clear()
            email_input.send_keys(wrong_email)
            print(f"已輸入錯誤的電子郵件: {wrong_email}")

            password_input.clear()
            password_input.send_keys(self.password)
            print("已輸入密碼")

            # 找到登入按鈕
            form = password_input.find_element(By.XPATH, "./ancestor::form")
            login_button = form.find_element(By.CSS_SELECTOR, "input[type='submit']")
            print("找到登入按鈕")

            # 點擊登入
            login_button.click()
            print("已點擊登入按鈕")

            # 等待一下讓錯誤訊息顯示
            time.sleep(2)

            # 驗證：應該還在登入頁面
            current_url = self.driver.current_url
            print(f"當前 URL: {current_url}")
            
            if "/login" in current_url:
                print("✓ 驗證通過：使用錯誤郵件無法登入，仍在登入頁面")
                
                # 嘗試找到錯誤訊息
                try:
                    # 常見的錯誤訊息選擇器
                    error_selectors = [
                        ".error-message",
                        ".alert-danger",
                        ".error",
                        "[class*='error']",
                        ".text-danger"
                    ]
                    
                    error_message = None
                    for selector in error_selectors:
                        try:
                            error_element = self.driver.find_element(By.CSS_SELECTOR, selector)
                            if error_element.is_displayed():
                                error_message = error_element.text
                                print(f"✓ 找到錯誤訊息: {error_message}")
                                break
                        except:
                            continue
                    
                    if not error_message:
                        print("⚠ 未找到明確的錯誤訊息（可能是設計問題）")
                        
                except Exception as e:
                    print(f"⚠ 無法獲取錯誤訊息: {e}")
                
                # 測試通過
                print("\n測試結果：通過 ✓")
                print("系統正確阻止了使用錯誤郵件的登入嘗試")
                
            else:
                # 如果跳轉了，表示測試失敗（安全性問題）
                print("✗ 測試失敗：使用錯誤郵件竟然可以登入！")
                raise Exception("安全性問題：錯誤的郵件地址不應該能登入")

            # 等待一段時間讓你看到結果
            print("\n等待 3 秒後關閉瀏覽器...")
            time.sleep(3)

        except Exception as e:
            print(f"\n測試過程中發生錯誤: {str(e)}")
            
            # 截圖
            try:
                screenshot_path = "error_invalid_email_screenshot.png"
                self.driver.save_screenshot(screenshot_path)
                print(f"已保存截圖: {screenshot_path}")
            except:
                pass
            
            raise

    def tearDown(self):
        # 關閉瀏覽器
        try:
            if self.driver:
                self.driver.quit()
                print("瀏覽器已關閉")
        except Exception as e:
            print(f"關閉瀏覽器時發生錯誤: {e}")

if __name__ == "__main__":
    unittest.main() 
 