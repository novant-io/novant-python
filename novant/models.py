#
# Copyright (c) 2026, Novant LLC
# Licensed under the MIT License
#
# History:
#   9 Mar 2026  Andy Frank  Creation
#

import datetime

from dataclasses import dataclass, field
from typing import Any, Optional

#############################################################################
# Ontology
#############################################################################

@dataclass
class Ontology:
    """Ontology classification for an entity."""
    brick: Optional[str] = None
    haystack: Optional[str] = None
    vbis: Optional[str] = None
    rec: Optional[str] = None
    dbo: Optional[str] = None

    @classmethod
    def _from_dict(cls, d):
        if d is None:
            return None
        return cls(
            brick=d.get("brick"),
            haystack=d.get("haystack"),
            vbis=d.get("vbis"),
            rec=d.get("rec"),
            dbo=d.get("dbo"),
        )

#############################################################################
# EnumState
#############################################################################

@dataclass
class EnumState:
    """Enumeration state for a point."""
    val: int
    name: str

    @classmethod
    def _from_dict(cls, d):
        return cls(val=d["val"], name=d["name"])

#############################################################################
# Project
#############################################################################

@dataclass
class Project:
    """Project metadata."""
    proj_id: int
    proj_name: str
    area: int
    city: str
    tz: str
    usage: int
    capacity: int
    max_trend_years: int
    max_finding_years: Optional[int] = None
    currency: Optional[str] = None   # ISO 4217 code, e.g. "USD"
    access: str = "read"   # "read", "edit", or "control"
    # preferred display unit, "F" or "C"; point values are not converted
    locale_temp_unit: Optional[str] = None

    @property
    def can_edit(self):
        """True if the API key may modify project data (imports, explorer)."""
        return _access_can_edit(self.access)

    @property
    def can_control(self):
        """True if the API key may write to equipment (write, scenes, schedules)."""
        return self.access == "control"

    @classmethod
    def _from_dict(cls, d):
        return cls(
            proj_id=d["proj_id"],
            proj_name=d["proj_name"],
            area=d["area"],
            city=d["city"],
            tz=d["tz"],
            usage=d["usage"],
            capacity=d["capacity"],
            max_trend_years=d["max_trend_years"],
            max_finding_years=d.get("max_finding_years"),
            currency=d.get("currency"),
            access=d.get("access", "read"),
            locale_temp_unit=d.get("locale_temp_unit"),
        )

def _access_can_edit(access):
    return access in ("edit", "control")

#############################################################################
# OrgProject / OrgProjectList
#############################################################################

@dataclass
class OrgProject:
    """Project summary from the org projects endpoint."""
    proj_id: int
    proj_name: str
    city: str
    tz: str
    area: Optional[int] = None
    access: str = "read"   # "read", "edit", or "control"

    @property
    def can_edit(self):
        """True if the API key may modify project data (imports, explorer)."""
        return _access_can_edit(self.access)

    @property
    def can_control(self):
        """True if the API key may write to equipment (write, scenes, schedules)."""
        return self.access == "control"

    @classmethod
    def _from_dict(cls, d):
        return cls(
            proj_id=d["proj_id"],
            proj_name=d["proj_name"],
            city=d["city"],
            tz=d["tz"],
            area=d.get("area"),
            access=d.get("access", "read"),
        )

@dataclass
class OrgProjectList:
    """Response from the org projects endpoint."""
    projects: list[OrgProject]

    def __iter__(self):
        return iter(self.projects)

    def __getitem__(self, i):
        return self.projects[i]

    def __len__(self):
        return len(self.projects)

    def project(self, proj_id):
        """Lookup a project by id.

        Args:
            proj_id: project id int

        Returns:
            OrgProject or None if not found
        """
        for p in self.projects:
            if p.proj_id == proj_id:
                return p
        return None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            projects=[OrgProject._from_dict(p) for p in d["projects"]],
        )

#############################################################################
# Asset
#############################################################################

@dataclass
class Asset:
    """A project asset.

    What feeds an asset is split across two fields: `fed_by_asset_ids`
    for single pieces of equipment, and `fed_by_system_ids` for systems
    that feed it as a whole. Read both: once a project's systems are set
    up, a VAV lists the Hot Water system rather than each pump.
    """
    id: str
    name: str
    type: str
    parent_space_id: Optional[str] = None
    parent_zone_ids: list[str] = field(default_factory=list)
    parent_system_ids: list[str] = field(default_factory=list)
    fed_by_asset_ids: list[str] = field(default_factory=list)
    fed_by_system_ids: list[str] = field(default_factory=list)
    props: Optional[dict] = None
    ontology: Optional[Ontology] = None
    source_ids: list[str] = field(default_factory=list)

    @classmethod
    def _from_dict(cls, d):
        return cls(
            id=d["id"],
            name=d["name"],
            type=d["type"],
            parent_space_id=d.get("parent_space_id"),
            parent_zone_ids=d.get("parent_zone_ids", []),
            parent_system_ids=d.get("parent_system_ids", []),
            fed_by_asset_ids=d.get("fed_by_asset_ids", []),
            fed_by_system_ids=d.get("fed_by_system_ids", []),
            props=d.get("props"),
            ontology=Ontology._from_dict(d.get("ontology")),
            source_ids=d.get("source_ids", []),
        )

