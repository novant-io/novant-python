#
# Copyright (c) 2026, Novant LLC
# Licensed under the MIT License
#
# Unit tests for model parsing. These stub _get so they do not hit the
# live API.
#

from novant import NovantClient
from novant.models import (
    OrgProject, Point, PointValue, Project, Source, Space, Asset, Zone,
    EnumState, SourceMapList, System, SystemList,
)


def _client(resp, captured=None):
    client = NovantClient(api_key="x")
    def fake(path, params=None):
        if captured is not None:
            captured["path"] = path
            captured["params"] = params
        return resp
    client._get = fake
    return client


PROJ = {
    "proj_id": 4821, "proj_name": "Lumon", "area": 1000,
    "city": "Denver, CO", "tz": "Denver", "usage": 10, "capacity": 100,
    "max_trend_years": 3,
}


def test_project_access():
    for access, edit, control in [
        ("read", False, False),
        ("edit", True, False),
        ("control", True, True),
    ]:
        p = Project._from_dict({**PROJ, "access": access})
        assert p.access == access
        assert p.can_edit is edit
        assert p.can_control is control


def test_project_access_missing_defaults_read():
    p = Project._from_dict(PROJ)
    assert p.access == "read"
    assert p.can_edit is False


def test_org_project_access():
    p = OrgProject._from_dict({
        "proj_id": 1, "proj_name": "x", "city": "c", "tz": "t",
        "access": "edit",
    })
    assert p.access == "edit"
    assert p.can_edit is True
    assert p.can_control is False


SOURCE_MAPS = {
    "proj_id": 4821,
    "source_maps": [
        {
            "id": "sm.1",
            "name": "VAV Map",
            "type": "bacnet",
            "vendor": "ALC",
            "num_bound": 12,
            "points": [
                {"id": 1, "name": "ZN-T", "type": "zone_air_temp_sensor",
                 "addr": "ai.1", "kind": "number", "unit": "°F",
                 "desc": "Zone Temp", "writable": False},
                {"id": 2, "name": "OCC", "type": "occ_mode_cmd",
                 "addr": "msv.2", "kind": "enum", "enum": "occ,unocc",
                 "enum_states": [{"name": "occ", "val": 1},
                                 {"name": "unocc", "val": 2}],
                 "mode": "occ", "phase": "a", "writable": True},
            ],
        },
        {"id": "sm.2", "name": "Empty", "type": "modbus", "num_bound": 0,
         "points": []},
    ],
}


def test_source_maps_request():
    captured = {}
    res = _client(SOURCE_MAPS, captured).source_maps(source_map_ids=["sm.1", "sm.2"])
    assert captured["path"] == "/source-maps"
    assert captured["params"]["source_map_ids"] == "sm.1,sm.2"
    assert isinstance(res, SourceMapList)


def test_source_maps_parse():
    res = _client(SOURCE_MAPS).source_maps()
    assert res.proj_id == 4821
    assert len(res) == 2
    m = res.source_map("sm.1")
    assert m.vendor == "ALC"
    assert m.model is None
    assert m.num_bound == 12
    assert len(m) == 2
    assert m.point(1).id == 1
    assert m.point(1).desc == "Zone Temp"
    assert m.point(1).props == {}
    assert m.point(1).enum_states is None
    assert m.point("1") is None
    p2 = m.point(2)
    assert p2.writable is True
    assert p2.enum == "occ,unocc"
    assert p2.enum_states == [EnumState(val=1, name="occ"),
                              EnumState(val=2, name="unocc")]
    assert p2.props == {"mode": "occ", "phase": "a"}
    assert res.source_map("nope") is None
    assert len(res.source_map("sm.2")) == 0


def test_point_props():
    p = Point._from_dict({
        "id": "s.1.2", "name": "SAT-SP", "type": "supply_air_temp_sp",
        "addr": "av.2", "kind": "number", "unit": "°F", "desc": "Setpoint",
        "schedule": "occ", "limit": "max", "stage": "2",
        "writable": True, "ontology": {"brick": "x"},
    })
    assert p.desc == "Setpoint"
    assert p.props == {"schedule": "occ", "limit": "max", "stage": "2"}
    # props are not duplicated as attributes
    assert not hasattr(p, "schedule")
    assert not hasattr(p, "limit")
    assert not hasattr(p, "mode")


