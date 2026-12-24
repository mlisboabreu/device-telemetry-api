import pytest


@pytest.fixture()
def device_id(client, auth_headers):
    return client.post("/devices", json={"name": "sensor-01"}, headers=auth_headers).json()["id"]


def test_add_and_list_readings_newest_first(client, auth_headers, device_id):
    for t in (20.0, 21.5, 23.0):
        r = client.post(f"/devices/{device_id}/readings",
                        json={"temperature": t, "humidity": 50}, headers=auth_headers)
        assert r.status_code == 201

    readings = client.get(f"/devices/{device_id}/readings", headers=auth_headers).json()
    assert [x["temperature"] for x in readings] == [23.0, 21.5, 20.0]


def test_limit_query_param(client, auth_headers, device_id):
    for _ in range(5):
        client.post(f"/devices/{device_id}/readings",
                    json={"temperature": 20, "humidity": 50}, headers=auth_headers)
    r = client.get(f"/devices/{device_id}/readings?limit=2", headers=auth_headers)
    assert len(r.json()) == 2
    assert client.get(f"/devices/{device_id}/readings?limit=0", headers=auth_headers).status_code == 422


@pytest.mark.parametrize("payload", [
    {"temperature": 999, "humidity": 50},
    {"temperature": 20, "humidity": 101},
    {"temperature": 20},
])
def test_invalid_reading_is_rejected(client, auth_headers, device_id, payload):
    r = client.post(f"/devices/{device_id}/readings", json=payload, headers=auth_headers)
    assert r.status_code == 422


def test_summary_aggregates(client, auth_headers, device_id):
    for t, h in ((10, 40), (20, 50), (30, 60)):
        client.post(f"/devices/{device_id}/readings",
                    json={"temperature": t, "humidity": h}, headers=auth_headers)
    s = client.get(f"/devices/{device_id}/readings/summary", headers=auth_headers).json()
    assert s == {"count": 3, "avg_temperature": 20.0, "min_temperature": 10.0,
                 "max_temperature": 30.0, "avg_humidity": 50.0}


def test_summary_of_empty_device(client, auth_headers, device_id):
    s = client.get(f"/devices/{device_id}/readings/summary", headers=auth_headers).json()
    assert s["count"] == 0 and s["avg_temperature"] is None


def test_readings_of_unknown_device_return_404(client, auth_headers):
    r = client.post("/devices/999/readings", json={"temperature": 20, "humidity": 50}, headers=auth_headers)
    assert r.status_code == 404
