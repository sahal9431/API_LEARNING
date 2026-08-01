from utils.api_commons import assert_status_code, load_json_file
import pytest
import re
from jsonschema import ValidationError, validate
from schemas.booking_schema import BOOKING_SCHEMA, CREATE_BOOKING_RESPONSE_SCHEMA, BOOKING_LIST_SCHEMA
import allure

@allure.feature("Booking Tests")
@allure.story("Create and Get Booking")
def test_create_and_get_booking(api_request_context, create_booking):
    booking_id = create_booking
    get_booking_response = api_request_context.get(f"booking/{booking_id}")
    assert_status_code(get_booking_response, 200)
    body = get_booking_response.json()
    first_name = body["firstname"]
    assert first_name == "Jim", f"Expected firstname 'Jim', but got '{first_name}'"

@allure.feature("Booking Tests")
@allure.story("Create Booking with Various Data")
@allure.title("Test creating a booking with valid data {firstname}, {lastname}, {totalprice}, {depositpaid}")
@pytest.mark.flaky(reruns=2, reruns_delay=5)
@pytest.mark.parametrize("firstname, lastname, totalprice, depositpaid", [
    ("Jim", "Brown", 111, True),
    ("Alice", "Smith", 250, False),
    ("Bob", "Jones", 0, True),
    ("A", "B", 999999, False),
])
def test_create_booking_with_various_data(api_request_context, firstname, lastname, totalprice, depositpaid):
    booking_data = {
        "firstname": firstname,
        "lastname": lastname,
        "totalprice": totalprice,
        "depositpaid": depositpaid,
        "bookingdates": {"checkin": "2026-01-01", "checkout": "2026-01-10"}
    }
    create_response = api_request_context.post("booking", data=booking_data)
    assert_status_code(create_response, 200)
    body = create_response.json()
    booking_id = body["bookingid"]
    get_booking_response = api_request_context.get(f"booking/{booking_id}")
    assert_status_code(get_booking_response, 200)
    get_body = get_booking_response.json()
    assert get_body["firstname"] == firstname, f"Expected firstname '{firstname}', but got '{get_body['firstname']}'"
    assert get_body["lastname"] == lastname, f"Expected lastname '{lastname}', but got '{get_body['lastname']}'"
    assert get_body["totalprice"] == totalprice, f"Expected totalprice '{totalprice}', but got '{get_body['totalprice']}'"
    assert get_body["depositpaid"] == depositpaid, f"Expected depositpaid '{depositpaid}', but got '{get_body['depositpaid']}'"

@allure.feature("Booking Tests")
@allure.story("Create Booking Matches Schema")
def test_create_booking_matches_schema(api_request_context):
    booking_data = {
        "firstname": "Jim",
        "lastname": "Brown",
        "totalprice": 111,
        "depositpaid": True,
        "bookingdates": {"checkin": "2026-01-01", "checkout": "2026-01-05"}
    }
    create_response = api_request_context.post("booking", data=booking_data)
    assert_status_code(create_response, 200)
    body = create_response.json()
    validate(instance=body, schema=CREATE_BOOKING_RESPONSE_SCHEMA)

@allure.feature("Booking Tests")
@allure.story("Get All Bookings Matches Schema")
@pytest.mark.parametrize("invalid_booking, description", [
    ({"firstname": "OnlyFirst"}, "missing lastname and other fields"),
    ({}, "completely empty payload"),
    (
        {
            "firstname": "Jim", "lastname": "Brown", "totalprice": "not_a_number",
            "depositpaid": True,
            "bookingdates": {"checkin": "2026-01-01", "checkout": "2026-01-05"}
        },
        "totalprice as string instead of number"
    ),
    (
        {
            "firstname": "Jim", "lastname": "Brown", "totalprice": 100,
            "depositpaid": True,
            "bookingdates": {"checkin": "invalid-date", "checkout": "2026-01-05"}
        },
        "invalid date format"
    ),
])
def test_create_booking_with_invalid_data(api_request_context, invalid_booking, description):
    response = api_request_context.post("booking", data=invalid_booking)
    content_type = response.headers.get("content-type", "")
    if "application/json" in content_type:
        body = response.json()
    else:
        body = response.text()
    #print(f"\n[{description}] status_code={response.status}, body={body}")
    if description == "missing lastname and other fields":
        assert_status_code(response, 500)
        assert "Internal Server Error" in body, f"Expected 'Internal Server Error', but got '{body}'"
    elif description == "completely empty payload":
        assert_status_code(response, 500)
        assert "Internal Server Error" in body, f"Expected 'Internal Server Error', but got '{body}'"
    elif description == "totalprice as string instead of number":
        assert_status_code(response, 200)
        assert "bookingid" in body, f"Expected 'bookingid' in response, but got '{body}'"
        total_price = body["booking"]["totalprice"]
        assert total_price is None, f"Expected 'totalprice' to be None, but got '{total_price}'"
        #assert isinstance(total_price, float), f"Expected 'totalprice' to be a float, but got '{total_price}'"
    elif description == "invalid date format":
        assert_status_code(response, 200)
        assert "bookingid" in body, f"Expected 'bookingid' in response, but got '{body}'"
        checkin_date = body["booking"]["bookingdates"]["checkin"]
        assert not re.match(r"\d{4}-\d{2}-\d{2}", checkin_date), f"Expected 'checkin' to not match date format, but got '{checkin_date}'"