@dataclass
class AssetList:
    """Response from the assets endpoint."""
    proj_id: int
    currency: str
    assets: list[Asset]

    def __iter__(self):
        return iter(self.assets)

    def __getitem__(self, i):
        return self.assets[i]

    def __len__(self):
        return len(self.assets)

    def asset(self, id):
        """Lookup an asset by id.

        Args:
            id: asset id string

        Returns:
            Asset or None if not found
        """
        for a in self.assets:
            if a.id == id:
                return a
        return None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            proj_id=d["proj_id"],
            currency=d["currency"],
            assets=[Asset._from_dict(a) for a in d["assets"]],
        )

#############################################################################
# Space
#############################################################################

@dataclass
class Space:
    """A building space.

    As on assets, what feeds a space is split across `fed_by_asset_ids`
    and `fed_by_system_ids`; read both.
    """
    id: str
    name: str
    type: str
    parent_space_id: Optional[str] = None
    parent_zone_ids: list[str] = field(default_factory=list)
    contains_asset_ids: list[str] = field(default_factory=list)
    fed_by_asset_ids: list[str] = field(default_factory=list)
    fed_by_system_ids: list[str] = field(default_factory=list)
    props: Optional[dict] = None
    ontology: Optional[Ontology] = None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            id=d["id"],
            name=d["name"],
            type=d["type"],
            parent_space_id=d.get("parent_space_id"),
            parent_zone_ids=d.get("parent_zone_ids", []),
            contains_asset_ids=d.get("contains_asset_ids", []),
            fed_by_asset_ids=d.get("fed_by_asset_ids", []),
            fed_by_system_ids=d.get("fed_by_system_ids", []),
            props=d.get("props"),
            ontology=Ontology._from_dict(d.get("ontology")),
        )

@dataclass
class SpaceList:
    """Response from the spaces endpoint."""
    proj_id: int
    spaces: list[Space]

    def __iter__(self):
        return iter(self.spaces)

    def __getitem__(self, i):
        return self.spaces[i]

    def __len__(self):
        return len(self.spaces)

    def space(self, id):
        """Lookup a space by id.

        Args:
            id: space id string

        Returns:
            Space or None if not found
        """
        for s in self.spaces:
            if s.id == id:
                return s
        return None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            proj_id=d["proj_id"],
            spaces=[Space._from_dict(s) for s in d["spaces"]],
        )

#############################################################################
# Zone
#############################################################################

@dataclass
class Zone:
    """A thermal or control zone."""
    id: str
    name: str
    type: str
    parent_zone_id: Optional[str] = None
    fed_by_asset_ids: list[str] = field(default_factory=list)
    feeds_space_ids: list[str] = field(default_factory=list)
    ontology: Optional[Ontology] = None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            id=d["id"],
            name=d["name"],
            type=d["type"],
            parent_zone_id=d.get("parent_zone_id"),
            fed_by_asset_ids=d.get("fed_by_asset_ids", []),
            feeds_space_ids=d.get("feeds_space_ids", []),
            ontology=Ontology._from_dict(d.get("ontology")),
        )

@dataclass
class ZoneList:
    """Response from the zones endpoint."""
    proj_id: int
    zones: list[Zone]

    def __iter__(self):
        return iter(self.zones)

    def __getitem__(self, i):
        return self.zones[i]

    def __len__(self):
        return len(self.zones)

    def zone(self, id):
        """Lookup a zone by id.

        Args:
            id: zone id string

        Returns:
            Zone or None if not found
        """
        for z in self.zones:
            if z.id == id:
                return z
        return None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            proj_id=d["proj_id"],
            zones=[Zone._from_dict(z) for z in d["zones"]],
        )

#############################################################################
# System
#############################################################################

@dataclass
class System:
    """A group of assets that work together, i.e. a hot water plant, or an
    AHU and its VAVs. A zone is an area; a system is the equipment.

    `assets` are full records, as returned by assets(). What feeds a
    system and what it feeds are looked up from its assets and spaces;
    `fed_by_system_ids` and `feeds_system_ids` never include the system
    itself. Following fed-by links may loop, so do not assume it ends.
    """
    id: str
    name: str
    type: str                                # air, water, steam, ...
    fed_by_system_ids: list[str] = field(default_factory=list)
    feeds_system_ids: list[str] = field(default_factory=list)
    feeds_space_ids: list[str] = field(default_factory=list)
    props: dict = field(default_factory=dict)
    ontology: Optional[Ontology] = None
    assets: list[Asset] = field(default_factory=list)

    def __iter__(self):
        return iter(self.assets)

    def __getitem__(self, i):
        return self.assets[i]

    def __len__(self):
        return len(self.assets)

    def asset(self, id):
        """Lookup an asset in this system by id.

        Args:
            id: asset id string

        Returns:
            Asset or None if not found
        """
        for a in self.assets:
            if a.id == id:
                return a
        return None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            id=d["id"],
            name=d["name"],
            type=d["type"],
            fed_by_system_ids=d.get("fed_by_system_ids", []),
            feeds_system_ids=d.get("feeds_system_ids", []),
            feeds_space_ids=d.get("feeds_space_ids", []),
            props=d.get("props") or {},
            ontology=Ontology._from_dict(d.get("ontology")),
            assets=[Asset._from_dict(a) for a in d.get("assets", [])],
        )