def test_point_props_nested():
    # a nested props object from the API is kept and merged
    p = Point._from_dict({
        "id": "s.1.2", "name": "x", "type": "t", "addr": "av.2",
        "kind": "num", "writable": False,
        "props": {"phase": "l1"}, "mode": "cooling",
    })
    assert p.props == {"phase": "l1", "mode": "cooling"}


def test_ontology_dbo():
    from novant.models import Ontology
    o = Ontology._from_dict({"brick": "AHU", "dbo": "AHU_STANDARD"})
    assert o.dbo == "AHU_STANDARD"
    assert Ontology._from_dict({"brick": "AHU"}).dbo is None


def test_point_value_levels():
    v = PointValue._from_dict({
        "id": "s.1.2", "val": 72.0, "status": "ok",
        "effective_level": 8,
        "levels": [
            {"level": 8, "val": 72.0, "who": "api", "expires": "2026-11-26T12:00:00Z"},
            {"level": 16, "val": 70.0, "who": "external"},
        ],
    })
    assert v.effective_level == 8
    assert len(v.levels) == 2
    assert v.levels[0].who == "api"
    assert v.levels[0].expires == "2026-11-26T12:00:00Z"
    assert v.levels[1].level == 16
    assert v.levels[1].expires is None
    assert v.err_code is None


def test_point_value_fault():
    v = PointValue._from_dict({"id": "s.1.2", "val": "na", "status": "fault",
                               "err_code": "timeout"})
    assert v.err_code == "timeout"
    assert v.levels == []
    assert v.effective_level is None


def test_space_parent_zone_ids():
    s = Space._from_dict({
        "id": "sp.2", "name": "Room 101", "type": "room",
        "parent_space_id": "sp.1", "parent_zone_ids": ["z.1", "z.2"],
        "fed_by_asset_ids": ["a.3"],
    })
    assert s.parent_zone_ids == ["z.1", "z.2"]
    assert s.fed_by_asset_ids == ["a.3"]


def test_space_fed_by_system_ids():
    s = Space._from_dict({"id": "sp.79", "name": "Lobby", "type": "room",
                          "fed_by_system_ids": ["sys.1"]})
    assert s.fed_by_system_ids == ["sys.1"]
    s = Space._from_dict({"id": "sp.2", "name": "Room 101", "type": "room"})
    assert s.fed_by_system_ids == []


def test_asset_relationships():
    a = Asset._from_dict({
        "id": "a.3", "name": "VAV-1", "type": "vav",
        "parent_space_id": "sp.2", "parent_zone_ids": ["z.1"],
        "parent_system_ids": ["sys.4"],
        "fed_by_asset_ids": ["a.1"], "fed_by_system_ids": ["sys.1"],
    })
    assert a.parent_space_id == "sp.2"
    assert a.parent_zone_ids == ["z.1"]
    assert a.parent_system_ids == ["sys.4"]
    assert a.fed_by_asset_ids == ["a.1"]
    assert a.fed_by_system_ids == ["sys.1"]


def test_asset_systems_missing_default_empty():
    a = Asset._from_dict({"id": "a.3", "name": "VAV-1", "type": "vav"})
    assert a.parent_system_ids == []
    assert a.fed_by_system_ids == []