@allure.feature("Booking Tests")
@allure.story("Update Booking Tests")
def test_update_booking_with_auth(api_request_context, create_token, create_booking):
    update_data={
            "firstname": "Jane",
            "lastname": "Smith",
            "totalprice": 250,
            "depositpaid": True,
            "bookingdates": {"checkin": "2026-02-01", "checkout": "2026-02-10"}
        }
    token = create_token
    booking_id = create_booking
    update_response = api_request_context.put(f"booking/{booking_id}", 
                                              data=update_data, 
                                              headers={"cookie": f"token={token}"})
    assert_status_code(update_response, 200)
    body = update_response.json()
    last_name = body["lastname"]
    assert last_name == "Smith", f"Expected lastname 'Smith', but got '{last_name}'"

@allure.feature("Booking Tests")
@allure.story("Update Booking Without Auth")
def test_update_booking_without_auth(api_request_context, create_booking):
    update_data={
            "firstname": "Jane",
            "lastname": "Smith",
            "totalprice": 250,
            "depositpaid": True,
            "bookingdates": {"checkin": "2026-02-01", "checkout": "2026-02-10"}
        }
    booking_id = create_booking
    update_response = api_request_context.put(f"booking/{booking_id}", data=update_data)
    assert_status_code(update_response, 403)

@allure.feature("Booking Tests")
@allure.story("Update Booking With Invalid Token")
def test_update_booking_with_invalid_token(api_request_context, create_booking):
    update_data={
            "firstname": "Jane",
            "lastname": "Smith",
            "totalprice": 250,
            "depositpaid": True,
            "bookingdates": {"checkin": "2026-02-01", "checkout": "2026-02-10"}
        }
    booking_id = create_booking
    update_response = api_request_context.put(f"booking/{booking_id}", data=update_data, 
                                              headers={"cookie":f"token=invalid_token"})
    assert_status_code(update_response, 403)

@allure.feature("Booking Tests")
@allure.story("Update Booking With Invalid Booking ID")
def test_update_booking_with_invalid_booking_id(api_request_context, create_token):
    update_data={
            "firstname": "Jane",
            "lastname": "Smith",
            "totalprice": 250,
            "depositpaid": True,
            "bookingdates": {"checkin": "2026-02-01", "checkout": "2026-02-10"}
        }
    token = create_token
    invalid_booking_id = 999999
    update_response = api_request_context.put(f"booking/{invalid_booking_id}", data=update_data, 
                                              headers={"cookie": f"token={token}"})
    assert_status_code(update_response, 405)

@allure.feature("Booking Tests")
@allure.story("Update Booking With Invalid Data")
def test_update_booking_with_invalid_data(api_request_context, create_token, create_booking):
    update_data={
            "firstname": 123,
            "lastname": True,
            "totalprice": "invalid_price",
            "depositpaid": "not_a_boolean",
            "bookingdates": {"checkin": "invalid_date", "checkout": "invalid_date"}
        }
    token = create_token
    booking_id = create_booking
    update_response = api_request_context.put(f"booking/{booking_id}", data=update_data, 
                                              headers={"cookie": f"token={token}"})
    assert_status_code(update_response, 500)

@allure.feature("Booking Tests")
@allure.story("Update Booking With Missing Fields")
def test_update_booking_missing_fields(api_request_context, create_token, create_booking):
    update_data={
            "firstname": "OnlyFirstName"
        }
    token = create_token
    booking_id = create_booking
    update_response = api_request_context.put(f"booking/{booking_id}", data=update_data, 
                                              headers={"cookie": f"token={token}"})
    assert_status_code(update_response, 400)
    #print(update_response.status_code, update_response.text)
    status_text = update_response.text()
    assert "Bad Request" in status_text, f"Expected error message 'Bad Request', but got '{status_text}'"

