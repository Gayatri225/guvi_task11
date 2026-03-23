
import os
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


LOGIN_URL = "https://www.guvi.in/sign-in/"


class TestGuviLogin:
    """
    Test suite for GUVI login page using Selenium and Pytest.
    """

    def open_login_page(self, driver):
        driver.get(LOGIN_URL)
        WebDriverWait(driver, 15).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )

    def get_email_or_username_field(self, driver):
        return WebDriverWait(driver, 20).until(
            EC.visibility_of_element_located(
                (
                    By.XPATH,
                    "//input[@type='email']"
                    " | //input[contains(@placeholder,'Email')]"
                    " | //input[contains(@placeholder,'email')]"
                    " | //input[contains(@placeholder,'Username')]"
                    " | //input[contains(@name,'email')]"
                    " | //input[contains(@name,'username')]"
                )
            )
        )

    def get_password_field(self, driver):
        return WebDriverWait(driver, 20).until(
            EC.visibility_of_element_located(
                (
                    By.XPATH,
                    "//input[@type='password']"
                    " | //input[contains(@placeholder,'Password')]"
                    " | //input[contains(@name,'password')]"
                )
            )
        )

    def get_submit_button(self, driver):
        return WebDriverWait(driver, 20).until(
            EC.presence_of_element_located(
                (
                    By.XPATH,
                    "//button[contains(.,'Login')]"
                    " | //button[contains(.,'Sign In')]"
                    " | //input[@type='submit']"
                )
            )
        )

    def click_submit_button(self, driver):
        """
        Scroll to the submit button and click using JavaScript
        to avoid normal click flakiness.
        """
        submit_button = self.get_submit_button(driver)
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", submit_button)
        driver.execute_script("arguments[0].click();", submit_button)

    def wait_for_login_result(self, driver, timeout=15):
        """
        Wait until either:
        1) URL changes away from sign-in page, or
        2) user stays on sign-in page and an error/validation message appears.
        """
        possible_error_xpath = (
            "//*[contains(text(),'Invalid')]"
            " | //*[contains(text(),'incorrect')]"
            " | //*[contains(text(),'required')]"
            " | //*[contains(text(),'Please enter')]"
            " | //*[contains(text(),'Enter valid')]"
            " | //*[contains(text(),'Password')]"
            " | //*[contains(text(),'Username')]"
            " | //*[contains(text(),'Email')]"
        )

        WebDriverWait(driver, timeout).until(
            lambda d: (
                d.current_url != LOGIN_URL
                or len(d.find_elements(By.XPATH, possible_error_xpath)) > 0
            )
        )

    def test_validate_login_button_url(self, driver):
        self.open_login_page(driver)
        assert "https://www.guvi.in/sign-in/" in driver.current_url, (
            f"Expected login URL not opened. Current URL: {driver.current_url}"
        )

    def test_validate_username_and_password_visible_enabled(self, driver):
        self.open_login_page(driver)

        username = self.get_email_or_username_field(driver)
        password = self.get_password_field(driver)

        assert username.is_displayed(), "Username/Email field is not visible."
        assert username.is_enabled(), "Username/Email field is not enabled."
        assert password.is_displayed(), "Password field is not visible."
        assert password.is_enabled(), "Password field is not enabled."

    def test_validate_submit_button_is_working_with_valid_credentials(self, driver):
        username_value = os.getenv("GUVI_EMAIL") or os.getenv("GUVI_USERNAME")
        password_value = os.getenv("GUVI_PASSWORD")

        if not username_value or not password_value:
            pytest.skip("Valid GUVI credentials are not provided in environment variables.")

        self.open_login_page(driver)

        username = self.get_email_or_username_field(driver)
        password = self.get_password_field(driver)

        username.clear()
        username.send_keys(username_value)

        password.clear()
        password.send_keys(password_value)

        # Try Enter first, then button click if needed
        password.send_keys(Keys.ENTER)

        try:
            WebDriverWait(driver, 10).until(lambda d: d.current_url != LOGIN_URL)
        except Exception:
            self.click_submit_button(driver)
            WebDriverWait(driver, 15).until(lambda d: d.current_url != LOGIN_URL)

        assert driver.current_url != LOGIN_URL, "Login may have failed."

    def test_login_with_invalid_username_and_invalid_password(self, driver):
        self.open_login_page(driver)

        username = self.get_email_or_username_field(driver)
        password = self.get_password_field(driver)

        username.clear()
        username.send_keys("invaliduser123@gmail.com")

        password.clear()
        password.send_keys("WrongPassword123")
        password.send_keys(Keys.ENTER)

        try:
            self.wait_for_login_result(driver, timeout=10)
        except Exception:
            self.click_submit_button(driver)
            self.wait_for_login_result(driver, timeout=10)

        assert "sign-in" in driver.current_url, (
            "Unexpected navigation happened for invalid credentials."
        )

    def test_login_with_empty_username_and_password(self, driver):
        self.open_login_page(driver)

        # Click submit directly for empty form validation
        try:
            self.click_submit_button(driver)
        except Exception:
            pass

        # Pass condition: still on login page
        WebDriverWait(driver, 10).until(lambda d: "sign-in" in d.current_url)

        assert "sign-in" in driver.current_url, (
            "Login unexpectedly proceeded with empty fields."
        )