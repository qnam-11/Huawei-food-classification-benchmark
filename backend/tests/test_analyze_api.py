import pytest

from tests.conftest import FIXTURES


def _analyze(client, image_name):
    return client.post(
        "/api/analyze",
        files={"file": (image_name, (FIXTURES / image_name).read_bytes(), "image/jpeg")},
    )


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["classes"] == 9


def test_pho_is_analyzed(client):
    response = _analyze(client, "pho.jpg")
    assert response.status_code == 200
    body = response.json()
    assert body["unknown"] is False
    assert body["kb_verified"] is True
    assert body["prediction"]["class"] == "pho"
    assert body["prediction"]["name_vi"] == "Phở"
    assert body["prediction"]["name_en"] == "Beef noodle soup"
    assert body["prediction"]["confidence"] >= 0.5
    assert body["volume"] == {
        "value": 600,
        "unit": "g",
        "method": "kb_baseline",
        "label": "estimate",
    }
    assert body["nutrition"]["per_100g"] == {
        "kcal": 83,
        "protein_g": 5.0,
        "carb_g": 10.0,
        "fat_g": 2.5,
    }
    assert body["nutrition"]["total"] == {
        "kcal": 498,
        "protein_g": 30.0,
        "carb_g": 60.0,
        "fat_g": 15.0,
    }
    assert "top3" not in body
    assert "model" not in body


def test_cola_volume_is_ml_and_density_converts_to_grams(client):
    response = _analyze(client, "cola_01.jpg")
    assert response.status_code == 200
    body = response.json()
    assert body["prediction"]["class"] == "cola"
    assert body["volume"]["unit"] == "ml"
    assert body["volume"]["value"] == 375
    # 390 g at 42 kcal/100 g
    assert body["nutrition"]["total"]["kcal"] == 164
    assert body["nutrition"]["per_100g"]["kcal"] == 42


def test_non_food_is_unknown(client):
    response = _analyze(client, "non_food.jpg")
    assert response.status_code == 200
    body = response.json()
    assert body["unknown"] is True
    assert "prediction" not in body
    assert "message" in body
    assert set(body["message"]) == {"en", "vi"}


def test_unsupported_type(client):
    response = client.post(
        "/api/analyze",
        files={"file": ("note.txt", b"hello", "text/plain")},
    )
    assert response.status_code == 415
    assert response.json()["error"]["code"] == "unsupported_type"


def test_inference_failure_hides_detail_and_keeps_cors(client, monkeypatch):
    from app.routes import analyze as analyze_route

    def boom(*args, **kwargs):
        raise RuntimeError("internal path C:\\models\\secret.pt")

    monkeypatch.setattr(analyze_route, "run_predict", boom)
    response = client.post(
        "/api/analyze",
        files={
            "file": (
                "pho.jpg",
                (FIXTURES / "pho.jpg").read_bytes(),
                "image/jpeg",
            )
        },
        headers={"Origin": "http://localhost:3000"},
    )
    assert response.status_code == 500
    assert response.json() == {"error": {"code": "inference_failed"}}
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_file_too_large(client):
    response = client.post(
        "/api/analyze",
        files={"file": ("big.jpg", b"\0" * (11 * 1024 * 1024), "image/jpeg")},
        headers={"Origin": "http://localhost:3000"},
    )
    assert response.status_code == 413
    assert response.json()["error"]["code"] == "file_too_large"


def test_corrupt_image(client):
    response = client.post(
        "/api/analyze",
        files={"file": ("broken.jpg", b"not an image", "image/jpeg")},
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_image"
