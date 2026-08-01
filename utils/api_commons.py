import os
import json

def assert_status_code(response, expected_status_code):
    actual_status_code = response.status
    assert actual_status_code == expected_status_code, f"Expected status code {expected_status_code}, but got {actual_status_code}"

def load_json_file(filename):
    current_dir = os.path.dirname(__file__)
    file_path = os.path.join(current_dir, "..", "data", filename)
    with open(file_path) as f:
        body = json.load(f)
        return body
    
    