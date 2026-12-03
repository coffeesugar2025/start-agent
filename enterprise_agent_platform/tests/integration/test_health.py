from fastapi.testclient import TestClient

from app.dependencies.database import get_db_session
from app.main import app


class FakeDatabaseSession:

    async def execute(self, statement):

        return 1


async def override_get_db_session():

    yield FakeDatabaseSession()


def test_liveness():

    with TestClient(app) as client:

        response = client.get(
            "/api/v1/health/live"
        )

    assert response.status_code == 200

    assert response.json() == {
        "status": "alive"
    }


def test_readiness():

    app.dependency_overrides[
        get_db_session
    ] = override_get_db_session

    try:

        with TestClient(app) as client:

            response = client.get(
                "/api/v1/health/ready"
            )

        assert response.status_code == 200

        assert response.json()["status"] == "ready"

    finally:

        app.dependency_overrides.clear()