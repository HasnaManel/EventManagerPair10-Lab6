
import pytest

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


BASE_URL = "http://localhost"


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")

    browser = webdriver.Chrome(options=options)

    yield browser

    browser.quit()


# TEST 1: Homepage
def test_homepage(driver):
    driver.get(f"{BASE_URL}/index.html")

    # Verify page title
    assert driver.title != ""

    # Verify that the page contains a main heading
    heading = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.TAG_NAME, "h1"))
    )

    assert heading.is_displayed()


# TEST 2: Create an event
def test_create_event_workflow(driver):
    event_title = "DevOps Summit 2026"
    event_location = "Constantine"
    event_capacity = "150"

    # Open event creation page
    driver.get(f"{BASE_URL}/create-event.html")

    # Fill in the form
    driver.find_element(By.ID, "title").send_keys(event_title)
    driver.find_element(By.ID, "location").send_keys(event_location)
    driver.find_element(By.ID, "capacity").send_keys(event_capacity)
    driver.execute_script(
        "document.getElementById('date').value = '2026-12-10'"
    )
    # Submit the form
    driver.find_element(By.ID, "submit-btn").click()

    # Verify redirection to event details
    WebDriverWait(driver, 10).until(
        EC.url_contains("event-details")
    )

    assert "event-details" in driver.current_url

    # Verify event information is displayed
    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element(
            (By.TAG_NAME, "body"),
            event_title
        )
    )

    assert event_title in driver.find_element(
        By.TAG_NAME, "body"
    ).text

    # Verify persistence through the backend API
    events = driver.execute_async_script("""
        const callback = arguments[arguments.length - 1];

        fetch('/events/')
            .then(response => {
                if (!response.ok) {
                    throw new Error('API request failed: ' + response.status);
                }
                return response.json();
            })
            .then(data => callback(data))
            .catch(error => callback({error: error.message}));
    """)

    assert "error" not in events, f"API error: {events}"

    # Find the newly created event
    saved_event = next(
        (
            event for event in events
            if event.get("title") == event_title
        ),
        None
    )

    assert saved_event is not None, (
        f"Event '{event_title}' was not found in the backend database."
    )

    assert saved_event.get("location") == event_location
