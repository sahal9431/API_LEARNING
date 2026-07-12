import os

BASE_URL = os.getenv("API_BASE_URL", "https://restful-booker.herokuapp.com/")
USERNAME = os.getenv("BOOKER_USERNAME", "admin")
PASSWORD = os.getenv("BOOKER_PASSWORD", "password123")