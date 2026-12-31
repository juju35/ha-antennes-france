"""Tests for Mobile Antennas France."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLIENT_PATH = ROOT / "custom_components" / "antennes_france" / "client.py"


def _load_summarize():
    const_ns: dict = {}
    exec((ROOT / "custom_components" / "antennes_france" / "const.py").read_text(), const_ns)
    url = const_ns["ANFR_API_URL"]
    src = CLIENT_PATH.read_text().replace("from .const import ANFR_API_URL", f'ANFR_API_URL = "{url}"')
    ns: dict = {}
    exec(src, ns)
    return ns["summarize_antennas"], const_ns


def test_summarize_antennas() -> None:
    summarize, const_ns = _load_summarize()
    assert const_ns["DOMAIN"] == "antennes_france"
    res = summarize(
        [
            {"fields": {"generation": "5G", "adm_lb_nom": "ORANGE", "coordonnees": [48.118, -1.678]}},
            {"fields": {"generation": "4G", "adm_lb_nom": "FREE", "coordonnees": [48.125, -1.680]}},
        ],
        48.1173,
        -1.6778,
    )
    assert res["antennas_count"] == 2
    assert res["five_g_count"] == 1
    assert res["operators_count"] == 2
    assert res["nearest_distance_m"] is not None and res["nearest_distance_m"] < 200


def test_translations_and_manifest() -> None:
    manifest = json.loads((ROOT / "custom_components" / "antennes_france" / "manifest.json").read_text())
    assert manifest["domain"] == "antennes_france"
    assert len(list((ROOT / "custom_components" / "antennes_france" / "translations").glob("*.json"))) == 22
