"""Shared test data. The DB setup itself is the `client` fixture in conftest.py."""

TEST_API_KEY = "test-key-123"
TEST_PASSWORD = "geheim1234"
# the user the client fixture creates (id 1)
TEST_USER = {"id": 1, "role": "owner", "name": "Testuser", "email": "test@example.com", "city": "Wien"}
