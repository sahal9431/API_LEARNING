
def assert_status_code(response, expected_status_code):
    actual_status_code = response.status
    assert actual_status_code == expected_status_code, f"Expected status code {expected_status_code}, but got {actual_status_code}"
    