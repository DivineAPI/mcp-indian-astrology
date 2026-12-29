# Changelog

## [2.17.1] - 2026-12-29

### Fixed

**`divine_get_horoscope_chart` and `divine_get_matching_horoscope_chart` now return the Sun, Moon and cuspal charts.** The two endpoints compare `chart_id` letter by letter: `SUN` and `MOON` must be upper case, `chalit` and `cuspal` lower case. The tools always sent `sun`, `moon` and `CUSPAL`, whatever the caller wrote, so these three charts failed with "Please enter valid chart id." Both tools now share one helper, `_resolve_chart_id`, that returns the accepted spelling, so callers can write any chart id in upper or lower case. The unused `VALID_CHART_IDS` set, which had `sun` and `moon` in the wrong spelling, is gone.

Verified live 2026-12-29: all 24 ids of `/horoscope-chart` and all 20 of `/matching/horoscope-chart` return a chart, the same one the API returns when asked directly. The charts that worked before return the same data as in 2.17.0. Tool count unchanged at 137.

### Added

`tests/test_chart_ids.py`, the first test in this repo. It covers both copies of `server.py`. It needs the installed packages, but no network and no API key: `python -m unittest discover tests`.

## [2.17.0] - 2026-11-20

### Added

**Two new Location API tools (DV-743, the last gaps from the DV-681 review).** Docs: developers.divineapi.com/geo-location-api/timezone-api and /geo-location-health; Postman and docs tickets DV-724 and DV-723.

- **`divine_get_timezone`** wraps `POST https://geolocation.divineapi.com/timezone`. It returns the UTC offset that applied at a place on a given local date and time, with summer time and historical changes: `timezone_value` (decimal hours, the value for `tzone`), `utc_offset`, `local_datetime`, `utc_datetime`, `is_dst` and `ambiguous`, plus the matched `place`. The place is a `place_id` from `divine_search_location` (the documented input), or `lat` and `lon` (nearest known place), or an IANA `timezone` name; the service accepts all three (`src/routes/datetime.route.js`). The tool rejects zero or several of them locally, because the API silently prefers `place_id` when more than one is sent. Leave `day`/`month`/`year`/`hour`/`min` out for the current time; `sec` defaults to 0.
- **`divine_geolocation_health`** wraps `GET https://geolocation.divineapi.com/health`. It needs no credentials and costs no credits.

`divine_search_location` and the server instructions now point to `divine_get_timezone` for a birth-date `tzone`, instead of telling the model to work out the offset from the IANA name itself: the search's `timezone_value` is today's offset.

Verified live 2026-11-20: Kolkata 1990-07-15 14:30 is +5.5; New York at the same moment is -4 with `is_dst` true; Delhi on 1943-01-01 is +6.5 (wartime time); 2026-03-08 02:30 New York (clocks forward) is a 422 with the reason; 2026-11-01 01:30 New York (clocks back) returns `ambiguous` true. Tool count: 135 -> 137.

## [2.16.0] - 2026-11-18

### Added

