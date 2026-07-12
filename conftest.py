import pytest
from config.settings import BASE_URL

@pytest.fixture(scope="session")
def api_request_context(playwright):
    context = playwright.request.new_context(base_url=BASE_URL,
                                              extra_http_headers={"Accept": "application/json"})
    yield context
    context.dispose()