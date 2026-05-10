import pytest
from playwright.sync_api import sync_playwright, Page

BASE_URL = "https://opensource-demo.orangehrmlive.com/web/index.php/auth/login"
DASHBOARD_URL = "dashboard"

# -------------------------------------------------------
# FIXTURES
# -------------------------------------------------------

@pytest.fixture(scope="function")
def page():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        yield page
        context.close()
        browser.close()

# -------------------------------------------------------
# HELPER FUNCTIONS
# -------------------------------------------------------

def go_to_login(page: Page):
    page.goto(BASE_URL)
    page.wait_for_load_state("networkidle")

def get_alert_error(page: Page):
    try:
        return page.locator(".oxd-alert-content-text").inner_text(timeout=5000).strip()
    except:
        return None

def get_field_errors(page: Page):
    try:
        return page.locator(".oxd-input-field-error-message").all_inner_texts()
    except:
        return []

def fill_and_submit(page: Page, username: str = "", password: str = ""):
    go_to_login(page)
    if username:
        page.fill("input[name='username']", username)
    if password:
        page.fill("input[name='password']", password)
    page.click("button[type='submit']")
    page.wait_for_timeout(2000)

def is_on_dashboard(page: Page):
    return DASHBOARD_URL in page.url

# -------------------------------------------------------
# POSITIVE TEST CASES
# -------------------------------------------------------

class TestLoginPositive:

    # TC-P01: Valid username and password
    def test_valid_login(self, page):
        fill_and_submit(page, "Admin", "admin123")
        page.screenshot(path="screenshots/tcp01_valid_login.png")
        assert is_on_dashboard(page), f"Expected dashboard URL, got: {page.url}"

    # TC-P02: Verify page title on login page
    def test_login_page_title(self, page):
        go_to_login(page)
        title = page.title()
        page.screenshot(path="screenshots/tcp02_page_title.png")
        assert "OrangeHRM" in title, f"Expected OrangeHRM in title, got: {title}"

    # TC-P03: Verify login page elements are visible
    def test_login_page_elements_visible(self, page):
        go_to_login(page)
        page.screenshot(path="screenshots/tcp03_elements_visible.png")
        assert page.locator("input[name='username']").is_visible(), "Username field not visible"
        assert page.locator("input[name='password']").is_visible(), "Password field not visible"
        assert page.locator("button[type='submit']").is_visible(), "Login button not visible"

    # TC-P04: Verify password field masks input
    def test_password_field_masked(self, page):
        go_to_login(page)
        password_type = page.locator("input[name='password']").get_attribute("type")
        page.screenshot(path="screenshots/tcp04_password_masked.png")
        assert password_type == "password", f"Password field should be masked, got type: {password_type}"

    # TC-P05: Verify login button is clickable
    def test_login_button_clickable(self, page):
        go_to_login(page)
        login_btn = page.locator("button[type='submit']")
        page.screenshot(path="screenshots/tcp05_login_button.png")
        assert login_btn.is_enabled(), "Login button should be enabled"

    # TC-P06: Verify username field accepts valid input
    def test_username_field_accepts_input(self, page):
        go_to_login(page)
        page.fill("input[name='username']", "Admin")
        value = page.locator("input[name='username']").input_value()
        page.screenshot(path="screenshots/tcp06_username_input.png")
        assert value == "Admin", f"Expected 'Admin', got: {value}"

    # TC-P07: Successful login redirects to dashboard
    def test_login_redirects_to_dashboard(self, page):
        fill_and_submit(page, "Admin", "admin123")
        page.wait_for_url(f"**/{DASHBOARD_URL}**", timeout=10000)
        page.screenshot(path="screenshots/tcp07_redirect_dashboard.png")
        assert is_on_dashboard(page), f"Expected redirect to dashboard, got: {page.url}"

    # TC-P08: Verify dashboard loads after login
    def test_dashboard_loads_after_login(self, page):
        fill_and_submit(page, "Admin", "admin123")
        page.wait_for_load_state("networkidle")
        dashboard_header = page.locator(".oxd-topbar-header-breadcrumb").is_visible()
        page.screenshot(path="screenshots/tcp08_dashboard_loads.png")
        assert dashboard_header, "Dashboard header not visible after login"

    # TC-P09: Verify forgot password link is visible
    def test_forgot_password_link_visible(self, page):
        go_to_login(page)
        forgot_link = page.locator("text=Forgot your password?")
        page.screenshot(path="screenshots/tcp09_forgot_password.png")
        assert forgot_link.is_visible(), "Forgot password link should be visible"

    # TC-P10: Verify forgot password link navigates correctly
    def test_forgot_password_navigation(self, page):
        go_to_login(page)
        page.click("text=Forgot your password?")
        page.wait_for_load_state("networkidle")
        page.screenshot(path="screenshots/tcp10_forgot_password_nav.png")
        assert "requestPasswordResetCode" in page.url, f"Expected password reset URL, got: {page.url}"

    # TC-P11: Verify OrangeHRM logo is visible on login page
    def test_logo_visible(self, page):
        go_to_login(page)
        logo = page.locator(".orangehrm-login-logo").is_visible()
        page.screenshot(path="screenshots/tcp11_logo_visible.png")
        assert logo, "OrangeHRM logo should be visible on login page"

    # TC-P12: Logout and verify redirect back to login page
    def test_logout_redirects_to_login(self, page):
        fill_and_submit(page, "Admin", "admin123")
        page.wait_for_load_state("networkidle")
        # Click user dropdown
        page.locator(".oxd-userdropdown-tab").click()
        page.wait_for_timeout(500)
        # Click Logout
        page.locator("text=Logout").click()
        page.wait_for_load_state("networkidle")
        page.screenshot(path="screenshots/tcp12_logout.png")
        assert "login" in page.url, f"Expected login page after logout, got: {page.url}"