**Four new KP Prashna (horary) tools (DV-638).** They wrap the KP Prashna Kundali API on astroapi-3, `POST /indian-api/v1/kp-prashna/{chart,ruling-planets,dasha,instant-questions}` (backend PRs Dinesh-Gahlot/astroapi-3.divineapi.com#29 and #30, parent ticket DV-450). The backend charges them to API 42, so they need a plan that includes it: Vedic Prakash or Divine Infinity, not Vedic Ananta.

| Tool | Endpoint | Input |
| --- | --- | --- |
| `divine_get_kp_prashna_instant_questions` | `/instant-questions` | none |
| `divine_get_kp_prashna_chart` | `/chart` | `PrashnaInput`, `horary_number` (1-249), optional `node_type` |
| `divine_get_kp_prashna_ruling_planets` | `/ruling-planets` | `PrashnaInput` |
| `divine_get_kp_prashna_dasha` | `/dasha` | `PrashnaInput`, optional `depth` |

`PrashnaInput` is a new model for the moment and place the question is asked, not birth details. The API requires `full_name` and `gender` but uses neither in the calculation, so the model defaults them to `Querent` and `other`; unlike the birth-chart models, `gender` also accepts `other`, as this API does. `horary_number` is checked as an integer from 1 to 249 before any call. `node_type` is offered only on the chart: the dasha only uses the Moon and the ruling planets use no node position, so it would have no effect there. There is no `lan`, because the backend sets the locale but never translates its output, so names come back in English.

The dasha endpoint always returns the full 120-year Vimshottari tree, 819 periods: 68 KB as the API sends it, about 135 KB as the tool returns it (pretty-printed). The tool's `depth` trims it before returning: `current` (only `current_dasha`, about 0.5 KB), `mahadasha` (9 periods, about 1.7 KB), `antardasha` (default; 9 + 81, about 13 KB) or `full`. The result carries `dasha_timeline_depth` so the model knows the timeline was trimmed. The chart already includes `current_dasha`, so the dasha tool is only needed for the wider timeline.

The server instructions now describe the horary flow: get the question's houses from the instant questions, build the chart with the querent's number, read those houses in `significators` and `current_dasha.houses_matching_current_dasha`. The API deliberately gives no yes/no verdict, and the descriptions say so. Tool count: 131 -> 135.

Verified live on 2026-11-18 with a Vedic Prakash plan (Delhi, 2026-10-12 10:30, number 100):
- All four endpoints answer `success: 1`, and the field names match the descriptions, so `depth` trims the real response.
- `gender=other` is accepted. The API itself rejects `OTHER`; the tool lowercases it first.
- `lan=hi` still returns English names (`Leo`, `Purva Phalguni`, `Sun`).
- `node_type=truenode` moves Rahu from 302.99° to 304.53°.
- `horary_number` 0, 250 or a non-number gets `success: 2` from the API; the tool rejects 0 and 250 before calling it.
- The day lord follows the Vedic day: 04:30 on Thursday 2026-11-19 gives Mercury (Wednesday), 09:00 gives Jupiter.
- The API requires `sec` ("Please enter valid second"), so the tool sends `0` when it is left out.

## [2.15.0] - 2026-11-10

### Added

**`weekday` option on four tools (DV-469).** `divine_get_basic_astro_details`, `divine_get_varshphal_varsha_pravesh`, `divine_get_varshphal_basic_astro_details` and `divine_get_lal_kitab_varsha_pravesh` take an optional `weekday`: `civil` or `vedic` (backend PR Dinesh-Gahlot/astroapi-3.divineapi.com#24, parent ticket DV-453).

- `civil` (the API default) changes the day at midnight, like a calendar.
- `vedic` changes it at local sunrise, so a moment between midnight and sunrise still belongs to the previous day.

It changes `vaar` in the two basic-astro-details tools and `weekday` in the two Varsha Pravesh tools; nothing else in the response moves. Left out, nothing is sent and the API uses `civil`, so existing calls return what they did before. Case doesn't matter; any other value is a tool error (`isError: true`) raised before the API is called.

Verified live on 2026-11-10 (Delhi, born 1990-05-24 04:30, a Thursday, sunrise 05:25): `vaar` is Thursday with `civil` and Wednesday with `vedic`; the 2025 Varsha Pravesh (2025-05-24 03:54) is Saturday with `civil` and Friday with `vedic`. The Lal Kitab tool could not be run live, because the test account has no Lal Kitab plan. Tool count unchanged at 131.

## [2.14.0] - 2026-11-09

### Added

**New tool: `divine_search_location` (DV-648).** Wraps the Location API, `POST https://geolocation.divineapi.com/location` (parent ticket DV-614; docs: developers.divineapi.com/geo-location-api/location-api). It takes `place` (at least 3 characters after trimming, checked before any call) and returns up to 10 matches, largest population first, with `place_id`, `name`, `full_name`, `country`, `admin1`, `latitude`, `longitude`, `timezone` (IANA name), `timezone_value` and `population`, plus the GeoNames attribution. The server instructions now point to it for turning a place name into `lat`, `lon` and a timezone.

`timezone_value` is the zone's offset **today** (the service computes it from the current date), so for a birth date in a zone with summer time or historical changes it can be wrong by an hour. Verified live: New York is -5 now but was -4 on 1990-07-15. The tool description says so and tells the model to work out the birth-date offset from the IANA timezone.

The Location API reports errors with real HTTP status codes and its own message and per-field details (401 bad credentials, 403 no access to the Location API, 422 validation, 429 credits used up). `_call_divine_api` gains an optional `on_http_error` hook, and the tool uses a Location-specific handler that surfaces those messages; every other tool keeps the generic `_handle_http_error` (its 403 text, "plan may not include Indian Astrology APIs", would have been wrong here). Tool count: 130 -> 131.

## [2.13.0] - 2026-11-09

### Added

**New tool: `divine_get_graha_drishti` (DV-619).** Wraps the Graha Drishti API, `POST /indian-api/v1/aspects` on astroapi-3 (backend PR Dinesh-Gahlot/astroapi-3.divineapi.com#40, parent ticket DV-608; Vedic Ananta plan). It takes the standard birth details (`KundliInput`) plus the optional `node_type` (`meannode`/`truenode`); an invalid `node_type` is a tool error (`isError: true`).

Parashari drishti on whole-sign houses counted from the Lagna: every graha aspects the 7th house from itself; Mars also the 4th and 8th, Jupiter the 5th and 9th, Saturn the 3rd and 10th, and Rahu and Ketu the 5th and 9th. Only the nine grahas Sun to Ketu are covered. The response has `planets` (name, sign, house, `aspects` with the aspect number, target house, its sign and the planets in it, and `aspected_by`) and `houses` (house, sign, planets, `aspected_by`).

This is a different system from the KP aspects added to `divine_get_kp_planetary_sub` in 2.12.0, which measure aspects in degrees with an orb and give Rahu and Ketu none. The tool description says so, to keep a model from mixing them up.

Verified live on 2026-11-09: `node_type` is honoured by the backend (near Rahu's 2025-05-18 sign change, `truenode` puts Rahu in Pisces where `meannode` puts it in Aquarius), even though the docs page does not list it. `lan` is accepted but ignored, so names always come back in English; the description says so. Tool count: 129 -> 130.

## [2.12.0] - 2026-11-09

### Changed

**`divine_get_kp_cuspal_sub` and `divine_get_kp_planetary_sub` now use the v2 endpoints (DV-589).** Both tools moved from `/indian-api/v1/kp/...` to `/indian-api/v2/kp/...` on astroapi-3 (backend PR Dinesh-Gahlot/astroapi-3.divineapi.com#35, parent ticket DV-579). Parameters are unchanged, and `node_type` and `lan` work on v2 as they did on v1.

v2 adds KP aspect data to each row of `table_data`. Nothing existing is removed or renamed:

| Tool | New fields per row |
| --- | --- |
| `divine_get_kp_cuspal_sub` | `aspected_by`: the planets aspecting that cusp |
| `divine_get_kp_planetary_sub` | `conjunction`: planets within 5 degrees; `aspected_by`: planets aspecting it; `aspect_to`: `{planets, houses}` it aspects |

KP aspects are Vedic aspects measured by degree. Every planet aspects the 7th (180 degrees); Mars also the 4th and 8th, Jupiter the 5th and 9th, and Saturn the 3rd and 10th. Rahu and Ketu cast no aspect. The orb is 8 degrees (Moon 12; Uranus, Neptune and Pluto 5). With `lan` other than `en`, the planet names in these lists are translated; house numbers are not.

The v2 handler's nakshatra spelling fix ("Mrigshira" to "Mrigashira", "Shravana" to "Shravan") applies only to `cuspal`, which `divine_get_kp_cuspal` already called on v2. The significator table stays on v1: v2 does not serve it. Tool count unchanged at 129.

## [2.11.0] - 2026-10-01

### Added

**New tool: `divine_get_jaimini_swamsa_chart` (DV-460).** Wraps the new `/indian-api/v1/swamsa-chart` endpoint (astroapi-3, backend PR Dinesh-Gahlot/astroapi-3.divineapi.com#23). The Jaimini Swamsa chart is the Navamsa (D9) chart's planets recast into houses with the Karakamsha sign (the Atmakaraka's D9 sign) as house 1. It takes the standard birth details (`KundliInput`, including `lan`) plus the optional `node_type` (`meannode`/`truenode`) that its sibling `divine_get_jaimini_karakamsha_lagna` also exposes, and returns `atmakaraka`, `swamsha_sign` / `swamsha_sign_no`, `lagnamsha_sign` / `lagnamsha_sign_no` (the D9 Ascendant's sign), `svg` and `base64_image`. With `lan="hi"` the names come back translated; the sign numbers do not change. `node_type=truenode` only moves Rahu and Ketu in the drawn chart (the Atmakaraka is one of the 7 planets Sun to Saturn, so the karaka and both signs stay the same); an invalid value comes back as a tool error (`isError: true`).

It is a sibling of `divine_get_jaimini_karakamsha_lagna`, not a duplicate: that tool recasts the natal (D1) planets around the same Karakamsha sign, this one recasts the D9 planets. The route is top-level `/indian-api/v1/swamsa-chart`, not under `/jaimini-astrology/`. Endpoint live-verified (success=1) before adding, and the tool live-tested over stdio after. Tool count: 128 -> 129.

## [2.10.1] - 2026-09-21

### Fixed

**`shraavana` festivals now use the v3 endpoint (DV-374).** In v2, four of the sixteen shraavana festivals — `hariyaali_teej`, `gayatri_jayanti`, `narali_purnima` and `sanskrit_divas` — returned their date under `"dates"` (plural) instead of `"date"`, which no other festival and no other Hindu month does. v3 corrects exactly those four. Everything else in the response is identical, and v3 supports `include_name` and `lan` the same way.

`shraavana` is the **only** month with a v3 — all other eleven are v2-only, verified against astroapi-3. The endpoint map now carries the version per month rather than hardcoding `v2` in the URL, so a future month gaining a v3 is a one-word change.

`shraavana_somvaar_vrat` and `mangla_gauri_vrat` still use `"dates"` in v3, and that is **correct** — they fall on every Monday and Tuesday of the month and return four dates as `{"1": ..., "2": ...}`. The v2 bug was single string values mislabelled as plural, not the plural key itself.

## [2.10.0] - 2026-09-17

### Added

**`include_name` and `lan` on all six festival tools (DV-352).** The festival APIs gained two optional parameters; none of the MCP's festival tools could pass either, because the Pydantic models use `extra="forbid"`.

`include_name` adds a human-readable `name` to every festival (`"Anant Chaturdashi"` instead of only the raw key `anant_chaturdashi`) — the gap the client reported in DV-338. `lan` localises those names into eight languages.

Affected tools: `divine_get_festivals_by_date`, `divine_get_english_calendar_festivals`, `divine_get_malayalam_festivals`, `divine_get_tamil_festivals`, `divine_get_sankranti_festivals`, `divine_get_festivals_by_month`.

**`include_name` defaults to `YES` in the MCP**, which differs from the REST API default of `NO`. The API default exists to protect existing REST consumers from a new response field; an MCP result is read by a model, where an extra field cannot break a parser and raw keys like `chhath_puja` are actively worse. Pass `include_name="NO"` for the old shape.

**Five of the six festival tools previously had no `lan` parameter at all**, so festivals could not be localised through the MCP regardless of this change. They do now.

### Fixed

**`PanchangInput.lan` advertised seven language codes the API rejects.** The description read `en, hi, ta, te, kn, ml, bn, gu, mr, pa, or, ur`. Verified 2026-09-17 against astroapi-1 `/find-panchang` and astroapi-3 (every festival endpoint): the APIs accept **`en, hi, bn, ma, tm, tl, ml, kn`** and reject `ta`, `te`, `mr`, `gu`, `pa`, `or`, `ur` with `"Please enter valid language"`.

These are deliberately **not** ISO 639-1 codes — Marathi is `ma` not `mr`, Tamil `tm` not `ta`, Telugu `tl` not `te`. The old description steered callers to codes that always failed. Invalid codes are now rejected locally with the correct list instead of costing a round trip.

## [2.9.1] - 2026-09-17

### Fixed

**Pinned `mcp[cli]` to `<2`.** The dependency was `>=1.2.0` with no upper bound. mcp 2.x renamed `FastMCP` to `MCPServer` and removed `mcp.server.fastmcp`, which `server.py` imports at module level, so any image rebuild would have installed mcp 2.x and crashed the container on startup. Production runs 1.28.1. No behaviour change — this only prevents a future rebuild from breaking.

## [Unreleased]

### Fixed

`divine_get_planet_retrograde_transit` now accepts all **8** planets the live API supports (mercury, venus, mars, jupiter, saturn, uranus, neptune, pluto) instead of the 5 it declared, and validates the path selector against a new `VALID_RETROGRADE_PLANETS` set. Previously it under-declared by 3 (uranus/neptune/pluto), blocking valid calls, and had no validation at all, so rahu/ketu were passed through and the backend answered with an unhandled HTTP 500 instead of a clean error. Live-verified 2026-07-22 during the path-selector sweep.

## [2.8.0] - 2026-07-21

### Added

**Varshphal (annual chart / Tajika) suite - 14 new tools** wrapping `/indian-api/v1/varshphal/*` (astroapi-3): varsha_pravesh, basic_astro_details, planetary_positions, horoscope_chart (D1..D60 chart id in the path), tajika_aspect, muntha, panchadhikari, tri_pataki_chakra, mudda_dasha, yogini_dasha, patyanini_dasha, planetary_strengths, sahams, yogas. Each takes birth details (KundliInput) + `varshphal_year`. Distinct from the existing Lal Kitab varshphal tools (`/lal-kitab/varshphal/*`). All live-verified (success=1). Tool count: 114 -> 128.

## [2.7.0] - 2026-07-21

### Added

**New tool: `divine_get_rudraksha_suggestion`** wrapping `/indian-api/v1/rudraksha-suggestion` (astroapi-3). Takes standard birth details (KundliInput) and returns the recommended life, lucky, and dasha Rudraksha beads. Endpoint live-verified (success=1) before adding. Tool count: 113 -> 114.

## [2.6.0] - 2026-07-21

### Added

**Muhurat Finder API - 9 new tools** wrapping `/indian-api/v1/muhurat/*` (astroapi-3): `divine_get_muhurat_marriage`, `_house_entering`, `_vehicle_purchase`, `_property_purchase`, `_business_start`, `_foundation_laying` (month-scoped: month + location + lan), plus `_do_ghati`, `_hora`, `_jain_pachakkhan` (date-scoped: day + location). Every endpoint live-verified (success=1) before adding. Tool count: 104 -> 113.

### Fixed

`divine_get_grah_gochar` now accepts the three outer planets (uranus, neptune, pluto) in addition to the nine grahas, matching the live API (verified: all 12 planets return success=1). A new `VALID_TRANSIT_PLANETS` set gates this tool only; the shared `VALID_PLANETS` (9 grahas) is unchanged so the Vedic dasha / analysis tools stay restricted. The planet field description now lists all 12.

`divine_get_planet_nakshatra_transit` now validates its planet against `VALID_NAKSHATRA_TRANSIT_PLANETS` (the 10 supported: classical + uranus/neptune/pluto) and rejects rahu/ketu with a clear message. Previously it had no validation and passed the nodes straight through to the backend, which returns HTTP 500 for them (live-verified 2026-07-21). The field description was also corrected: it wrongly listed rahu/ketu and omitted the three outer planets.

## [2.5.0] - 2026-07-10

### Added

**6 new Kundli analysis tools** wrapping new `/indian-api/v1/*` endpoints (astroapi-3):
`divine_get_vargottama_planets` (planets sharing the D1 and D9 sign),
`divine_get_bhav_bala` (numeric strength of the twelve houses: bhavadhipati and disha bala),
`divine_get_shani_ashtam_shani` (Ashtama Shani: Saturn transiting the 8th from natal Saturn, with age-banded content),
`divine_get_bhava_analysis` (house-by-house sign/lord/occupants/aspects), and
`divine_get_bhava_group_predictions` (predictions grouped by kendra/trikone/trishadaya/trik/maraka/dhana) take the standard birth details.
`divine_get_planet_remedies` adds an `analysis_planet` selector (sun..ketu) and returns donation, gemstone, lifestyle, mantra and the weaknesses addressed.
Every endpoint live-verified before adding and every tool live-tested after. Tool count: 98 -> 104.

## [2.4.1] - 2026-07-08

### Added

Add server-level instructions (how-to-use note read at connect) and dasha-chain hints (vimshottari to the dasha-analysis tools, lal-kitab mahadasha to antardasha).

## [2.4.0] - 2026-07-08

### Added

**New tool: `divine_get_sankranti_festivals`.** Wraps
`POST /indian-api/v1/sankranti-festivals` (astroapi-3). Returns the twelve solar
Sankranti transitions (Makar, Kumbha, Meena, Mesha, etc.) for a year with dates,
transition moments, and punya kala windows. Params: year, place, lat, lon, tzone.
Verified live before adding and live-tested after. Tool count: 97 -> 98.

## [2.3.0] - 2026-07-08

### Added

**Lal Kitab suite: 16 new tools.** Wraps the new /indian-api/v1/lal-kitab/*
endpoints (astroapi-3): planetary positions, horoscope chart, house position,
conjunctions, teva, planet analysis (selector), dasha, planet types,
mahadasha/antardasha content (text readings, no birth data; the antardasha
pair must be valid for the mahadasha and the API guides on mismatch), debts,
house signification (house_no 1-12), and the four varshphal (annual chart)
tools taking varshphal_year. Every endpoint live-verified before adding and
every tool live-tested after (18/18 scenarios). Tool count: 81 -> 97.

## [2.2.1] - 2026-07-08

### Fixed

**OAuth: clients registered without a scope are no longer rejected when they
request one.** The metadata advertises scope "astrology", so spec-following
connectors (e.g. ChatGPT) may request it even when their dynamic client
registration omitted it; registration now defaults the client scope to
"astrology" (default_scopes). Verified against the full simulated connector
flow: discovery, registration, PKCE authorize, login, token exchange.

## [2.2.0] - 2026-07-08

### Added

**Single-token authentication: `Authorization: Bearer <api_key>:<auth_token>`.**
For platforms that can send only one credential field and no custom headers
(e.g. the Claude Messages API MCP connector). The middleware splits the value
on the first colon and converts it to the internal JWT, exactly like the
X-Divine header pair. Real OAuth JWTs never contain a colon and pass through
untouched. Existing auth methods are unchanged.

## [2.1.4] - 2026-07-08

Param-parity fix batch. Every change below was verified against the live
backend with curl before coding, and every changed tool passed a live
functional test after coding (28/28).

### Fixed

**`divine_get_samvath` renamed to `divine_get_samvat` (BREAKING, but the old
tool never worked).** The tool called `/indian-api/v1/find-samvath`, which does
not exist (HTTP 404 on every call). The live endpoint is
`/indian-api/v1/find-samvat`. Endpoint and tool name corrected.

**`divine_get_bhava_kundli` selector fixed (BREAKING, but the old tool never
worked).** The tool sent chart ids like `D1`/`chalit`, which the endpoint
rejects with "Please enter valid chart id." on every call. The endpoint accepts
only numeric chart ids `1`-`12`; the schema and validation now reflect that.

**`divine_find_festival` rewired.** It sent a date payload the endpoint
ignores; the endpoint requires a `festival` name identifier (e.g.
`maha_shivratri`) plus year and location, and errored on every previous call.
New signature: `festival` + FestivalInput.

**`divine_get_uday_lagna` no longer demands birth details.** The endpoint is
date+place scoped; full_name/gender/hour/min/sec are ignored by the API
(byte-identical responses). They remain accepted as deprecated optional inputs
for backward compatibility but are not sent upstream.

**Monthly list tools no longer demand `day`.** chandramasa_list,
month_nakshatra_list, month_sunrise_sunset_list, month_surya_nakshatra_list,
month_tithi_list are month-scoped; `day` and `lan` have no effect on
astroapi-8 (verified byte-identical). New `MonthInput` model: day/lan accepted
as deprecated optional inputs, not sent upstream.

**`divine_get_chandrashtama` is month-scoped with a real optional `day`.**
`day` narrows results to one date (verified: output changes); it is now
optional instead of required. `lan` is real and kept.

### Added

**`node_type` on 7 tools** (planetary_positions, kaal_sarpa_yoga,
kp_planetary_positions, kp_planetary_sub, kp_cuspal_significator,
jaimini_karakamsha_lagna, jaimini_planetary_positions): optional
`meannode`/`truenode` Rahu-Ketu calculation selector. The API parses and
validates it on all 7 endpoints.

**`month_type` on chandramasa**: optional `amanta`/`purnimanta` lunar month
system selector (verified: changes output, API validates values).

**Chart styling params** (`chart_type`, `chart_color`, `line_color`,
`planet_color`, `sign_color`, plus `show_planet_degree`/`show_planet_retro`/
`show_modern_planets` where the endpoint supports them) on horoscope_chart,
bhava_kundli, sub_planet_chart, kundli_transit_ascendant, kundli_transit_moon.
**`transit_hour`/`transit_min`/`transit_sec`** on both kundli-transit tools
(verified: changes output).

**`nakshatra_pada` on month_nakshatra_list**: optional flag to include pada
details (verified: changes output).

### Docs

README tool tables: count corrected to 81, malayalam/tamil festival tools
added, renamed samvat row, refreshed descriptions of the fixed tools.

## [Unreleased] - 2026-07-07

### Added

**New tool: `divine_get_tamil_festivals`.**
Wraps `POST /indian-api/v1/tamil-festivals` (astroapi-3). Returns major Tamil
festivals (Thai Pongal, Puthandu, Karthigai Deepam, Vaikuntha Ekadashi, etc.)
for a given year and location. Params: year, place, lat, lon, tzone.
Verified against the live endpoint before adding.

**New tool: `divine_get_malayalam_festivals`.**
Wraps `POST /indian-api/v1/malayalam-festivals` (astroapi-3). Returns major
Kerala festivals (Vishu Kani, Onam, Thrissur Pooram, Guruvayur Ekadashi, etc.)
for a given year and location. Params: year, place, lat, lon, tzone (no lan).
Verified against the live endpoint before adding.

## [Unreleased] - 2026-07-06

### Added

**New tool: `divine_get_gowri_panchangam`.**
Wraps the new backend endpoint `POST /indian-api/v1/find-gowri-panchangam`
(astroapi-3). Returns Gowri Panchangam auspicious/inauspicious day and night
segments plus Nalla Neram periods for a date and location. Standard
`PanchangInput` (date + place), no selector fields. Verified against the live
endpoint before adding.

## [Released] - 2026-06-29

Three MCP-wrapper bugs found while debugging a customer report. All fixed and deployed.

### Fixed

**1. Eight selector-style tools were uncallable.**
These tools proxy to a backend endpoint that requires a selector field (which
planet / which dasha), but the selector was never exposed in the tool's input
schema. Because `params` uses `additionalProperties: false`, clients could not
pass it inside `params`, and a sibling field was silently dropped, so the
backend always replied "please enter valid planet/dasha type." The selectors are
now top-level tool arguments. New input fields:

| Tool | New required field(s) | Valid values |
|---|---|---|
| `divine_get_planet_analysis` | `analysis_planet` (+ birth details) | sun, moon, mars, mercury, jupiter, venus, saturn, rahu, ketu |
| `divine_get_vimshottari_dasha` | `dasha_type` (+ birth details) | maha-dasha, antar-dasha, pratyantar-dasha, sookshma-dasha, prana-dasha, deha-dasha |
| `divine_get_maha_dasha_analysis` | `maha_dasha` | planet (9) — no birth data needed |
| `divine_get_antar_dasha_analysis` | `maha_dasha`, `antar_dasha` | planet (9) each — no birth data needed |
| `divine_get_pratyantar_dasha_analysis` | `maha_dasha`, `antar_dasha`, `pratyantar_dasha` | planet (9) each — no birth data needed |
| `divine_get_kundli_transit_ascendant` | `transit_day`, `transit_month`, `transit_year` (+ birth details) | date parts |
| `divine_get_kundli_transit_moon` | `transit_day`, `transit_month`, `transit_year` (+ birth details) | date parts |
| `divine_get_nav_pancham_yoga` | two-person input (`p1_*`, `p2_*`) | replaced incorrect single-person input |

Conditionals on `divine_get_vimshottari_dasha`:
- `maha_dasha` (planet) required when `dasha_type` is `prana-dasha` or `deha-dasha`
- `antar_dasha` (planet) required when `dasha_type` is `deha-dasha`

"planet (9)" = sun, moon, mars, mercury, jupiter, venus, saturn, rahu, ketu.
All planet/dasha inputs are validated; invalid values return a clear error
listing the accepted options.

**2. Monthly-list tools returned an error that looked like an entitlement gap.**
`divine_get_chandramasa_list`, `divine_get_month_tithi_list`,
`divine_get_month_nakshatra_list`, `divine_get_month_sunrise_sunset_list`, and
`divine_get_month_surya_nakshatra_list` proxy to the astroapi-8 host, which
strictly requires a lowercase `place` form field. The shared payload builders
sent capital `Place`. astroapi-1/2/3 accept either casing, which hid the bug;
astroapi-8 rejected it. This was **not** a plan/entitlement issue — the same key
returns HTTP 200 once `place` is lowercased. Fixed in `_panchang_payload`,
`_festival_payload`, and the inline festival payloads.

**3. Upstream failures were reported as successful (`isError: false`).**
`_call_divine_api` caught every error and returned it as a normal string, so
MCP clients saw a success result whose text merely contained "Error: ...".
It now raises `ToolError` on non-2xx responses, network errors, and on the
HTTP-200 error envelopes used by the backend hosts
(`{"success": 3, ...}` on astroapi-3, `{"status": "error", ...}` on astroapi-8),
so `isError` is `true` and clients can detect failures.

### Known issues (backend, not in this wrapper)

- **astroapi-3 returns HTTP 200 on auth failure** (`{"success": 3, "msg":
  "Invalid authorization token!"}`). This wrapper now detects and surfaces it as
  an error, but the backend should return 401/403. Tracked separately with the
  DivineAPI API team.
