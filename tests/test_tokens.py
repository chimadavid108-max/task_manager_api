import jwt
from tokens import create_access_token, decode_access_token


def test_decode_token_returns_the_correct_id():
    token = create_access_token(user_id=7)
    assert decode_access_token(token) == 7


def test_token_has_3_dot_separated_parts():
    token = create_access_token(user_id=7)
    assert len(token.split(".")) == 3


def test_expired_token_returns_None():
    token = create_access_token(user_id=7, expires_minutes=-1)
    assert decode_access_token(token) is None


def test_tampered_token_returns_None():
    token = create_access_token(user_id=7)
    tampered = token[:-1] + ("A" if token[-1] != "A" else "B")
    assert decode_access_token(tampered) is None


def test_wrong_secret_returns_None():
    token = jwt.encode({"sub": "1"}, "x" * 32, algorithm="HS256")
    decoded_token = decode_access_token(token)

    assert decoded_token is None


def test_payload_readable_without_secret():
    token = create_access_token(user_id=7)
    payload = jwt.decode(token, options={"verify_signature": False})
    assert payload["sub"] == "7"