@dataclass
class SystemList:
    """Response from the systems endpoint: the building, by system.

    An asset in two systems is listed in full under both, so key assets
    by id when counting or caching them. `unassigned_assets` lists the
    assets in no system; it is empty when the request filtered by
    system_ids, since the response is then not the whole building.
    """
    proj_id: int
    currency: str
    systems: list[System]
    unassigned_assets: list[Asset] = field(default_factory=list)

    def __iter__(self):
        return iter(self.systems)

    def __getitem__(self, i):
        return self.systems[i]

    def __len__(self):
        return len(self.systems)

    def system(self, id):
        """Lookup a system by id.

        Args:
            id: system id string

        Returns:
            System or None if not found
        """
        for s in self.systems:
            if s.id == id:
                return s
        return None

    def asset(self, id):
        """Lookup an asset by id, in any system or unassigned.

        Args:
            id: asset id string

        Returns:
            Asset or None if not found
        """
        for s in self.systems:
            a = s.asset(id)
            if a is not None:
                return a
        for a in self.unassigned_assets:
            if a.id == id:
                return a
        return None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            proj_id=d["proj_id"],
            currency=d["currency"],
            systems=[System._from_dict(s) for s in d["systems"]],
            unassigned_assets=[
                Asset._from_dict(a) for a in d.get("unassigned_assets", [])
            ],
        )

#############################################################################
# Source
#############################################################################

@dataclass
class Source:
    """A data source."""
    id: str
    name: str
    type: str
    addr: Optional[str] = None
    device_id: Optional[int] = None
    group: Optional[str] = None
    vendor: Optional[str] = None
    model: Optional[str] = None
    version: Optional[str] = None
    firmware: Optional[str] = None
    desc: Optional[str] = None
    enabled: bool = False
    bound: bool = False
    source_map_id: Optional[str] = None
    node_id: Optional[str] = None
    parent_asset_id: Optional[str] = None
    target_poll_freq: Optional[int] = None   # seconds
    trend_interval: Optional[int] = None     # seconds

    @classmethod
    def _from_dict(cls, d):
        return cls(
            id=d["id"],
            name=d["name"],
            type=d["type"],
            addr=d.get("addr"),
            device_id=d.get("device_id"),
            group=d.get("group"),
            vendor=d.get("vendor"),
            model=d.get("model"),
            version=d.get("version"),
            firmware=d.get("firmware"),
            desc=d.get("desc"),
            enabled=d.get("enabled", False),
            bound=d.get("bound", False),
            source_map_id=d.get("source_map_id"),
            node_id=d.get("node_id"),
            parent_asset_id=d.get("parent_asset_id"),
            target_poll_freq=d.get("target_poll_freq"),
            trend_interval=d.get("trend_interval"),
        )

@dataclass
class SourceList:
    """Response from the sources endpoint."""
    proj_id: int
    sources: list[Source]

    def __iter__(self):
        return iter(self.sources)

    def __getitem__(self, i):
        return self.sources[i]

    def __len__(self):
        return len(self.sources)

    def source(self, id):
        """Lookup a source by id.

        Args:
            id: source id string

        Returns:
            Source or None if not found
        """
        for s in self.sources:
            if s.id == id:
                return s
        return None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            proj_id=d["proj_id"],
            sources=[Source._from_dict(s) for s in d["sources"]],
        )

#############################################################################
# Point props
#############################################################################

# Base point fields; any other key on a point is a point prop.
_POINT_BASE_KEYS = frozenset([
    "id", "name", "type", "addr", "kind", "writable", "unit", "desc",
    "enum", "enum_states", "ontology",
])

def _point_props(d):
    """Collect point props, which the API returns as top-level keys. If the
    API returns a nested `props` object itself, it is kept."""
    props = dict(d.get("props") or {})
    for k, v in d.items():
        if k != "props" and k not in _POINT_BASE_KEYS:
            props[k] = v
    return props

#############################################################################
# SourceMap
#############################################################################

@dataclass
class SourceMapPoint:
    """A point template within a source map.

    The id is local to the map: point 2 in a map is "s.7.2" on bound
    source "s.7".
    """
    id: int
    name: str
    type: str
    addr: str
    kind: str
    writable: bool
    unit: Optional[str] = None
    desc: Optional[str] = None
    enum: Optional[str] = None
    enum_states: Optional[list[EnumState]] = None   # resolved from map type
    props: dict = field(default_factory=dict)

    @classmethod
    def _from_dict(cls, d):
        enum_states = None
        if d.get("enum_states"):
            enum_states = [EnumState._from_dict(e) for e in d["enum_states"]]
        return cls(
            id=d["id"],
            name=d["name"],
            type=d["type"],
            addr=d["addr"],
            kind=d["kind"],
            writable=d["writable"],
            unit=d.get("unit"),
            desc=d.get("desc"),
            enum=d.get("enum"),
            enum_states=enum_states,
            props=_point_props(d),
        )

@dataclass
class SourceMap:
    """A source map: a point template shared by every bound source."""
    id: str
    name: str
    type: str
    vendor: Optional[str] = None
    model: Optional[str] = None
    desc: Optional[str] = None
    num_bound: int = 0
    points: list[SourceMapPoint] = field(default_factory=list)

    def __iter__(self):
        return iter(self.points)

    def __getitem__(self, i):
        return self.points[i]

    def __len__(self):
        return len(self.points)

    def point(self, id):
        """Lookup a point by its local id.

        Args:
            id: local point id int (i.e.: 2)

        Returns:
            SourceMapPoint or None if not found
        """
        for p in self.points:
            if p.id == id:
                return p
        return None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            id=d["id"],
            name=d["name"],
            type=d["type"],
            vendor=d.get("vendor"),
            model=d.get("model"),
            desc=d.get("desc"),
            num_bound=d.get("num_bound", 0),
            points=[SourceMapPoint._from_dict(p) for p in d.get("points", [])],
        )

