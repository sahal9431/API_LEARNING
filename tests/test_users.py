from utils.api_commons import assert_status_code
from config.settings import USERNAME, PASSWORD
import allure

@allure.feature("Authentication Tests")
@allure.story("Create Token")
def test_create_token(create_token):
    token = create_token
    assert token is not None, "Token should not be None"
    assert isinstance(token, str), "Token should be a string"
    assert len(token) > 0, "Token should not be an empty string"

@allure.feature("Authentication Tests")
@allure.story("Create Token with Invalid Credentials")    
def test_create_token_with_invalid_credentials(api_request_context):
    response = api_request_context.post("auth",
                                         data={"username": "invalid_user", "password": "invalid_pass"})
    assert_status_code(response, 200)
    body = response.json()
    assert "token" not in body, "Token should not be present for invalid credentials"
    assert "reason" in body, "Reason for failure should be present in response"
    assert body["reason"] == "Bad credentials", f"Expected reason 'Bad credentials', but got '{body['reason']}'"

@allure.feature("Authentication Tests")
@allure.story("Create Token with Missing Credentials")
def test_create_token_with_missing_credentials(api_request_context):
    response = api_request_context.post("auth", data={})
    assert_status_code(response, 200)
    body = response.json()
    assert "token" not in body, "Token should not be present for missing credentials"
    assert "reason" in body, "Reason for failure should be present in response"
    assert body["reason"] == "Bad credentials", f"Expected reason 'Bad credentials', but got '{body['reason']}'"

@allure.feature("Authentication Tests")
@allure.story("Create Token with Partial Credentials")
def test_create_token_with_partial_credentials(api_request_context):
    response = api_request_context.post("auth", data={"username": USERNAME})
    assert_status_code(response, 200)
    body = response.json()
    assert "token" not in body, "Token should not be present for partial credentials"
    assert "reason" in body, "Reason for failure should be present in response"
    assert body["reason"] == "Bad credentials", f"Expected reason 'Bad credentials', but got '{body['reason']}'"

@allure.feature("Authentication Tests")
@allure.story("Create Token with Invalid Username")
def test_create_token_with_invalid_username(api_request_context):
    response = api_request_context.post("auth", data={"username": "invalid_user", "password": PASSWORD})
    assert_status_code(response, 200)
    body = response.json()
    assert "token" not in body, "Token should not be present for invalid username"
    assert "reason" in body, "Reason for failure should be present in response"
    assert body["reason"] == "Bad credentials", f"Expected reason 'Bad credentials', but got '{body['reason']}'"

@allure.feature("Authentication Tests")
@allure.story("Create Token with Invalid Password")
def test_create_token_with_invalid_password(api_request_context):
    response = api_request_context.post("auth", data={"username": USERNAME, "password": "invalid_pass"})
    assert_status_code(response, 200)
    body = response.json()
    assert "token" not in body, "Token should not be present for invalid password"
    assert "reason" in body, "Reason for failure should be present in response"
    assert body["reason"] == "Bad credentials", f"Expected reason 'Bad credentials', but got '{body['reason']}'"
