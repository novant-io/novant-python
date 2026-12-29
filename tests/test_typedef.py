#
# Copyright (c) 2026, Novant LLC
# Licensed under the MIT License
#
# Unit tests for the typedef endpoints. These stub _get so they do not
# hit the live API.
#

import pytest

from novant import NovantClient
from novant.models import Ontology, Typedef, TypedefProp, TypedefType

SAMPLE = {
    "types": [
        {"id": "elec.meter", "name": "Electric Meter", "desc": "A meter.",
         "service": "elec", "ontology": {"brick": "Electrical_Meter"}},
        {"id": "mech.ahu", "name": "Air Handling Unit", "desc": "An AHU.",
         "service": "mech", "ontology": {"brick": "AHU"}},
        {"id": "other", "name": "Other", "desc": "Anything else.",
         "ontology": {}},
    ],
    "props": [
        {"id": "manufacturer", "name": "Manufacturer", "type": "text",
         "on": ["*"], "desc": "Manufacturer."},
        {"id": "direction", "name": "Direction", "type": "text",
         "values": ["import", "export", "net"], "on": ["elec.*"],
         "desc": "Flow direction."},
        {"id": "cfm", "name": "CFM", "type": "number",
         "on": ["mech.ahu"], "desc": "Airflow."},
    ],
}

KINDS = ["zones", "spaces", "systems", "assets", "points"]


def _client(captured, proj_id=None):
    client = NovantClient(api_key="x", proj_id=proj_id)
    def fake(path, params=None):
        captured["path"] = path
        captured["params"] = params
        return SAMPLE
    client._get = fake
    return client


@pytest.mark.parametrize("kind", KINDS)
def test_typedef_request(kind):
    captured = {}
    res = getattr(_client(captured), f"typedef_{kind}")()
    assert isinstance(res, Typedef)
    assert captured["path"] == f"/typedef/{kind}"
    assert captured["params"] is None


@pytest.mark.parametrize("kind", KINDS)
def test_typedef_ignores_client_proj_id(kind):
    captured = {}
    getattr(_client(captured, proj_id=4821), f"typedef_{kind}")()
    assert captured["params"] is None


def test_typedef_parse():
    res = _client({}).typedef_assets()
    assert len(res) == 3
    assert [t.id for t in res] == ["elec.meter", "mech.ahu", "other"]
    t = res.type("elec.meter")
    assert isinstance(t, TypedefType)
    assert t.name == "Electric Meter"
    assert t.service == "elec"
    assert isinstance(t.ontology, Ontology)
    assert t.ontology.brick == "Electrical_Meter"
    assert res.type("other").service is None
    assert res.type("nope") is None

    p = res.prop("direction")
    assert isinstance(p, TypedefProp)
    assert p.type == "text"
    assert p.values == ["import", "export", "net"]
    assert p.on == ["elec.*"]
    assert res.prop("manufacturer").values is None
    assert res.prop("nope") is None


def test_typedef_zones_no_props():
    t = Typedef._from_dict({"types": SAMPLE["types"], "props": []})
    assert t.props == []
    assert t.props_for("elec.meter") == []


def test_prop_fits():
    res = Typedef._from_dict(SAMPLE)
    all_ = res.prop("manufacturer")
    pre  = res.prop("direction")
    exact = res.prop("cfm")
    assert all_.fits("anything")
    assert all_.fits(None)
    assert pre.fits("elec.meter")
    assert not pre.fits("mech.ahu")
    assert not pre.fits(None)
    assert exact.fits("mech.ahu")
    assert not exact.fits("mech.ahu_x")


def test_props_for():
    res = Typedef._from_dict(SAMPLE)
    assert [p.id for p in res.props_for("elec.meter")] == ["manufacturer", "direction"]
    assert [p.id for p in res.props_for("mech.ahu")]   == ["manufacturer", "cfm"]
    assert [p.id for p in res.props_for("other")]      == ["manufacturer"]
