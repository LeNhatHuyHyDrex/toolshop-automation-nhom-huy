"""API - products: health check, JSON contract, data-driven search, 4xx codes (spec 3.5).

Run:  pytest tests/api/test_products_api.py -v
"""
import json
from pathlib import Path

import pytest

pytestmark = [pytest.mark.api, pytest.mark.regression]

DATA_FILE = Path(__file__).parents[2] / "data" / "search_keywords.json"
KEYWORDS = json.loads(DATA_FILE.read_text(encoding="utf-8"))


@pytest.mark.smoke
def test_status_endpoint_returns_toolshop(api):
    """Goal: API service health check.
    Precondition: none.
    Expected: 200 status code and app_name 'Toolshop'."""
    response = api.get("/status")
    assert response.status == 200, response.text()
    assert response.json()["app_name"] == "Toolshop"


def test_products_first_page_has_pagination_and_product_shape(api):
    """Goal: contract of GET /products.
    Precondition: none.
    Expected: keys current_page/data/per_page/total/last_page, 0 < len(data) <= per_page,
    every product has id (str or int), a non-empty name and a price > 0."""
    response = api.get("/products", params={"page": 1})
    assert response.status == 200, response.text()
    body = response.json()
    for key in ("current_page", "data", "per_page", "total", "last_page"):
        assert key in body, f"missing key {key}"
    assert 0 < len(body["data"]) <= body["per_page"]
    for product in body["data"]:
        assert isinstance(product["id"], (str, int))
        assert isinstance(product["name"], str) and product["name"].strip()
        assert isinstance(product["price"], (int, float)) and product["price"] > 0


@pytest.mark.parametrize("case", KEYWORDS, ids=[c["keyword"] for c in KEYWORDS])
def test_search_api_returns_only_matching_names(api, case):
    """Goal: GET /products/search?q=... filters by name.
    Precondition: none.
    Expected: at least one result and every name contains the keyword."""
    response = api.get("/products/search", params={"q": case["keyword"]})
    assert response.status == 200, response.text()
    names = [p["name"] for p in response.json()["data"]]
    assert names, f"no results for {case['keyword']}"
    assert all(case["must_contain"] in n.lower() for n in names), names


@pytest.mark.parametrize("path, expected", [("/users/me", 401), ("/products/does-not-exist", 404)])
def test_protected_or_missing_resource_returns_4xx(api, path, expected):
    """Goal: unauthorized or missing resources return proper 4xx codes.
    Precondition: none (no auth header sent).
    Expected: 401 for /users/me and 404 for /products/does-not-exist."""
    response = api.get(path)
    assert response.status == expected, response.text()
