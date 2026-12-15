import json
import urllib.error
import urllib.request

import pytest

BASE_API = "http://127.0.0.1:8008"
BASE_UI = "http://127.0.0.1:8009/"


def get(path, base=BASE_API, timeout=20):
    try:
        with urllib.request.urlopen(base + path, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
        pytest.skip(f"Local national database service is unavailable: {exc}")


def test_wapor_admin_series_all_components():
    for component in ("AETI", "E", "I", "T"):
        data = get(f"/api/wapor/admin-series?level=ADM1&code=SYR.012&component={component}")["data"]
        assert data["count"] == 84
        assert data["rows"][0]["month"] == "2018-01"
        assert data["rows"][-1]["month"] == "2024-12"


def test_wapor_admin_series_levels():
    for level, code in (("ADM1", "SYR.012"), ("ADM2", "SYR.012.001"), ("ADM3", "SYR.012.001.001")):
        data = get(f"/api/wapor/admin-series?level={level}&code={code}&component=T")["data"]
        assert data["count"] == 84
        assert data["rows"][0]["month"] == "2018-01"


def test_provenance_lineage_governance_endpoints():
    for path in ("/api/provenance", "/api/lineage", "/api/governance"):
        data = get(path)["data"]
        assert data is not None


def test_static_ui_contains_wapor_admin_panel():
    try:
        with urllib.request.urlopen(BASE_UI, timeout=10) as response:
            html = response.read().decode("utf-8")
            assert response.status == 200
            assert "waporAdminSeriesPanel" in html
            assert "loadWaporAdminSeries" in html
            assert "exportWaporAdminSeriesCsv" in html
    except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
        pytest.skip(f"Local national database UI is unavailable: {exc}")
