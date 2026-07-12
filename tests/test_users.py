from utils.api_commons import assert_status_code
from config.settings import USERNAME, PASSWORD

def test_create_token(api_request_context):
    response = api_request_context.post("auth", 
                                        data={"username": USERNAME, "password": PASSWORD})
    assert_status_code(response, 200)
    body = response.json()
    print(body)
    assert "token" in body, "Token not found in response"

def test_create_token_with_invalid_credentials(api_request_context):
    response = api_request_context.post("auth",
                                         data={"username": "invalid_user", "password": "invalid_pass"})
    assert_status_code(response, 200)
    body = response.json()
    print(body)
    assert "token" not in body, "Token should not be present for invalid credentials"
    assert "reason" in body, "Reason for failure should be present in response"
    assert body["reason"] == "Bad credentials", f"Expected reason 'Bad credentials', but got '{body['reason']}'"

def test_create_token_with_missing_credentials(api_request_context):
    response = api_request_context.post("auth", data={})
    assert_status_code(response, 200)
    body = response.json()
    print(body)
    assert "token" not in body, "Token should not be present for missing credentials"
    assert "reason" in body, "Reason for failure should be present in response"
    assert body["reason"] == "Bad credentials", f"Expected reason 'Bad credentials', but got '{body['reason']}'"

def test_create_token_with_partial_credentials(api_request_context):
    response = api_request_context.post("auth", data={"username": USERNAME})
    assert_status_code(response, 200)
    body = response.json()
    print(body)
    assert "token" not in body, "Token should not be present for partial credentials"
    assert "reason" in body, "Reason for failure should be present in response"
    assert body["reason"] == "Bad credentials", f"Expected reason 'Bad credentials', but got '{body['reason']}'"

def test_create_token_with_invalid_username(api_request_context):
    response = api_request_context.post("auth", data={"username": "invalid_user", "password": PASSWORD})
    assert_status_code(response, 200)
    body = response.json()
    print(body)
    assert "token" not in body, "Token should not be present for invalid username"
    assert "reason" in body, "Reason for failure should be present in response"
    assert body["reason"] == "Bad credentials", f"Expected reason 'Bad credentials', but got '{body['reason']}'"

def test_create_token_with_invalid_password(api_request_context):
    response = api_request_context.post("auth", data={"username": USERNAME, "password": "invalid_pass"})
    assert_status_code(response, 200)
    body = response.json()
    print(body)
    assert "token" not in body, "Token should not be present for invalid password"
    assert "reason" in body, "Reason for failure should be present in response"
    assert body["reason"] == "Bad credentials", f"Expected reason 'Bad credentials', but got '{body['reason']}'"