@dataclass
class SourceMapList:
    """Response from the source maps endpoint."""
    proj_id: int
    source_maps: list[SourceMap]

    def __iter__(self):
        return iter(self.source_maps)

    def __getitem__(self, i):
        return self.source_maps[i]

    def __len__(self):
        return len(self.source_maps)

    def source_map(self, id):
        """Lookup a source map by id.

        Args:
            id: source map id string

        Returns:
            SourceMap or None if not found
        """
        for m in self.source_maps:
            if m.id == id:
                return m
        return None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            proj_id=d["proj_id"],
            source_maps=[SourceMap._from_dict(m) for m in d["source_maps"]],
        )

#############################################################################
# Point
#############################################################################

@dataclass
class Point:
    """A sensor or control point.

    Point props (schedule, mode, limit, phase, ...) are in `props`, keyed by
    prop id; only props set on the point are present. Use typedef_points()
    to list every prop and its allowed values.
    """
    id: str
    name: str
    type: str
    addr: str
    kind: str
    writable: bool
    unit: Optional[str] = None
    desc: Optional[str] = None
    enum: Optional[str] = None
    enum_states: Optional[list[EnumState]] = None
    ontology: Optional[Ontology] = None
    props: dict = field(default_factory=dict)

    @classmethod
    def _from_dict(cls, d):
        enum_states = None
        if d.get("enum_states"):
            enum_states = [EnumState._from_dict(e) for e in d["enum_states"]]
        return cls(
            id=d["id"],
            name=d["name"],
            type=d["type"],
            addr=d["addr"],
            kind=d["kind"],
            writable=d["writable"],
            unit=d.get("unit"),
            desc=d.get("desc"),
            enum=d.get("enum"),
            enum_states=enum_states,
            ontology=Ontology._from_dict(d.get("ontology")),
            props=_point_props(d),
        )

@dataclass
class PointList:
    """Response from the points endpoint.

    The parent metadata fields populated depend on which parent was used
    in the request: source_id, asset_id, or space_id.
    """
    proj_id: int
    points: list[Point]
    source_id: Optional[str] = None
    source_name: Optional[str] = None
    source_bound: Optional[bool] = None
    source_enabled: Optional[bool] = None
    asset_id: Optional[str] = None
    asset_name: Optional[str] = None
    space_id: Optional[str] = None
    space_name: Optional[str] = None
    source_ids: list[str] = field(default_factory=list)

    def __iter__(self):
        return iter(self.points)

    def __getitem__(self, i):
        return self.points[i]

    def __len__(self):
        return len(self.points)

    def point(self, id):
        """Lookup a point by id.

        Args:
            id: point id string

        Returns:
            Point or None if not found
        """
        for p in self.points:
            if p.id == id:
                return p
        return None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            proj_id=d["proj_id"],
            points=[Point._from_dict(p) for p in d["points"]],
            source_id=d.get("source_id"),
            source_name=d.get("source_name"),
            source_bound=d.get("source_bound"),
            source_enabled=d.get("source_enabled"),
            asset_id=d.get("asset_id"),
            asset_name=d.get("asset_name"),
            space_id=d.get("space_id"),
            space_name=d.get("space_name"),
            source_ids=d.get("source_ids", []),
        )

#############################################################################
# PointValue
#############################################################################

@dataclass
class PointLevel:
    """An occupied slot in a point's priority array."""
    level: int                       # 1 (highest) to 16 (lowest)
    val: Any
    who: str                         # "external" if not commanded by Novant
    expires: Optional[str] = None    # ISO timestamp for timed holds

    @classmethod
    def _from_dict(cls, d):
        return cls(
            level=d["level"],
            val=d.get("val"),
            who=d.get("who"),
            expires=d.get("expires"),
        )

@dataclass
class PointValue:
    """A current point value.

    For points with a priority array, `levels` lists the occupied slots
    (highest priority first) and `effective_level` is the one in control.
    """
    id: str
    val: Any
    status: str
    err_code: Optional[str] = None   # set only when status is "fault"
    effective_level: Optional[int] = None
    levels: list[PointLevel] = field(default_factory=list)

    @classmethod
    def _from_dict(cls, d):
        return cls(
            id=d["id"],
            val=d["val"],
            status=d["status"],
            err_code=d.get("err_code"),
            effective_level=d.get("effective_level"),
            levels=[PointLevel._from_dict(l) for l in d.get("levels", [])],
        )

@dataclass
class ValueList:
    """Response from the values endpoint.

    The parent metadata fields populated depend on which parent was used
    in the request: source_id, asset_id, or space_id.
    """
    proj_id: int
    values: list[PointValue]
    source_id: Optional[str] = None
    asset_id: Optional[str] = None
    space_id: Optional[str] = None
    source_ids: list[str] = field(default_factory=list)

    def __iter__(self):
        return iter(self.values)

    def __getitem__(self, i):
        return self.values[i]

    def __len__(self):
        return len(self.values)

    def point(self, id):
        """Lookup a point value by id.

        Args:
            id: point id string

        Returns:
            PointValue or None if not found
        """
        for v in self.values:
            if v.id == id:
                return v
        return None

    def to_dataframe(self):
        """Convert to a pandas DataFrame.

        Returns:
            DataFrame with columns: id, val, status
        """
        try:
            import pandas as pd
        except ImportError:
            raise ImportError(
                "pandas is required for to_dataframe(). "
                "Install it with: pip install novant[pandas]"
            )
        df = pd.DataFrame([
            {"id": v.id, "val": v.val, "status": v.status}
            for v in self.values
        ])
        df["val"] = pd.to_numeric(df["val"], errors="coerce")
        return df

    @classmethod
    def _from_dict(cls, d):
        return cls(
            proj_id=d["proj_id"],
            values=[PointValue._from_dict(v) for v in d["values"]],
            source_id=d.get("source_id"),
            asset_id=d.get("asset_id"),
            space_id=d.get("space_id"),
            source_ids=d.get("source_ids", []),
        )

