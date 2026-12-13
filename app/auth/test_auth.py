from app.auth.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)

# Test password hashing
password = "TrustDeskTest@123"

hashed_password = hash_password(password)

assert hashed_password != password
assert verify_password(password, hashed_password)
assert not verify_password("WrongPassword", hashed_password)

print("Password hashing: PASSED")

# Test JWT
token = create_access_token(
    subject="cus_1001",
    user_type="customer",
)

payload = decode_access_token(token)

assert payload["sub"] == "cus_1001"
assert payload["user_type"] == "customer"

print("JWT creation and verification: PASSED")