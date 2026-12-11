import pytest
from security import hash_password, verify_password


def test_hash_is_60_character_long():
    password = "David2024"
    hashed_pwd = hash_password(password)

    assert password != hashed_pwd
    assert len(hashed_pwd) == 60


def test_hash_the_same_pwd_twice_give_different_hashes():
    password = "David2024"
    hashed_pwd1 = hash_password(password)
    hashed_pwd2 = hash_password(password)

    assert hashed_pwd1 != hashed_pwd2


def test_correct_pwd_verifies_true():
    password = "David2024"
    hashed_pwd = hash_password(password)

    assert verify_password(password, hashed_pwd)


def test_wrong_pwd_verifies_false():
    password = "David2024"
    hashed_pwd = hash_password(password)

    assert not verify_password("wronpassword", hashed_pwd)


def test_73_byte_ASCII_pwd_is_rejected():
    password = f"{'é' * 50}"

    with pytest.raises(ValueError):
        hash_password(password)


def test_72_byte_accepted_and_74_byte_rejected():
    def rejected(password) -> bool:
        try:
            hash_password(password)
            return False
        except ValueError:
            return True

    password1 = f"{'é' * 36}"
    password2 = f"{'é' * 37}"

    assert not rejected(password1)
    assert rejected(password2)


def test_register_returns_201_and_has_no_password_key(register_user):
    response = register_user()
    assert response.status_code == 201
    assert "password" not in response.json()


def test_duplicate_email_returns_409(register_user):
    register_user()
    assert register_user().status_code == 409


def test_login_with_right_password_returns_token(client, register_user):
    register_user()
    data = client.post(
        "/auth/login", json={"email": "testing@gmail.com", "password": "Yeahmen111"}
    ).json()
    assert "access_token" in data


def test_login_with_wrong_password_returns_401(client, register_user):
    register_user()
    response = client.post(
        "/auth/login", json={"email": "testing@gmail.com", "password": "Yeahmen11"}
    )
    assert response.status_code == 401


def test_get_me_without_token_returns_401(client, register_user):
    register_user()
    client.headers.pop("Authorization", None)
    assert client.get("/auth/me").status_code == 401


def test_get_me_with_token_returns_your_email(client, register_user):
    user = register_user()
    data1 = client.post(
        "/auth/login", json={"email": "testing@gmail.com", "password": "Yeahmen111"}
    ).json()
    token = data1["access_token"]
    data2 = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"}).json()
    assert user.json()["email"] == data2["email"]


def test_reach_failed_login_max_attempts_returns_429(client, register_user):
    register_user()
    client.headers.pop("Authorization", None)

    for i in range(5):
        client.post(
            "/auth/login", json={"email": "testing@gmail.com", "password": "password12"}
        )
    response = client.post(
        "/auth/login", json={"email": "testing@gmail.com", "password": "Password123"}
    )

    assert response.status_code == 429


def test_login_failed_5_attempts_returns_401(client, register_user):
    register_user()
    client.headers.pop("Authorization", None)

    for i in range(4):
        client.post(
            "/auth/login", json={"email": "testing@gmail.com", "password": "password12"}
        )
    response = client.post(
        "/auth/login", json={"email": "testing@gmail.com", "password": "password12"}
    )

    assert response.status_code == 401


def test_successfull_login_does_not_reset_recorded_attempts_for_another_email(
    client, register_user
):
    register_user()
    register_user(email="testing2@gmail.com")
    client.headers.pop("Authorization", None)

    for i in range(5):
        client.post(
            "/auth/login",
            json={"email": "testing2@gmail.com", "password": "Password12"},
        )
    success_login = client.post(
        "/auth/login", json={"email": "testing@gmail.com", "password": "Yeahmen111"}
    )
    failure_login = client.post(
        "/auth/login", json={"email": "testing2@gmail.com", "password": "Password12"}
    )

    assert success_login.status_code == 200
    assert failure_login.status_code == 429


def test_rate_limited_error_returns_429_and_detail(client, register_user):
    register_user()
    client.headers.pop("Authorization", None)

    for _ in range(5):
        client.post(
            "/auth/login", json={"email": "testing@gmail.com", "password": "password12"}
        )
    response = client.post(
        "/auth/login", json={"email": "testing@gmail.com", "password": "password12"}
    )

    assert response.status_code == 429
    assert response.json()["detail"] == "Too many attemps, try again later"