#############################################################################
# TrendRow / TrendData
#############################################################################

@dataclass
class TrendRow:
    """A single trend data row."""
    ts: str
    values: dict[str, Any]

    @classmethod
    def _from_dict(cls, d):
        ts = d["ts"]
        values = {k: v for k, v in d.items() if k != "ts"}
        return cls(ts=ts, values=values)

@dataclass
class TrendData:
    """Response from the trends endpoint."""
    proj_id: int
    start: str
    end: str
    tz: str
    interval: str
    aggregate: str
    point_ids: list[str]
    trends: list[TrendRow]

    def __iter__(self):
        return iter(self.trends)

    def __getitem__(self, i):
        return self.trends[i]

    def __len__(self):
        return len(self.trends)

    def to_dataframe(self):
        """Convert to a pandas DataFrame with DatetimeIndex.

        Returns:
            DataFrame with ts as DatetimeIndex and point_ids as columns
        """
        try:
            import pandas as pd
        except ImportError:
            raise ImportError(
                "pandas is required for to_dataframe(). "
                "Install it with: pip install novant[pandas]"
            )
        rows = [{"ts": r.ts, **r.values} for r in self.trends]
        df = pd.DataFrame(rows)
        df["ts"] = pd.to_datetime(df["ts"])
        df = df.set_index("ts")
        df = df.replace("na", pd.NA)
        for col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        return df

    @classmethod
    def _from_dict(cls, d):
        return cls(
            proj_id=d["proj_id"],
            start=d["start"],
            end=d["end"],
            tz=d["tz"],
            interval=d["interval"],
            aggregate=d["aggregate"],
            point_ids=d["point_ids"],
            trends=[TrendRow._from_dict(r) for r in d["trends"]],
        )

#############################################################################
# SceneMode / Scene / SceneList
#############################################################################

@dataclass
class SceneMode:
    """A named mode within a scene, mapping point ids to target values."""
    id: str
    name: str
    vals: dict[str, Any]   # point id -> target value

    def __iter__(self):
        return iter(self.vals)

    def __getitem__(self, id):
        return self.vals[id]

    def __len__(self):
        return len(self.vals)

    @classmethod
    def _from_dict(cls, d):
        return cls(id=d["id"], name=d["name"], vals=dict(d.get("vals", {})))

@dataclass
class Scene:
    """A scene: a set of point target values across one or more modes."""
    id: str
    name: str
    point_ids: list[str]
    modes: list[SceneMode]

    def __iter__(self):
        return iter(self.modes)

    def __getitem__(self, i):
        return self.modes[i]

    def __len__(self):
        return len(self.modes)

    def mode(self, id):
        """Lookup a mode by id.

        Args:
            id: full mode id string (e.g. "sn.5.1"), or the integer id
                suffix (e.g. 1 to match "sn.5.1")

        Returns:
            SceneMode or None if not found
        """
        if isinstance(id, int):
            suffix = str(id)
            for m in self.modes:
                if m.id.split(".")[-1] == suffix:
                    return m
            return None
        for m in self.modes:
            if m.id == id:
                return m
        return None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            id=d["id"],
            name=d["name"],
            point_ids=d.get("point_ids", []),
            modes=[SceneMode._from_dict(m) for m in d.get("modes", [])],
        )

@dataclass
class SceneList:
    """Response from the scenes endpoint."""
    proj_id: int
    scenes: list[Scene]

    def __iter__(self):
        return iter(self.scenes)

    def __getitem__(self, i):
        return self.scenes[i]

    def __len__(self):
        return len(self.scenes)

    def scene(self, id):
        """Lookup a scene by id.

        Args:
            id: scene id string

        Returns:
            Scene or None if not found
        """
        for s in self.scenes:
            if s.id == id:
                return s
        return None

    def mode(self, mode_id):
        """Resolve a full mode id to its SceneMode.

        The parent scene is derived from the id (e.g. "sn.1.2" -> "sn.1").

        Args:
            mode_id: full mode id string (e.g. "sn.1.2")

        Returns:
            SceneMode or None if the scene or mode is not found
        """
        scene = self.scene(mode_id.rsplit(".", 1)[0])
        return scene.mode(mode_id) if scene else None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            proj_id=d["proj_id"],
            scenes=[Scene._from_dict(s) for s in d["scenes"]],
        )

#############################################################################
# ScheduleRule / Schedule / ScheduleList
#############################################################################

# weekday abbreviation -> Python weekday ordinal (0=Mon .. 6=Sun)
_WEEKDAYS = {
    "mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6,
}

# day keywords -> (start_day, end_day) weekday ordinal range
_DAY_KEYWORDS = {
    "weekdays": (0, 4),
    "weekends": (5, 6),
    "everyday": (0, 6),
}

def _parse_time(s, is_end=False):
    """Parse a strict 24hr 'h:mm' or 'hh:mm' time string. An end time may
    be '24:00' for end of day, which is returned as datetime.time.max."""
    parts = s.split(":")
    if len(parts) != 2 or not parts[0].isdigit() or not parts[1].isdigit():
        raise ValueError(f"Invalid time: {s}")
    h, m = int(parts[0]), int(parts[1])
    if is_end and h == 24 and m == 0:
        return datetime.time.max
    if h > 23 or m > 59:
        raise ValueError(f"Invalid time: {s}")
    return datetime.time(h, m)

