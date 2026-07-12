import pytest
from config.settings import BASE_URL, PASSWORD, USERNAME
from utils.api_commons import assert_status_code

@pytest.fixture(scope="session")
def api_request_context(playwright):
    """
    Provides a pre-configured Playwright APIRequestContext for all API tests.
    WHAT THIS IS:
        An APIRequestContext is Playwright's HTTP client for making API
        requests (GET, POST, PUT, DELETE) without needing a real browser.
    SCOPE:
        scope="session" means this fixture runs ONCE for the entire test
        run, and the same context object is reused across every test that
        requests it. This avoids the overhead of creating a new HTTP
        client for every single test.
        NOTE: Because it's shared, avoid mutating context-level state
        (like default headers) inside individual tests — that would leak
        into other tests. Pass per-request overrides (e.g. auth headers)
        directly in each request instead.
    DEPENDENCIES:
        `playwright` is itself a fixture, provided by the pytest-playwright
        plugin. Fixtures can depend on other fixtures just by naming them
        as parameters — pytest resolves this automatically.
    CONFIGURATION:
        - base_url: every relative path used in a request (e.g. "booking")
          gets this prepended automatically. IMPORTANT: base_url should end
          with a trailing slash ("/"), and request paths should NOT start
          with a leading slash — otherwise Playwright's URL-joining rules
          (same as a browser's) can silently produce the wrong URL.
        - extra_http_headers: headers applied to EVERY request made through
          this context, so you don't need to repeat them in each test.
    YIELD / TEARDOWN:
        Code before `yield` = setup (runs once, before any test using this
        fixture runs).
        The yielded value (`context`) = what gets injected into test
        functions as the `api_request_context` parameter.
        Code after `yield` = teardown (runs once, after ALL tests using
        this fixture have finished, since scope="session").
    Returns:
        playwright.sync_api.APIRequestContext: a ready-to-use HTTP client
        with base_url and default headers already configured.
    """
    context = playwright.request.new_context(base_url=BASE_URL,
                                              extra_http_headers={"Accept": "application/json"})
    yield context
    context.dispose()

@pytest.fixture
def create_token(api_request_context):
    response = api_request_context.post("auth", 
                                        data={"username": USERNAME, "password": PASSWORD})
    assert_status_code(response, 200)
    body = response.json()
    assert "token" in body, "Token not found in response"
    token = body["token"]
    return token

@pytest.fixture
def create_booking(api_request_context):
    User_data={
            "firstname": "Jim",
            "lastname": "Brown",
            "totalprice": 111,
            "depositpaid": True,
            "bookingdates": {
                "checkin": "2026-01-01",
                "checkout": "2026-01-05"
            },
            "additionalneeds": "Breakfast"
        }
    response = api_request_context.post("booking", data=User_data)
    assert_status_code(response, 200)
    body = response.json()
    booking_id = body["bookingid"]
    return booking_id  # Return the booking_id for use in other tests if needed