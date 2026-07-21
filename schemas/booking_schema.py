BOOKING_SCHEMA = {
    "type": "object",
    "properties": {
        "firstname": {"type": "string"},
        "lastname": {"type": "string"},
        "totalprice": {"type": "number"},
        "depositpaid": {"type": "boolean"},
        "bookingdates": {
            "type": "object",
            "properties": {
                "checkin": {"type": "string"},
                "checkout": {"type": "string"}
            },
            "required": ["checkin", "checkout"]
        },
        "additionalneeds": {"type": "string"}
    },
    "required": ["firstname", "lastname", "totalprice", "depositpaid", "bookingdates"]
}

CREATE_BOOKING_RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "bookingid": {"type": "integer"},
        "booking": BOOKING_SCHEMA
    },
    "required": ["bookingid", "booking"]
}

BOOKING_ID_ITEM_SCHEMA = {
    "type": "object",
    "properties": {
        "bookingid": {"type": "integer"}
    },
    "required": ["bookingid"]
}

BOOKING_LIST_SCHEMA = {
    "type": "array",
    "items": BOOKING_ID_ITEM_SCHEMA,   # every item in the array must match this shape
    "minItems": 1                       # optional: assert the list isn't empty
}