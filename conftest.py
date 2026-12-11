import pytest
from datetime import date, timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import models  # noqa: F401
from database import Base, get_db
from main import app


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    yield session
    session.close()
    engine.dispose()


@pytest.fixture
def client(db_session):
    def overrides_get_db():
        yield db_session

    app.dependency_overrides[get_db] = overrides_get_db
    with TestClient(app) as test_client:
        register = test_client.post(
            "/auth/register",
            json={"email": "owner@example.com", "password": "Password123"},
        )
        test_client.owner_id = register.json()["id"]

        login = test_client.post(
            "/auth/login",
            json={"email": "owner@example.com", "password": "Password123"},
        )
        token = login.json()["access_token"]

        test_client.headers.update({"Authorization": f"Bearer {token}"})
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def make_task(client):
    def _make_task(**overrides):
        payload = {
            "title": "build a project",
            "description": "will build a mind blowing project",
            "due_date": "2027-01-01",
            **overrides,
        }
        response = client.post("/tasks", json=payload)
        assert response.status_code == 201, response.text
        return response.json()

    return _make_task


@pytest.fixture
def make_overdue_task(db_session, client):
    def _make(days=3, **overrides):
        fields = {
            "owner_id": client.owner_id,
            "title": "overdue task",
            "due_date": date.today() - timedelta(days=days),
            **overrides,
        }
        task = models.Task(**fields)
        db_session.add(task)
        db_session.commit()
        db_session.refresh(task)
        return task

    return _make


@pytest.fixture
def register_user(client):
    def _register(email="testing@gmail.com", password="Yeahmen111"):
        user = client.post(
            "/auth/register", json={"email": email, "password": password}
        )
        return user

    return _register


@pytest.fixture
def second_user_header(client):
    def _user_header(email="testing@gmail.com", password="Yeahmen111"):
        client.post("/auth/register", json={"email": email, "password": password})
        token = client.post(
            "/auth/login", json={"email": email, "password": password}
        ).json()["access_token"]
        auth_header = {"Authorization": f"Bearer {token}"}
        return auth_header

    return _user_header


@pytest.fixture(autouse=True)
def _reset_rate_limits():
    import rate_limit

    rate_limit._attempts.clear()
    yield
