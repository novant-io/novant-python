#
# Copyright (c) 2026, Novant LLC
# Licensed under the MIT License
#
# Unit tests for the findings endpoints. These stub _get and _post_csv so
# they do not hit the live API.
#

from novant import NovantClient
from novant.models import Finding, FindingList, Project

SAMPLE = {
    "proj_id": 4821,
    "currency": "USD",
    "findings": [
        {
            "id": "9f2c4e1a7b03d5e8",
            "inspector": "skyspark",
            "inspector_rule": "heat_cool",
            "month": "2026-11",
            "title": "Reheat open while cooling",
            "details": "Reheat valves at 80% on 6 of 23 days.",
            "recommendation": "Check the reheat valve actuators.",
            "zone_ids": [],
            "space_ids": [],
            "asset_ids": ["a.12", "a.13"],
            "source_ids": [],
            "minutes": 2280,
            "avoidable_cost": 15300,
            "created_at": "2026-11-03T06:00:12Z",
            "updated_at": "2026-11-28T06:00:09Z",
        },
        {
            "id": "4b7d0a96e21c58f3",
            "inspector": "claude",
            "inspector_rule": "office_overheating",
            "month": "2026-11",
            "title": "Office 3-12 above setpoint",
            "details": None,
            "recommendation": None,
            "zone_ids": [],
            "space_ids": ["sp.3"],
            "asset_ids": ["a.12"],
            "source_ids": [],
            "minutes": None,
            "avoidable_cost": None,
            "created_at": "2026-11-21T15:42:30Z",
            "updated_at": "2026-11-21T15:42:30Z",
        },
    ],
}


def _client(captured, resp=SAMPLE):
    client = NovantClient(api_key="x")
    def fake_get(path, params=None):
        captured["path"] = path
        captured["params"] = params
        return resp
    def fake_post_csv(path, csv_data, params=None):
        captured["path"] = path
        captured["csv"] = csv_data
        captured["params"] = params
        return {"proj_id": 4821, "status": "ok", "created": 1,
                "updated": 0, "unchanged": 0, "skipped": 0}
    client._get = fake_get
    client._post_csv = fake_post_csv
    return client


def test_findings_request_defaults():
    captured = {}
    res = _client(captured).findings()
    assert isinstance(res, FindingList)
    assert captured["path"] == "/findings"
    assert captured["params"] == {}


def test_findings_request_params():
    captured = {}
    _client(captured).findings(
        start_month="2025-12",
        end_month="2026-11",
        inspector="skyspark",
        inspector_rule="heat_cool",
        zone_ids=["z.1"],
        space_ids=["sp.3"],
        asset_ids=["a.12", "a.13"],
        source_ids=["s.2"],
    )
    assert captured["params"] == {
        "start_month": "2025-12",
        "end_month": "2026-11",
        "inspector": "skyspark",
        "inspector_rule": "heat_cool",
        "zone_ids": "z.1",
        "space_ids": "sp.3",
        "asset_ids": "a.12,a.13",
        "source_ids": "s.2",
    }


def test_findings_request_month():
    captured = {}
    _client(captured).findings(month="2026-11")
    assert captured["params"] == {"month": "2026-11"}


def test_findings_parse():
    res = _client({}).findings()
    assert res.proj_id == 4821
    assert res.currency == "USD"
    assert len(res) == 2
    assert [f.id for f in res] == ["9f2c4e1a7b03d5e8", "4b7d0a96e21c58f3"]

    f = res[0]
    assert isinstance(f, Finding)
    assert f.inspector == "skyspark"
    assert f.inspector_rule == "heat_cool"
    assert f.month == "2026-11"
    assert f.title == "Reheat open while cooling"
    assert f.recommendation == "Check the reheat valve actuators."
    assert f.asset_ids == ["a.12", "a.13"]
    assert f.zone_ids == []
    assert f.minutes == 2280
    assert f.avoidable_cost == 15300
    assert f.created_at == "2026-11-03T06:00:12Z"
    assert f.updated_at == "2026-11-28T06:00:09Z"

    g = res.finding("4b7d0a96e21c58f3")
    assert g.details is None
    assert g.recommendation is None
    assert g.minutes is None
    assert g.avoidable_cost is None
    assert g.space_ids == ["sp.3"]
    assert res.finding("nope") is None


def test_finding_missing_optional_fields():
    f = Finding._from_dict({
        "id": "x", "inspector": "abc", "inspector_rule": "r",
        "month": "2026-11", "title": "T",
    })
    assert f.details is None
    assert f.zone_ids == []
    assert f.space_ids == []
    assert f.asset_ids == []
    assert f.source_ids == []


def test_import_findings():
    captured = {}
    csv = "inspector,inspector_rule,month,title\nskyspark,heat_cool,2026-11,Reheat\n"
    res = _client(captured).import_findings(csv)
    assert captured["path"] == "/import/findings"
    assert captured["csv"] == csv
    assert captured["params"] == {}
    assert res["status"] == "ok"
    assert res["created"] == 1


def test_project_max_finding_years():
    base = {
        "proj_id": 4821, "proj_name": "Lumon", "area": 1000,
        "city": "Denver, CO", "tz": "Denver", "usage": 10, "capacity": 100,
        "max_trend_years": 3,
    }
    assert Project._from_dict(base).max_finding_years is None
    assert Project._from_dict({**base, "max_finding_years": 1}).max_finding_years == 1


def test_project_currency():
    base = {
        "proj_id": 4821, "proj_name": "Lumon", "area": 1000,
        "city": "Denver, CO", "tz": "Denver", "usage": 10, "capacity": 100,
        "max_trend_years": 3,
    }
    assert Project._from_dict(base).currency is None
    assert Project._from_dict({**base, "currency": "EUR"}).currency == "EUR"


def test_project_locale_temp_unit():
    base = {
        "proj_id": 4821, "proj_name": "Lumon", "area": 1000,
        "city": "Denver, CO", "tz": "Denver", "usage": 10, "capacity": 100,
        "max_trend_years": 3,
    }
    assert Project._from_dict(base).locale_temp_unit is None
    assert Project._from_dict({**base, "locale_temp_unit": "F"}).locale_temp_unit == "F"
