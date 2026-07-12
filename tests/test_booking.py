from utils.api_commons import assert_status_code

def test_create_and_get_booking(api_request_context):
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
    #print(body)
    booking_id = body["bookingid"]
    
    get_booking_response = api_request_context.get(f"booking/{booking_id}")
    assert_status_code(get_booking_response, 200)
    body = get_booking_response.json()
    print(body)
    first_name = body["firstname"]
    assert first_name == "Jim", f"Expected firstname 'Jim', but got '{first_name}'"