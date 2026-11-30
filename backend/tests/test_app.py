from app.main import create_app


def test_all_modules_are_mounted() -> None:
    route_paths = set(create_app().openapi()["paths"])
    assert "/api/v1/projects" in route_paths
    assert "/api/v1/profiles/{profile_id}" in route_paths
    assert "/api/v1/pricing/estimates/run" in route_paths


def test_trailing_slash_is_not_redirected() -> None:
    from fastapi.testclient import TestClient

    client = TestClient(create_app())
    response = client.get("/api/v1/projects/", follow_redirects=False)
    assert response.status_code == 404
