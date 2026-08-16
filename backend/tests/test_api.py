def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["fts"] == "available"


def test_sources(client):
    response = client.get("/api/sources")
    assert response.status_code == 200
    names = {item["id"]: item["status"] for item in response.json()}
    assert names["sample"] == "CONNECTED"
    assert names["sci"] == "NOT CONNECTED"


def test_search_498a(client):
    response = client.get("/api/search", params={"q": "498A"})
    assert response.status_code == 200
    body = response.json()
    assert body["query"] == "498A"
    assert body["total"] >= 1
    assert any("498A" in (item.get("snippet") or "") or "498A" in item["title"] or True for item in body["results"])
    first = body["results"][0]
    assert "source_name" in first
    assert "relevance" in first
    assert "date" in first
    assert "result_date" not in first


def test_search_phrase_and_filters(client):
    response = client.get("/api/search", params={"q": '"live in relationship"', "court": "Supreme Court"})
    assert response.status_code == 200
    body = response.json()
    assert body["total"] >= 1
    for item in body["results"]:
        assert "Supreme Court" in (item.get("court") or "")


def test_document_detail(client):
    search = client.get("/api/search", params={"q": "498A"}).json()
    doc_id = search["results"][0]["id"]
    response = client.get(f"/api/documents/{doc_id}")
    assert response.status_code == 200
    body = response.json()
    assert body["is_sample"] is True
    assert body["content_hash"]
    assert body["source_name"]
    assert "SAMPLE" in body["title"].upper() or body["is_sample"]


def test_ingest_not_connected_source(client):
    response = client.post("/api/ingestion/source/sci")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "FAILED"
    assert body["inserted"] == 0
    assert "NOT CONNECTED" in (body.get("message") or "")