def _parse_weekday(s):
    """Parse a weekday abbreviation into a 0=Mon..6=Sun ordinal."""
    try:
        return _WEEKDAYS[s.lower()]
    except KeyError:
        raise ValueError(f"Invalid weekday: {s}")

def _parse_rule(seg):
    """Parse a single '<days> hh:mm-hh:mm' schedule item."""
    tokens = seg.split()
    if len(tokens) != 2:
        raise ValueError(f"Invalid schedule item: {seg!r}")
    days, time_range = tokens
    start_end = time_range.split("-")
    if len(start_end) != 2:
        raise ValueError(f"Invalid time range: {time_range!r}")
    start = _parse_time(start_end[0])
    end = _parse_time(start_end[1], is_end=True)
    if days.lower() in _DAY_KEYWORDS:
        start_day, end_day = _DAY_KEYWORDS[days.lower()]
        return ScheduleRule(start_day, end_day, start, end)
    if "-" in days:
        a, _, b = days.partition("-")
        return ScheduleRule(_parse_weekday(a), _parse_weekday(b), start, end)
    d = _parse_weekday(days)
    return ScheduleRule(d, d, start, end)

def _parse_schedule(s):
    """Parse a comma-separated schedule string into a list of rules."""
    rules = [_parse_rule(seg.strip()) for seg in s.split(",")]
    if not rules:
        raise ValueError(f"Invalid schedule: {s!r}")
    return rules

@dataclass
class ScheduleRule:
    """A single '<days> hh:mm-hh:mm' occupancy rule.

    Days are a contiguous weekday range (start_day..end_day) using Python
    weekday ordinals (0=Mon .. 6=Sun). The range may wrap across the
    weekend, e.g. fri..mon covers Fri, Sat, Sun, Mon.
    """
    start_day: int
    end_day: int
    start: datetime.time   # inclusive
    end: datetime.time     # exclusive; "24:00" is datetime.time.max

    @property
    def days(self):
        """Frozenset of weekday ordinals (0=Mon..6=Sun) this rule covers."""
        if self.start_day <= self.end_day:
            return frozenset(range(self.start_day, self.end_day + 1))
        return frozenset([*range(self.start_day, 7), *range(0, self.end_day + 1)])

    def _day_contains(self, wd):
        si, ei = self.start_day, self.end_day
        if si <= ei:
            return si <= wd <= ei
        return wd >= si or wd <= ei

    def matches(self, current_time=None, tolerance=None):
        """Return True if current_time falls within this rule.

        current_time is a datetime evaluated in its own timezone, so pass a
        project-local datetime; it defaults to datetime.now(). tolerance (a
        timedelta) widens the window directionally: the start is shifted
        earlier by tolerance while the end is left unchanged.
        """
        if current_time is None:
            current_time = datetime.datetime.now()
        # check today and tomorrow: a start shifted back by tolerance may
        # pull the next day's window into the current day
        today = current_time.date()
        for d in (today, today + datetime.timedelta(days=1)):
            if not self._day_contains(d.weekday()):
                continue
            tz = current_time.tzinfo
            start_dt = datetime.datetime.combine(d, self.start, tz)
            if self.end == datetime.time.max:
                # 24:00 runs to midnight at the start of the next day
                next_day = d + datetime.timedelta(days=1)
                end_dt = datetime.datetime.combine(next_day, datetime.time(0), tz)
            else:
                end_dt = datetime.datetime.combine(d, self.end, tz)
            if tolerance is not None:
                start_dt -= tolerance
            if start_dt <= current_time < end_dt:
                return True
        return False

@dataclass
class Schedule:
    """A schedule: occupancy rules plus the scene modes applied when the
    schedule is active or inactive."""
    id: str
    name: str
    schedule: str                  # raw canonical schedule string
    rules: list[ScheduleRule]      # decoded from `schedule`
    active_mode_ids: list[str]
    inactive_mode_ids: list[str]

    def __iter__(self):
        return iter(self.rules)

    def __len__(self):
        return len(self.rules)

    def __getitem__(self, i):
        return self.rules[i]

    def active(self, current_time=None, tolerance=None):
        """Return True if the schedule is active (occupied) at current_time.

        current_time is a project-local datetime and defaults to
        datetime.now(). tolerance (a timedelta) widens each rule's window
        directionally: it shifts the start earlier by tolerance and leaves
        the end unchanged.
        """
        if current_time is None:
            current_time = datetime.datetime.now()
        return any(r.matches(current_time, tolerance) for r in self.rules)

    @classmethod
    def _from_dict(cls, d):
        return cls(
            id=d["id"],
            name=d["name"],
            schedule=d["schedule"],
            rules=_parse_schedule(d["schedule"]),
            active_mode_ids=d.get("active_mode_ids", []),
            inactive_mode_ids=d.get("inactive_mode_ids", []),
        )

@dataclass
class ScheduleList:
    """Response from the schedules endpoint."""
    proj_id: int
    schedules: list[Schedule]

    def __iter__(self):
        return iter(self.schedules)

    def __len__(self):
        return len(self.schedules)

    def __getitem__(self, i):
        return self.schedules[i]

    def schedule(self, id):
        """Lookup a schedule by id.

        Args:
            id: schedule id string

        Returns:
            Schedule or None if not found
        """
        for s in self.schedules:
            if s.id == id:
                return s
        return None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            proj_id=d["proj_id"],
            schedules=[Schedule._from_dict(s) for s in d["schedules"]],
        )

