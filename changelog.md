# Changelog

## Version 0.17 (working)

## Version 0.16 (29-Dec-2026)
* Add `systems` to list systems, each with its full assets, plus the
  assets in no system as `unassigned_assets`; filter with `system_ids`
* Add `typedef_systems` to list system types and props
* Add `import_systems` to add or update systems from CSV (requires an
  Edit API key)
* Add `parent_system_ids` and `fed_by_system_ids` to `Asset`, and
  `fed_by_system_ids` to `Space`
* Once a project's systems are set up, an asset or space fed by a system
  lists it in `fed_by_system_ids` rather than listing each of its assets
  in `fed_by_asset_ids`, i.e. a VAV lists Hot Water, not each pump; code
  that walks what feeds an asset or space should read both

## Version 0.15 (27-Dec-2026)
* Add `locale_temp_unit` to `Project`

## Version 0.14 (21-Dec-2026)
* Add `enum_states` to `SourceMapPoint`, resolved from the map type so
  values match every bound source

## Version 0.13 (20-Dec-2026)
* Add `user_agent` client option to identify your app; it is sent in front
  of the SDK's own `novant-python/<version>` in the User-Agent header

## Version 0.12 (18-Dec-2026)
* Add `currency` to `Project`
* Add `everyday` and `weekends` day keywords to schedule parsing
* Fix schedule parsing to accept `24:00` as an end time; previously
  `schedules()` raised `ValueError` for any schedule using it, i.e.
  `"mon-sun 0:00-24:00"`. A `24:00` end is `datetime.time.max` on
  `ScheduleRule.end`, and runs to midnight in `active()`/`matches()`

## Version 0.11 (29-Nov-2026)
* Add `findings` to list findings by month or month range, with
  `inspector`, `inspector_rule`, and zone/space/asset/source id filters
* Add `import_findings` to add or update findings from CSV (requires an
  Edit API key)
* Add `max_finding_years` to `Project`

## Version 0.10 (27-Nov-2026)
* Add `dbo` to `Ontology`
* **Breaking:** remove `Point.schedule`, `Point.mode`, and `Point.limit`
  (deprecated in 0.8); point props are only in `props`, i.e.
  `point.schedule` is now `point.props.get("schedule")`
* **Breaking:** `SourceMapPoint.id` is now an `int` to match the API, i.e.
  `2` rather than `"2"`; `SourceMap.point(id)` takes an `int`

## Version 0.9 (27-Nov-2026)
* Add `typedef_zones`, `typedef_spaces`, `typedef_assets`, and
  `typedef_points` to list types and props from the global type registry

## Version 0.8 (26-Nov-2026)
* Add `source_maps` to list source maps and their points
* Add `access` (`read`, `edit`, or `control`) with `can_edit` and
  `can_control` helpers to `Project` and `OrgProject`
* Add `props` to `Point` with all point props; `Point.schedule`,
  `Point.mode`, and `Point.limit` are deprecated in favor of `props`
* Add `desc` to `Point`
* Add `err_code`, `effective_level`, and `levels` to `PointValue`
* Add `parent_space_id`, `parent_zone_ids`, and `fed_by_asset_ids` to
  `Asset`
* Add `fed_by_asset_ids` to `Space`
* Add `parent_zone_id` to `Zone`
* Add `group`, `version`, `firmware`, `desc`, `source_map_id`, `node_id`,
  `target_poll_freq`, and `trend_interval` to `Source`
* Document `influx-scan` for `explorer_scan`
* **Breaking:** Replace `Space.parent_zone_id` with `parent_zone_ids`
  (a list); the old field was never populated by the API

## Version 0.7 (10-Nov-2026)
* Add `import_scene` to add or update a scene from CSV (requires a Control
  API key)
* Add `import_schedules` to add or update schedules from CSV (requires a
  Control API key)

## Version 0.6 (25-Sep-2026)
* Add `proj_id` to all project endpoint responses
* Add `area` and `max_trend_years` to `Project`
* Add support for org keys (`ak_org_xxx`): `NovantClient(proj_id=...)`
  sets a default project, and all project methods accept `proj_id` to
  override it
* Add `org_projects` to list all projects in an organization
* Fix `NovantErr.message` to use the API error `msg`

## Version 0.5 (9-Aug-2026)
* Add explorer API: `explorer_scan`, `explorer_learn`, `explorer_ops`,
  `explorer_sources`, and `explorer_points`

## Version 0.4 (23-Jun-2026)
* Add `scenes`
* Add `schedules`
* Add `__getitem__` support to all list types

## Version 0.3 (1-Jun-2026)
* Add `write_batch`
* Support for `expires` on `write` calls
* Support for `source_ids` on `values` calls

## Version 0.2 (29-Apr-2026)
* Add `space_id` and `point_types` options to `points()` and `values()`
* Fix `PointList` and `ValueList` parsing to handle responses scoped by
  `asset_id` or `space_id` (parent metadata fields are now optional, and
  `asset_id`, `asset_name`, `space_id`, `space_name`, `source_ids` are
  exposed)
* Add integration test suite under `tests/` (run with `pytest`)

## Version 0.1 (9-Mar-2026)
* Initial MVP
