from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_assess_smoke():
    payload = {
        "chip_node": 7,
        "scenario": {
            "events": [
                {"event_type": "earthquake", "country": "TWN", "severity": 4},
                {"event_type": "export-control", "country": "USA", "severity": 3},
            ],
            "mitigations_active": ["inventory_buffer_90d"],
        },
    }
    r = client.post("/assess", json=payload)
    assert r.status_code == 200
    body = r.json()
    assert body["leadtime_days"] >= 0
    assert "disclaimer" in body
    assert isinstance(body["mitigations"], list)


def test_data_generator_deterministic():
    from chip_fab.data import make_fabs, make_events

    a = make_fabs(n_fabs=200, seed=1)
    b = make_fabs(n_fabs=200, seed=1)
    assert (a == b).all().all()
    e1 = make_events(n_events=200, seed=2)
    e2 = make_events(n_events=200, seed=2)
    assert (e1 == e2).all().all()
