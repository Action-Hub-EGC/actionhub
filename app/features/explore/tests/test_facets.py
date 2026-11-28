"""Shareable facet URLs and server-side form state (#53)."""

import pytest
from bs4 import BeautifulSoup

pytestmark = pytest.mark.integration


def test_explore_get_prefills_every_filter_from_the_url(test_client):
    response = test_client.get(
        "/explore?query=security&author=Ada&start_date=2025-01-01&end_date=2025-12-31"
        "&tags=ci,security&publication_type=book&dataset_type=workflow&sorting=oldest"
        "&models_min=3&grade=A"
    )
    body = response.get_data(as_text=True)
    soup = BeautifulSoup(body, "html.parser")

    assert response.status_code == 200
    assert soup.find(id="active-filters") is not None
    assert soup.find("input", {"id": "query"})["value"] == "security"
    assert soup.find("input", {"id": "author"})["value"] == "Ada"
    assert soup.find("input", {"id": "start_date"})["value"] == "2025-01-01"
    assert soup.find("input", {"id": "end_date"})["value"] == "2025-12-31"
    assert soup.find("input", {"id": "tags"})["value"] == "ci,security"
    assert soup.find("option", {"value": "book"}).has_attr("selected")
    assert soup.find("option", {"value": "workflow"}).has_attr("selected")
    assert soup.find("input", {"name": "sorting", "value": "oldest"}).has_attr("checked")
    assert soup.find("input", {"id": "filter_models_min"})["value"] == "3"
    assert soup.find("option", {"value": "A"}).has_attr("selected")


def test_explore_get_without_parameters_shows_the_default_facet_state(test_client):
    soup = BeautifulSoup(test_client.get("/explore").get_data(as_text=True), "html.parser")

    assert soup.find(id="active-filters") is not None
    assert soup.find("option", {"value": "any"}).has_attr("selected")
    assert soup.find("input", {"name": "sorting", "value": "newest"}).has_attr("checked")
    assert soup.find("input", {"id": "filter_models_min"})["value"] == ""
