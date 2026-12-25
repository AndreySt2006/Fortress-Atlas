from sqlalchemy import text

from api.database import engine


def test_list_reads_coordinates_from_postgis(client, fortress_id):
    r = client.get("/api/kremlins")
    assert r.status_code == 200
    [item] = r.json()
    assert item["name"] == "Kazan Kremlin"
    assert item["location"] == {"lat": 55.7999, "lon": 49.1064}


def test_detail(client, fortress_id):
    r = client.get(f"/api/kremlins/{fortress_id}")
    assert r.status_code == 200
    assert r.json()["yearBuilt"] == 1552


def test_comment_requires_auth(client, fortress_id):
    r = client.post(f"/api/kremlins/{fortress_id}/comments", data={"text": "Hi"})
    assert r.status_code == 401


def test_comment_is_saved_to_db(client, token, fortress_id):
    r = client.post(
        f"/api/kremlins/{fortress_id}/comments",
        data={"text": "Beautiful walls"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 201

    comments = client.get(f"/api/kremlins/{fortress_id}/comments").json()
    assert [c["text"] for c in comments] == ["Beautiful walls"]

    with engine.connect() as conn:
        count = conn.execute(text("SELECT comments_count FROM fortresses WHERE id = :id"), {"id": fortress_id}).scalar()
    assert count == 1