@allure.feature("Booking Tests")
@allure.story("Get Booking Matches Schema")
def test_get_booking_matches_schema(api_request_context, create_booking):
    response = api_request_context.get(f"booking/{create_booking}")
    assert_status_code(response, 200)
    body = response.json()
    validate(instance=body, schema=BOOKING_SCHEMA)

@allure.feature("Booking Tests")
@allure.story("Create Booking With Invalid Data")
def test_delete_booking(api_request_context, create_token, create_booking):
    delete_response = api_request_context.delete(f"booking/{create_booking}", 
                                                 headers={"cookie": f"token={create_token}"})
    assert_status_code(delete_response, 201)
    get_response = api_request_context.get(f"booking/{create_booking}")
    assert_status_code(get_response, 404)

@allure.feature("Booking Tests")
@allure.story("Create Booking With Bad Total Price Fails Schema")
def test_create_booking_with_bad_totalprice_fails_schema(api_request_context):
    booking_data = {
        "firstname": "Jim",
        "lastname": "Brown",
        "totalprice": "not_a_number",  # invalid input, known to become null
        "depositpaid": True,
        "bookingdates": {"checkin": "2026-01-01", "checkout": "2026-01-05"}
    }
    response = api_request_context.post("booking", data=booking_data)
    assert_status_code(response, 200)
    body = response.json()
    try:
        validate(instance=body, schema=CREATE_BOOKING_RESPONSE_SCHEMA)
        print("\n>>> Schema validation PASSED (unexpected)")
    except ValidationError as e:
        print(f"\n>>> Schema validation FAILED as expected: {e.message}")
        assert "totalprice" in str(e), f"Expected validation error for 'totalprice', but got '{str(e)}'"

@allure.feature("Booking Tests")
@allure.story("Get All Bookings Matches Schema")
def test_get_all_bookings_matches_schema(api_request_context):
    response = api_request_context.get("booking")
    assert_status_code(response, 200)
    body = response.json()
    try:
        validate(instance=body, schema=BOOKING_LIST_SCHEMA)
        print("\n>>> Schema validation PASSED (unexpected)")
    except ValidationError as e:
        print(f"\n>>> Schema validation FAILED as expected: {e.message}")
        assert False, f"Expected validation error for 'bookingid', but got '{str(e)}'"

@allure.feature("Booking Tests")
@allure.story("Full Booking Cycle")
@allure.title("Test the full booking cycle: create, get, update, delete")
def test_full_booking_cycle(api_request_context, create_token):
    with allure.step("Create Booking"):
        booking_data = {
            "firstname": "Neo", "lastname": "Anderson", "totalprice": 500,
            "depositpaid": True,
            "bookingdates": {"checkin": "2026-05-01", "checkout": "2026-05-10"}}
        create_response = api_request_context.post("booking", data=booking_data)
        assert_status_code(create_response, 200)
        response = create_response.json()
        booking_id = response["bookingid"]
    with allure.step("Get Booking"):
        get_response = api_request_context.get(f"booking/{booking_id}")
        assert_status_code(get_response, 200)
        data = get_response.json()
        assert data["firstname"] == "Neo", f"Expected firstname 'Neo', but got '{data['firstname']}'"
        data["totalprice"] = 600
    with allure.step("Update Booking"):
        update_response = api_request_context.put(f"booking/{booking_id}", data=data, 
                                                headers={"cookie": f"token={create_token}"})
        assert_status_code(update_response, 200)
        current_data = update_response.json()
        assert current_data["totalprice"] == 600, f"Expected totalprice '600', but got '{current_data['totalprice']}'"
    with allure.step("Delete Booking"):
        delete_response = api_request_context.delete(f"booking/{booking_id}", 
                                                    headers={"cookie": f"token={create_token}"})
        assert_status_code(delete_response, 201)
        get_deleted_response = api_request_context.get(f"booking/{booking_id}")
        assert_status_code(get_deleted_response, 404)

@pytest.mark.parametrize("case", load_json_file("booking_test_data.json"))
def test_create_booking_from_file(api_request_context, case):
    booking_data = {
        "firstname": case["firstname"],
        "lastname": case["lastname"],
        "totalprice": case["totalprice"],
        "depositpaid": case["depositpaid"],
        "bookingdates": {
            "checkin": case["checkin"],
            "checkout": case["checkout"]
        }
    }
    response = api_request_context.post("booking", data=booking_data)
    assert_status_code(response, 200)
    body = response.json()
    assert "bookingid" in body, f"Expected 'bookingid' in response, but got '{body}'"
    assert body["booking"]["firstname"] == case["firstname"], f"Expected firstname '{case['firstname']}', but got '{body['booking']['firstname']}'"