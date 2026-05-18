import pytest
import requests
import threading
import time

from selenium.common.exceptions import StaleElementReferenceException
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.options import Options

from app import create_app
from app.services import user_services

# start a dev server for E2E tests if not already running
server_thread = None
BASE_URL = "http://127.0.0.1:5000"


@pytest.fixture(autouse=True)
def reset_users():
    user_services.users.clear()
    user_services.current_id = 1


def ensure_server_running():
    global server_thread
    if server_thread and server_thread.is_alive():
        return
    app = create_app()

    def run_app():
        app.run(port=5000)

    server_thread = threading.Thread(target=run_app, daemon=True)
    server_thread.start()
    # wait until server responds
    for _ in range(30):
        try:
            requests.get(BASE_URL)
            return
        except Exception:
            time.sleep(0.2)
    raise RuntimeError("Flask dev server failed to start for E2E tests")


def get_headless_driver():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    return webdriver.Chrome(options=options)


def click_points_button(driver, wait):
    for _ in range(5):
        try:
            points_button = wait.until(
                lambda d: d.find_element(By.XPATH, "//button[text()='+10 pontos']")
            )
            points_button.click()
            return
        except StaleElementReferenceException:
            time.sleep(0.1)
    driver.find_element(By.XPATH, "//button[text()='+10 pontos']").click()


def test_create_user_e2e():
    ensure_server_running()
    driver = get_headless_driver()
    driver.get(BASE_URL)
    wait = WebDriverWait(driver, 5)

    input_name = wait.until(lambda d: d.find_element(By.ID, "name"))
    input_name.send_keys("Leonardo")

    driver.find_element(By.ID, "submit").click()

    wait.until(lambda d: "Leonardo" in d.find_element(By.ID, "users").text)

    users_text = driver.find_element(By.ID, "users").text
    assert "Leonardo" in users_text
    driver.quit()


def test_exercicio_passo_a_passo_e2e():
    ensure_server_running()
    driver = get_headless_driver()
    wait = WebDriverWait(driver, 5)

    try:
        driver.get(BASE_URL)
        assert driver.title == "Users"

        input_name = wait.until(lambda d: d.find_element(By.ID, "name"))
        input_name.clear()
        input_name.send_keys("Usuario1")

        driver.find_element(By.ID, "submit").click()

        wait.until(lambda d: "Usuario1" in d.find_element(By.ID, "users").text)

        assert "Usuario1" in driver.find_element(By.ID, "users").text

        input_name = driver.find_element(By.ID, "name")
        input_name.clear()
        input_name.send_keys("Usuario2")

        driver.find_element(By.ID, "submit").click()

        wait.until(lambda d: "Usuario2" in d.find_element(By.ID, "users").text)

        users_list = driver.find_elements(By.TAG_NAME, "li")
        users_texts = [user.text for user in users_list]
        assert "Usuario1" in str(users_texts)
        assert "Usuario2" in str(users_texts)

    finally:
        driver.quit()


# --- 2 Novos Testes E2E ---
def test_create_moderator_user_e2e():
    ensure_server_running()
    driver = get_headless_driver()
    wait = WebDriverWait(driver, 5)
    try:
        driver.get(BASE_URL)

        input_name = wait.until(lambda d: d.find_element(By.ID, "name"))
        input_name.clear()
        input_name.send_keys("E2E Moderator")

        role_select = Select(driver.find_element(By.ID, "role"))
        role_select.select_by_value("moderator")

        driver.find_element(By.ID, "submit").click()

        wait.until(lambda d: "E2E Moderator" in d.find_element(By.ID, "users").text)

        users_text = driver.find_element(By.ID, "users").text
        assert "E2E Moderator" in users_text
        assert "moderator" in users_text
    finally:
        driver.quit()


def test_duplicate_name_is_not_rendered_twice_e2e():
    ensure_server_running()
    driver = get_headless_driver()
    wait = WebDriverWait(driver, 5)
    try:
        driver.get(BASE_URL)

        input_name = wait.until(lambda d: d.find_element(By.ID, "name"))
        input_name.clear()
        input_name.send_keys("E2E Duplicate 1")

        driver.find_element(By.ID, "submit").click()

        wait.until(lambda d: "E2E Duplicate 1" in d.find_element(By.ID, "users").text)

        input_name = driver.find_element(By.ID, "name")
        input_name.clear()
        input_name.send_keys("E2E Duplicate 1")

        driver.find_element(By.ID, "submit").click()

        wait.until(
            lambda d: d.find_element(By.ID, "users").text.count("E2E Duplicate 1") == 1
        )
        users_text = driver.find_element(By.ID, "users").text
        assert users_text.count("E2E Duplicate 1") == 1

    finally:
        driver.quit()


def test_deactivate_and_reactivate_user_e2e():
    ensure_server_running()
    driver = get_headless_driver()
    wait = WebDriverWait(driver, 5)
    try:
        driver.get(BASE_URL)

        input_name = wait.until(lambda d: d.find_element(By.ID, "name"))
        input_name.clear()
        input_name.send_keys("E2E Status")

        driver.find_element(By.ID, "submit").click()

        wait.until(lambda d: "E2E Status" in d.find_element(By.ID, "users").text)
        assert "active" in driver.find_element(By.ID, "users").text

        driver.find_element(By.XPATH, "//button[text()='Desativar']").click()
        wait.until(lambda d: "inactive" in d.find_element(By.ID, "users").text)

        driver.find_element(By.XPATH, "//button[text()='Reativar']").click()
        wait.until(lambda d: "active" in d.find_element(By.ID, "users").text)

        users_text = driver.find_element(By.ID, "users").text
        assert "E2E Status" in users_text
        assert "active" in users_text
    finally:
        driver.quit()


def test_award_points_updates_level_e2e():
    ensure_server_running()
    driver = get_headless_driver()
    wait = WebDriverWait(driver, 5)
    try:
        driver.get(BASE_URL)

        input_name = wait.until(lambda d: d.find_element(By.ID, "name"))
        input_name.clear()
        input_name.send_keys("E2E Points")

        driver.find_element(By.ID, "submit").click()
        wait.until(lambda d: "E2E Points" in d.find_element(By.ID, "users").text)

        for expected_points in ("10", "20", "30", "40", "50"):
            click_points_button(driver, wait)
            wait.until(lambda d: expected_points in d.find_element(By.ID, "users").text)

        users_text = driver.find_element(By.ID, "users").text
        assert "50" in users_text
        assert "Prata" in users_text
    finally:
        driver.quit()