#############################################################################
# Finding / FindingList
#############################################################################

@dataclass
class Finding:
    """A finding reported by an inspector: one rule for one month.

    Imports match findings by (inspector, inspector_rule, month), so a
    finding has at most one per rule per month. Optional
    fields that were not reported are None. `avoidable_cost` is in minor
    units of the list's `currency`, i.e. cents for USD.
    """
    id: str
    inspector: str
    inspector_rule: str
    month: str                              # "YYYY-MM" in project timezone
    title: str
    details: Optional[str] = None           # basic Markdown
    recommendation: Optional[str] = None    # basic Markdown
    zone_ids: list[str] = field(default_factory=list)
    space_ids: list[str] = field(default_factory=list)
    asset_ids: list[str] = field(default_factory=list)
    source_ids: list[str] = field(default_factory=list)
    minutes: Optional[int] = None
    avoidable_cost: Optional[int] = None    # minor units of currency
    created_at: Optional[str] = None        # ISO 8601 UTC timestamp
    updated_at: Optional[str] = None        # ISO 8601 UTC timestamp

    @classmethod
    def _from_dict(cls, d):
        return cls(
            id=d["id"],
            inspector=d["inspector"],
            inspector_rule=d["inspector_rule"],
            month=d["month"],
            title=d["title"],
            details=d.get("details"),
            recommendation=d.get("recommendation"),
            zone_ids=d.get("zone_ids") or [],
            space_ids=d.get("space_ids") or [],
            asset_ids=d.get("asset_ids") or [],
            source_ids=d.get("source_ids") or [],
            minutes=d.get("minutes"),
            avoidable_cost=d.get("avoidable_cost"),
            created_at=d.get("created_at"),
            updated_at=d.get("updated_at"),
        )

@dataclass
class FindingList:
    """Response from the findings endpoint, newest month first, then by
    title."""
    proj_id: int
    currency: str
    findings: list[Finding]

    def __iter__(self):
        return iter(self.findings)

    def __len__(self):
        return len(self.findings)

    def __getitem__(self, i):
        return self.findings[i]

    def finding(self, id):
        """Lookup a finding by id.

        Args:
            id: finding id string

        Returns:
            Finding or None if not found
        """
        for f in self.findings:
            if f.id == id:
                return f
        return None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            proj_id=d["proj_id"],
            currency=d.get("currency", "USD"),
            findings=[Finding._from_dict(f) for f in d["findings"]],
        )

#############################################################################
# ExplorerOp / ExplorerOpList
#############################################################################

@dataclass
class ExplorerOp:
    """An explorer scan or learn operation.

    Operations run asynchronously on an edge node: `state` starts as
    "queued", becomes "active" once the node picks it up, and finishes
    as "ok" or "error".
    """
    id: str
    op: str
    state: str
    node_id: Optional[str] = None
    source_id: Optional[str] = None     # learn operations only
    started: Optional[str] = None       # set once the op begins
    finished: Optional[str] = None      # set once the op is done
    summary: Optional[str] = None       # human-readable result
    err_code: Optional[str] = None      # set only when state is "error"

    @property
    def done(self):
        """True if this op reached a terminal state (ok or error)."""
        return self.state == "ok" or self.state == "error"

    @property
    def ok(self):
        """True if this op completed successfully."""
        return self.state == "ok"

    @property
    def error(self):
        """True if this op failed; see err_code for the reason."""
        return self.state == "error"

    @classmethod
    def _from_dict(cls, d):
        return cls(
            id=d["id"],
            op=d["op"],
            state=d["state"],
            node_id=d.get("node_id"),
            source_id=d.get("source_id"),
            started=d.get("started"),
            finished=d.get("finished"),
            summary=d.get("summary"),
            err_code=d.get("err_code"),
        )

@dataclass
class ExplorerOpList:
    """Response from the explorer ops endpoint.

    Contains every explorer operation in the project: queued, active, and
    those completed in the last 24 hours. An op_id that no longer appears
    completed more than 24 hours ago; it is not an error.
    """
    proj_id: int
    ops: list[ExplorerOp]

    def __iter__(self):
        return iter(self.ops)

    def __getitem__(self, i):
        return self.ops[i]

    def __len__(self):
        return len(self.ops)

    def op(self, id):
        """Lookup an operation by id.

        Args:
            id: op id string as returned by explorer_scan or explorer_learn

        Returns:
            ExplorerOp or None if not found
        """
        for o in self.ops:
            if o.id == id:
                return o
        return None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            proj_id=d["proj_id"],
            ops=[ExplorerOp._from_dict(o) for o in d["ops"]],
        )

#############################################################################
# ExplorerSource / ExplorerSourceList
#############################################################################

@dataclass
class ExplorerSource:
    """A source discovered by an explorer scan.

    The `id` is a discovery id (i.e.: "c1578fe370e4"), distinct from the
    "s.<n>" id assigned once a source is bound into the project.

    The device metadata fields are populated from data reported by the
    source and may be None when the source does not advertise them.
    """
    id: str
    name: str
    type: str
    addr: Optional[str] = None
    device_id: Optional[int] = None
    path: Optional[str] = None
    vendor: Optional[str] = None
    model: Optional[str] = None
    version: Optional[str] = None
    firmware: Optional[str] = None
    desc: Optional[str] = None
    last_scan: Optional[str] = None     # None until scanned
    last_learn: Optional[str] = None    # None until learned
    point_count: Optional[int] = None   # None until learned

    @classmethod
    def _from_dict(cls, d):
        return cls(
            id=d["id"],
            name=d["name"],
            type=d["type"],
            addr=d.get("addr"),
            device_id=d.get("device_id"),
            path=d.get("path"),
            vendor=d.get("vendor"),
            model=d.get("model"),
            version=d.get("version"),
            firmware=d.get("firmware"),
            desc=d.get("desc"),
            last_scan=d.get("last_scan"),
            last_learn=d.get("last_learn"),
            point_count=d.get("point_count"),
        )