# -------------------------------------------------------
# NEGATIVE TEST CASES
# -------------------------------------------------------

class TestLoginNegative:

    # TC-N01: Wrong username, correct password
    def test_wrong_username(self, page):
        fill_and_submit(page, "WrongUser", "admin123")
        error = get_alert_error(page)
        page.screenshot(path="screenshots/tcn01_wrong_username.png")
        assert error is not None, "Expected an error message but got none"
        assert "Invalid credentials" in error, f"Unexpected error: {error}"

    # TC-N02: Correct username, wrong password
    def test_wrong_password(self, page):
        fill_and_submit(page, "Admin", "wrongpass")
        error = get_alert_error(page)
        page.screenshot(path="screenshots/tcn02_wrong_password.png")
        assert error is not None, "Expected an error message but got none"
        assert "Invalid credentials" in error, f"Unexpected error: {error}"

    # TC-N03: Both fields empty
    def test_empty_fields(self, page):
        go_to_login(page)
        page.click("button[type='submit']")
        page.wait_for_timeout(1000)
        errors = get_field_errors(page)
        page.screenshot(path="screenshots/tcn03_empty_fields.png")
        assert len(errors) >= 2, f"Expected at least 2 validation errors, got: {errors}"
        assert all("Required" in e for e in errors), f"Unexpected errors: {errors}"

    # TC-N04: Empty username only
    def test_empty_username(self, page):
        go_to_login(page)
        page.fill("input[name='password']", "admin123")
        page.click("button[type='submit']")
        page.wait_for_timeout(1000)
        errors = get_field_errors(page)
        page.screenshot(path="screenshots/tcn04_empty_username.png")
        assert len(errors) >= 1, "Expected a required field error for username"
        assert "Required" in errors[0], f"Unexpected error: {errors}"

    # TC-N05: Empty password only
    def test_empty_password(self, page):
        go_to_login(page)
        page.fill("input[name='username']", "Admin")
        page.click("button[type='submit']")
        page.wait_for_timeout(1000)
        errors = get_field_errors(page)
        page.screenshot(path="screenshots/tcn05_empty_password.png")
        assert len(errors) >= 1, "Expected a required field error for password"
        assert "Required" in errors[0], f"Unexpected error: {errors}"

    # TC-N06: SQL Injection attempt
    def test_sql_injection(self, page):
        fill_and_submit(page, "' OR '1'='1", "' OR '1'='1")
        error = get_alert_error(page)
        current_url = page.url
        page.screenshot(path="screenshots/tcn06_sql_injection.png")
        assert "login" in current_url, "SQL Injection should not bypass login"
        assert error is not None, "Expected an error for SQL injection attempt"

    # TC-N07: Case sensitivity check (lowercase admin)
    def test_case_sensitive_username(self, page):
        fill_and_submit(page, "admin", "admin123")
        error = get_alert_error(page)
        page.screenshot(path="screenshots/tcn07_case_sensitive.png")
        assert error is not None, "Expected error for case-sensitive username mismatch"
        assert "Invalid credentials" in error, f"Unexpected error: {error}"

    # TC-N08: Whitespace only in both fields
    def test_whitespace_fields(self, page):
        fill_and_submit(page, "   ", "   ")
        page.wait_for_timeout(1000)
        errors = get_field_errors(page)
        alert = get_alert_error(page)
        page.screenshot(path="screenshots/tcn08_whitespace.png")
        assert errors or alert, "Expected validation error for whitespace-only input"

    # TC-N09: Very long input (boundary test)
    def test_long_input(self, page):
        long_text = "A" * 300
        fill_and_submit(page, long_text, long_text)
        current_url = page.url
        page.screenshot(path="screenshots/tcn09_long_input.png")
        assert "login" in current_url, "Long input should not bypass login page"

    # TC-N10: Special characters in both fields
    def test_special_characters(self, page):
        fill_and_submit(page, "!@#$%^&*()", "!@#$%^&*()")
        error = get_alert_error(page)
        page.screenshot(path="screenshots/tcn10_special_chars.png")
        assert error is not None, "Expected an error for special character input"
        assert "Invalid credentials" in error, f"Unexpected error: {error}"

    # TC-N11: Wrong username and wrong password
    def test_wrong_username_and_password(self, page):
        fill_and_submit(page, "WrongUser", "WrongPass")
        error = get_alert_error(page)
        page.screenshot(path="screenshots/tcn11_wrong_both.png")
        assert error is not None, "Expected an error message but got none"
        assert "Invalid credentials" in error, f"Unexpected error: {error}"

    # TC-N12: Numeric only credentials
    def test_numeric_credentials(self, page):
        fill_and_submit(page, "123456", "123456")
        error = get_alert_error(page)
        page.screenshot(path="screenshots/tcn12_numeric_credentials.png")
        assert error is not None, "Expected an error for numeric-only credentials"
        assert "Invalid credentials" in error, f"Unexpected error: {error}"