# trimmed from the STM sample in the systems spec
SYSTEMS = {
    "proj_id": 56714,
    "currency": "USD",
    "systems": [
        {
            "id": "sys.1", "name": "Hot Water", "type": "water",
            "feeds_system_ids": ["sys.4"],
            "feeds_space_ids": ["sp.79"],
            "props": {"fluid_loop": "hot_water"},
            "ontology": {"brick": "Hot_Water_System",
                         "haystack": "hot,water,system"},
            "assets": [
                {"id": "a.35", "name": "L-HWP-1", "type": "mech.pump",
                 "parent_system_ids": ["sys.1"],
                 "fed_by_asset_ids": ["a.34"], "props": {},
                 "ontology": {"brick": "Pump"}},
                {"id": "a.50", "name": "L-HRC-1", "type": "mech.chiller",
                 "parent_system_ids": ["sys.1", "sys.4"], "props": {},
                 "ontology": {"brick": "Chiller"}},
            ],
        },
        {
            "id": "sys.4", "name": "L-AC-1", "type": "air",
            "fed_by_system_ids": ["sys.1"],
            "props": {},
            "ontology": {"brick": "Air_System", "haystack": "air,system"},
            "assets": [
                {"id": "a.50", "name": "L-HRC-1", "type": "mech.chiller",
                 "parent_system_ids": ["sys.1", "sys.4"], "props": {},
                 "ontology": {"brick": "Chiller"}},
            ],
        },
        {
            "id": "sys.9", "name": "District Steam", "type": "steam",
            "props": {}, "ontology": {"brick": "Steam_System"},
            "assets": [],
        },
    ],
    "unassigned_assets": [
        {"id": "a.44", "name": "L-RA-1", "type": "mech.duct",
         "props": {"air_stream": "return"}, "ontology": {"brick": "Duct"}},
    ],
}


def test_systems_request():
    captured = {}
    _client(SYSTEMS, captured).systems(system_ids=["sys.1", "sys.4"])
    assert captured["path"] == "/systems"
    assert captured["params"] == {"system_ids": "sys.1,sys.4"}


def test_systems_parse():
    res = _client(SYSTEMS).systems()
    assert isinstance(res, SystemList)
    assert res.proj_id == 56714
    assert res.currency == "USD"
    assert len(res) == 3

    hw = res.system("sys.1")
    assert isinstance(hw, System)
    assert hw.name == "Hot Water"
    assert hw.type == "water"
    assert hw.props == {"fluid_loop": "hot_water"}
    assert hw.ontology.brick == "Hot_Water_System"
    assert hw.feeds_system_ids == ["sys.4"]
    assert hw.feeds_space_ids == ["sp.79"]
    assert hw.fed_by_system_ids == []
    assert len(hw) == 2
    assert isinstance(hw[0], Asset)
    assert hw.asset("a.35").fed_by_asset_ids == ["a.34"]
    assert hw.asset("a.44") is None

    ac = res.system("sys.4")
    assert ac.fed_by_system_ids == ["sys.1"]
    assert ac.feeds_system_ids == []
    assert res.system("nope") is None

    # a system may have no assets
    assert len(res.system("sys.9")) == 0

    # asset lookup spans systems and unassigned
    assert res.asset("a.50").parent_system_ids == ["sys.1", "sys.4"]
    assert res.asset("a.44").name == "L-RA-1"
    assert res.asset("nope") is None
    assert [a.id for a in res.unassigned_assets] == ["a.44"]


def test_systems_filtered_omits_unassigned():
    resp = {k: v for k, v in SYSTEMS.items() if k != "unassigned_assets"}
    res = _client(resp).systems(system_ids=["sys.1"])
    assert res.unassigned_assets == []


def test_zone_parent_zone_id():
    z = Zone._from_dict({"id": "z.2", "name": "Sub", "type": "hvac",
                         "parent_zone_id": "z.1"})
    assert z.parent_zone_id == "z.1"


def test_source_fields():
    s = Source._from_dict({
        "id": "s.7", "name": "VAV-1", "type": "bacnet", "addr": "10.0.0.5",
        "device_id": 1001, "group": "Floor 1", "vendor": "ALC",
        "model": "SE6104", "version": "6.0", "firmware": "1.2",
        "desc": "desc", "enabled": True, "bound": True,
        "source_map_id": "sm.1", "node_id": "NV1234",
        "parent_asset_id": "a.3", "target_poll_freq": 60,
        "trend_interval": 900,
    })
    assert s.group == "Floor 1"
    assert s.version == "6.0"
    assert s.firmware == "1.2"
    assert s.desc == "desc"
    assert s.source_map_id == "sm.1"
    assert s.node_id == "NV1234"
    assert s.target_poll_freq == 60
    assert s.trend_interval == 900
