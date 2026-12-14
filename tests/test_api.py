import json

import pytest

from app.config import server_port
from app.database import get_db


def post(client, token, payload):
    return client.post("/screening", json=payload, headers={"X-CSRFToken": token()})


@pytest.mark.parametrize("value,expected", [("5000", 5000), ("8000", 8000), ("65535", 65535)])
def test_server_port(monkeypatch, value, expected):
    monkeypatch.setenv("MINDLY_PORT", value)
    assert server_port() == expected


@pytest.mark.parametrize("value", ["invalid", "0", "65536"])
def test_invalid_server_port(monkeypatch, value):
    monkeypatch.setenv("MINDLY_PORT", value)
    with pytest.raises(ValueError, match="MINDLY_PORT"):
        server_port()


@pytest.mark.parametrize("path", ["/", "/screening", "/login", "/health"])
def test_startup_and_headers(client, path):
    response = client.get(path)
    assert response.status_code == 200
    assert response.headers["Cache-Control"] == "no-store"
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]


def test_home_uses_csp_safe_script_and_base_landmark(client):
    response = client.get("/")
    body = response.get_data(as_text=True)

    assert 'src="/static/js/home.js"' in body
    assert "<script>" not in body
    assert '<main id="main"' in body
    assert "script-src 'self';" in response.headers["Content-Security-Policy"]


def test_unavailable_and_no_fake_result(client, token, payload, app):
    response = post(client, token, payload)
    assert response.status_code == 503
    assert response.json["success"] is False
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM screening_audit").fetchone()[0] == 0


@pytest.mark.parametrize(
    "field,value",
    [
        ("jam_tidur", 30),
        ("semester", True),
        ("ipk", float("nan")),
        ("consent", False),
        ("consent", "true"),
        ("nama", "Should never persist"),
    ],
)
def test_invalid_input(client, token, payload, field, value):
    payload[field] = value
    assert post(client, token, payload).status_code == 400


def test_missing_input(client, token, payload):
    payload.pop("dukungan_sosial")
    assert post(client, token, payload).status_code == 400


def test_missing_consent(client, token, payload):
    payload.pop("consent")
    assert post(client, token, payload).status_code == 400


def test_login_logout_and_sorting(app, client, token):
    from app.database import save_screening

    with app.app_context():
        for identifier, probability in [("test-first", 0.7), ("test-second", 0.9)]:
            save_screening(
                identifier, {"category": "tinggi", "probabilities": {"tinggi": probability}}
            )
    assert (
        client.post(
            "/login",
            data={"csrf_token": token(), "username": "test-counselor", "password": "wrong"},
        ).status_code
        == 401
    )
    response = client.post(
        "/login",
        data={"csrf_token": token(), "username": "test-counselor", "password": "test-password"},
    )
    assert response.status_code == 302
    response = client.get("/prioritas")
    assert response.status_code == 200
    assert response.data.index(b"test-second") < response.data.index(b"test-first")
    assert b"perlu tinjauan konselor" in response.data
    assert client.post("/logout", data={"csrf_token": token()}).status_code == 302
    assert client.get("/prioritas").status_code == 401


@pytest.mark.parametrize("threshold,category", [(0.2, "tinggi"), (0.8, "sedang")])
def test_html_result(app, client, token, payload, model_artifact, threshold, category):
    model_artifact["high_risk_threshold"] = threshold
    (app.config["MODEL_DIR"] / "metadata.json").write_text(json.dumps(model_artifact))
    form = payload | {"consent": "true", "csrf_token": token()}
    response = client.post("/screening", data=form)
    assert response.status_code == 200
    assert f"Indikasi risiko {category}".encode() in response.data
    assert b"bukan diagnosis" in response.data
    assert b"Kontak khusus pengujian" in response.data


def test_low_category_support_message(app, client, token, payload, model_artifact, monkeypatch):
    # Tests presentation contract only. Not evidence of learned low-risk classification.
    monkeypatch.setattr(
        "app.services.screening.predict_screening",
        lambda features: {
            "category": "rendah",
            "probabilities": {"rendah": 0.8, "sedang": 0.1, "tinggi": 0.1},
            "model_version": "test-only-low",
        },
    )
    response = post(client, token, payload)
    assert response.status_code == 200
    assert response.json["data"]["category"] == "rendah"
    assert "Pertahankan kebiasaan baik" in response.json["data"]["referral_message"]


def test_json_array_and_malformed_json(client, token):
    assert post(client, token, []).status_code == 400
    assert (
        client.post(
            "/screening",
            data="{",
            content_type="application/json",
            headers={"X-CSRFToken": token()},
        ).status_code
        == 400
    )


def test_web_assets_served_by_single_flask_server(app, client):
    from pathlib import Path

    assert Path(app.template_folder).as_posix().endswith("app/templates")
    assert Path(app.static_folder).as_posix().endswith("app/static")
    assert client.get("/static/css/global.css").status_code == 200
    assert client.get("/static/js/screening.js").status_code == 200