@dataclass
class ExplorerSourceList:
    """Response from the explorer sources endpoint.

    Sources accumulate across scans, so compare `last_scan` to identify
    what the most recent scan found.
    """
    proj_id: int
    sources: list[ExplorerSource]

    def __iter__(self):
        return iter(self.sources)

    def __getitem__(self, i):
        return self.sources[i]

    def __len__(self):
        return len(self.sources)

    def source(self, id):
        """Lookup a discovered source by discovery id.

        Args:
            id: discovery id string

        Returns:
            ExplorerSource or None if not found
        """
        for s in self.sources:
            if s.id == id:
                return s
        return None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            proj_id=d["proj_id"],
            sources=[ExplorerSource._from_dict(s) for s in d["sources"]],
        )

#############################################################################
# ExplorerPoint / ExplorerPointList
#############################################################################

@dataclass
class ExplorerPoint:
    """A point advertised by a discovered source.

    Explorer points are not project points: they have no point id and are
    identified by their protocol `addr` (i.e.: "ai.1").
    """
    name: str
    addr: str
    type: Optional[str] = None
    unit: Optional[str] = None
    enum: Optional[str] = None
    desc: Optional[str] = None
    sample: Any = None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            name=d["name"],
            addr=d["addr"],
            type=d.get("type"),
            unit=d.get("unit"),
            enum=d.get("enum"),
            desc=d.get("desc"),
            sample=d.get("sample"),
        )

@dataclass
class ExplorerPointList:
    """Response from the explorer points endpoint.

    The point list reflects the source's last learn, so it is empty until
    `source.last_learn` is set.
    """
    proj_id: int
    points: list[ExplorerPoint]
    source: Optional[ExplorerSource] = None

    def __iter__(self):
        return iter(self.points)

    def __getitem__(self, i):
        return self.points[i]

    def __len__(self):
        return len(self.points)

    def point(self, addr):
        """Lookup a point by protocol address.

        Args:
            addr: point address string (i.e.: "ai.1")

        Returns:
            ExplorerPoint or None if not found
        """
        for p in self.points:
            if p.addr == addr:
                return p
        return None

    @classmethod
    def _from_dict(cls, d):
        source = d.get("source")
        return cls(
            proj_id=d["proj_id"],
            points=[ExplorerPoint._from_dict(p) for p in d["points"]],
            source=ExplorerSource._from_dict(source) if source else None,
        )

#############################################################################
# TypedefType / TypedefProp / Typedef
#############################################################################

@dataclass
class TypedefType:
    """A type from the global type registry."""
    id: str
    name: str
    desc: Optional[str] = None
    service: Optional[str] = None
    ontology: Optional[Ontology] = None

    @classmethod
    def _from_dict(cls, d):
        return cls(
            id=d["id"],
            name=d["name"],
            desc=d.get("desc"),
            service=d.get("service"),
            ontology=Ontology._from_dict(d.get("ontology")),
        )

@dataclass
class TypedefProp:
    """A prop from the global type registry.

    `on` lists the type ids this prop applies to. Each value is an exact
    type id, "*" for all types, or a prefix ending in "*" (i.e.: "elec_*").
    """
    id: str
    name: str
    type: str                               # text, integer, number, ...
    on: list[str] = field(default_factory=list)
    values: Optional[list[str]] = None      # None if any value is allowed
    desc: Optional[str] = None

    def fits(self, type_id):
        """Return True if this prop applies to the given type id."""
        if type_id is None:
            return self.on == ["*"]
        for t in self.on:
            if t.endswith("*"):
                if type_id.startswith(t[:-1]):
                    return True
            elif t == type_id:
                return True
        return False

    @classmethod
    def _from_dict(cls, d):
        return cls(
            id=d["id"],
            name=d["name"],
            type=d["type"],
            on=d.get("on", []),
            values=d.get("values"),
            desc=d.get("desc"),
        )

@dataclass
class Typedef:
    """Response from a typedef endpoint: the types and props for one kind
    of entity (zones, spaces, systems, assets, or points).

    Only valid types are listed; deprecated types are omitted.
    """
    types: list[TypedefType]
    props: list[TypedefProp]

    def __iter__(self):
        return iter(self.types)

    def __getitem__(self, i):
        return self.types[i]

    def __len__(self):
        return len(self.types)

    def type(self, id):
        """Lookup a type by id.

        Args:
            id: type id string

        Returns:
            TypedefType or None if not found
        """
        for t in self.types:
            if t.id == id:
                return t
        return None

    def prop(self, id):
        """Lookup a prop by id.

        Args:
            id: prop id string

        Returns:
            TypedefProp or None if not found
        """
        for p in self.props:
            if p.id == id:
                return p
        return None

    def props_for(self, type_id):
        """List the props that apply to the given type id.

        Args:
            type_id: type id string

        Returns:
            list of TypedefProp, in registry order
        """
        return [p for p in self.props if p.fits(type_id)]

    @classmethod
    def _from_dict(cls, d):
        return cls(
            types=[TypedefType._from_dict(t) for t in d.get("types", [])],
            props=[TypedefProp._from_dict(p) for p in d.get("props", [])],
        )
