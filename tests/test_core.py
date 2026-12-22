import asyncio
import json
import re
from zoneinfo import ZoneInfo

from hir import collector as C
from hir import render as R
from hir.i18n import Lang

TZ = ZoneInfo("Europe/Amsterdam")


def test_month_hours_across_dst():
    a, b = C.month_bounds(2026, 10, TZ)
    assert len(C.hour_starts(a, b)) == 31 * 24 + 1  # October has the extra DST hour
    a, b = C.month_bounds(2026, 3, TZ)
    assert len(C.hour_starts(a, b)) == 31 * 24 - 1


def test_hourly_deltas_gap_glitch_and_reset():
    h0 = 1_000_000_000 - 1_000_000_000 % 3600
    hours = [h0 + i * 3600 for i in range(6)]
    rows = [{"start": h0 - 3600, "sum": 10.0}, {"start": h0, "sum": 11.0},
            # h0+1h missing: the gap goes to the next hour
            {"start": h0 + 7200, "sum": 13.0},
            {"start": h0 + 10800, "sum": 9013.0},   # glitch
            {"start": h0 + 14400, "sum": 9012.0},   # negative step
            {"start": h0 + 18000, "sum": 9013.5}]
    d, glitches = C.hourly_deltas(rows, hours, cap=50)
    assert d[h0] == 1.0
    assert d[h0 + 7200] == 2.0
    assert d[h0 + 10800] == 0.0 and glitches == [h0 + 10800]
    assert d[h0 + 14400] == 0.0
    assert d[h0 + 18000] == 1.5


def test_parse_prefs_old_and_new_grid_format():
    new = {"energy_sources": [
        {"type": "grid", "stat_energy_from": "sensor.t1_in", "stat_energy_to": "sensor.t1_out",
         "entity_energy_price": "sensor.price", "entity_energy_price_export": "sensor.price", "stat_cost": None},
        {"type": "solar", "stat_energy_from": "sensor.pv"},
        {"type": "battery", "stat_energy_from": "sensor.b_out", "stat_energy_to": "sensor.b_in", "name": "B"},
        {"type": "water", "stat_energy_from": "sensor.water", "number_energy_price": 1.3}],
        "device_consumption": [{"stat_consumption": "sensor.dev", "name": "Dev", "included_in_stat": "sensor.parent"}]}
    p = C.parse_energy_prefs(new)
    assert p["imp"] == [{"stat": "sensor.t1_in", "cost": "sensor.t1_in_cost"}]
    assert p["exp"] == [{"stat": "sensor.t1_out", "cost": "sensor.t1_out_compensation"}]
    assert p["battery"][0]["charge"] == ["sensor.b_in"] and p["battery"][0]["discharge"] == ["sensor.b_out"]
    assert p["water"][0]["cost"] == "sensor.water_cost"
    assert p["devices"][0]["parent"] == "sensor.parent"
    old = {"energy_sources": [{"type": "grid",
                               "flow_from": [{"stat_energy_from": "sensor.a", "stat_cost": "sensor.a_eur"}],
                               "flow_to": [{"stat_energy_to": "sensor.b"}]}]}
    p = C.parse_energy_prefs(old)
    assert p["imp"] == [{"stat": "sensor.a", "cost": "sensor.a_eur"}]
    assert p["exp"] == [{"stat": "sensor.b", "cost": None}]


def test_setup_issues():
    assert C.setup_issues({"imp": [], "solar": [], "battery": []}) == ["none"]
    assert C.setup_issues({"imp": [{"stat": "a", "cost": None}], "solar": [], "battery": []}) == ["no_cost"]
    assert C.setup_issues({"imp": [{"stat": "a", "cost": "a_cost"}], "solar": [], "battery": []}) == []
    assert C.setup_issues({"imp": [{"stat": "a", "cost": "a_cost"}],
                           "solar": [{"stat": "pv", "rate": None}], "battery": []}) == ["solar_no_power"]
    assert C.setup_issues({"imp": [{"stat": "a", "cost": "a_cost"}], "solar": [],
                           "battery": [{"discharge": "b", "soc": None}]}) == ["battery_no_soc"]


def test_prefer_room_sensors():
    s = [
        {"entity_id": "t_room", "device_class": "temperature", "device_id": "climate", "area_id": "hall"},
        {"entity_id": "h_room", "device_class": "humidity", "device_id": "climate", "area_id": "hall"},
        {"entity_id": "t_pipe", "device_class": "temperature", "device_id": "pipes", "area_id": "hall"},
        {"entity_id": "t_motion", "device_class": "temperature", "device_id": "motion", "area_id": "toilet"},
        {"entity_id": "t_co2", "device_class": "temperature", "device_id": "mhz19", "area_id": "closet"},
        {"entity_id": "c_co2", "device_class": "carbon_dioxide", "device_id": "mhz19", "area_id": "closet"},
    ]
    kept = {x["entity_id"] for x in C.prefer_room_sensors(s)}
    assert kept == {"t_room", "h_room", "t_motion", "c_co2"}


def test_outdoor_names():
    for name in ("Achtertuin", "Back garden", "Backyard", "Buiten", "Vorgarten", "Balkon"):
        assert C.is_outdoor_name(name), name
    for name in ("Kitchen", "Tuinkamer", "Garage", "Berging", "Buitenkeuken"):
        assert not C.is_outdoor_name(name), name


def test_number_formatting():
    nl, en = Lang("nl"), Lang("en", "USD")
    assert nl.num(1234.5, 1) == "1.234,5"
    assert en.num(1234.5, 1) == "1,234.5"
    assert nl.money(-12.3, 2) == "−€ 12,30"
    assert en.money(12.3, 2) == "$12.30"
    assert Lang("de").money(12.3, 2) == "12,30 €" and Lang("it").money(-5, 0) == "−5 €"
    assert Lang("xx").code == "en"


class FakeSource:
    """Two hours of a tiny house: 1 kWh import per hour at 0.30, solar 0.5 kWh."""

    def __init__(self):
        self.prefs = {"energy_sources": [
            {"type": "grid", "stat_energy_from": "sensor.imp", "stat_energy_to": "sensor.exp",
             "entity_energy_price": "sensor.p", "entity_energy_price_export": "sensor.p"},
            {"type": "solar", "stat_energy_from": "sensor.pv"}],
            "device_consumption": [{"stat_consumption": "sensor.dev", "name": "Fridge"}]}

    async def config(self):
        return {"time_zone": "Europe/Amsterdam", "tz": ZoneInfo("Europe/Amsterdam"), "latitude": None, "longitude": None, "currency": "EUR",
                "unit_system": "metric", "language": "en"}

    async def energy_prefs(self):
        return self.prefs

    async def statistics_meta(self, ids):
        return {}

    async def statistics(self, ids, start, end, period, units, types):
        out = {}
        first = int(start.timestamp())
        n = int((end - start).total_seconds() // 3600)
        per_hour = {"sensor.imp": 1.0, "sensor.imp_cost": 0.3, "sensor.exp": 0.2, "sensor.exp_compensation": 0.02,
                    "sensor.pv": 0.5, "sensor.dev": 0.1}
        for i in ids:
            if i in per_hour:
                out[i] = [{"start": first + k * 3600, "sum": per_hour[i] * k} for k in range(n)]
        return out

    async def climate_sensors(self):
        return []

    async def names(self, ids):
        return {i: i.split(".")[1].replace("_", " ").title() for i in ids}

    async def device_names(self, ids):
        return await self.names(ids)

    async def areas(self):
        return [{"area_id": "garden", "name": "Achtertuin", "floor_name": None},
                {"area_id": "sun", "name": "Tuinkamer", "floor_name": None}]

    async def fetch_json(self, url, allow_redirects=True):
        raise OSError("offline")


def test_collect_and_render_offline():
    doc = asyncio.run(C.Collector(FakeSource(), {"fixed_costs_monthly": 10}).collect(2026, 2))
    e = doc["energy"]
    hours = 28 * 24
    assert round(e["import"], 6) == hours * 1.0
    assert round(e["consumption"], 6) == round(hours * (1.0 - 0.2 + 0.5), 6)
    assert round(e["cost_import"], 4) == round(hours * 0.3, 4)
    assert round(e["total_cost"], 4) == round(hours * (0.3 - 0.02) + 10, 4)
    dev = doc["devices"]["items"][0]
    assert dev["name"] == "Fridge"
    assert round(dev["value"], 4) == round(hours * 0.1 * 0.3, 4)  # house imports every hour: import price
    assert "weather" not in doc  # no location
    assert doc["indoor_sources"]["excluded_areas"] == ["Achtertuin"] and doc["indoor_sources"]["excluded_auto"]
    assert doc["setup_issues"] == ["solar_no_power"]  # solar configured without a power sensor
    docs = {"2026-02": doc}
    for lang in ("en", "nl"):
        html = R.render_month("2026-02", docs, lang=lang, home_name="Test")
        assert "<svg" in html and ("February" in html or "Februari" in html)
        assert 'class="setup"' in html
    assert "Februar" in R.render_index(docs, "en")


def test_device_valued_at_export_price_in_export_hours():
    src = FakeSource()
    orig = src.statistics

    async def exporting(ids, start, end, period, units, types):
        out = await orig(ids, start, end, period, units, types)
        n = len(next(iter(out.values())))
        # more export (2 kWh/h at 0.05) than import (1 kWh/h)
        if "sensor.exp" in out:
            out["sensor.exp"] = [{"start": r["start"], "sum": 2.0 * k} for k, r in enumerate(out["sensor.exp"])]
            out["sensor.exp_compensation"] = [{"start": r["start"], "sum": 0.1 * k} for k, r in enumerate(out["sensor.exp"])]
        return out if n else out

    src.statistics = exporting
    doc = asyncio.run(C.Collector(src).collect(2026, 2))
    dev = doc["devices"]["items"][0]
    assert round(dev["value"], 4) == round(28 * 24 * 0.1 * 0.05, 4)


def _year_docs():
    docs = {}
    for m in range(1, 13):
        docs[f"2026-{m:02d}"] = asyncio.run(C.Collector(FakeSource()).collect(2026, m))
    return docs


def test_year_review_and_languages():
    docs = _year_docs()
    assert R.year_keys(docs, 1) == ["2026-01"]
    assert R.year_keys(docs, 7) == ["2025-07", "2026-07"]
    assert R.year_label("2025-07") == "2025/26"
    for lang in ("en", "nl", "de", "fr", "es", "it"):
        html = R.render_year("2026-01", docs, lang, "Test", 1)
        assert "<svg" in html
        assert "{" not in html.split("</head>")[1].split("<script>")[0]  # no unformatted placeholders
        month = R.render_month("2026-05", docs, lang, "Test", 1)
        assert "{" not in month.split("</head>")[1].split("<script>")[0]
    idx = R.render_index(docs, "nl", None, "EUR", 1)
    assert 'data-go="year-2026-01"' in idx


def test_custom_tiles_and_story_facts():
    from hir import story

    src = FakeSource()
    orig = src.statistics

    async def with_power(ids, start, end, period, units, types):
        out = await orig(ids, start, end, period, units, types)
        if "sensor.desk_power" in ids:
            first = int(start.timestamp())
            out["sensor.desk_power"] = [{"start": first + k * 3600, "mean": 50.0 if k % 2 else 2.0} for k in range(48)]
        return out

    src.statistics = with_power
    opts = {"custom_tiles": [{"name": "Desk", "statistic": "sensor.desk_power", "type": "hours_above", "threshold": 12},
                             {"name": "Desk avg", "statistic": "sensor.desk_power", "type": "mean", "decimals": 1}]}
    doc = asyncio.run(C.Collector(src, opts).collect(2026, 2))
    assert doc["custom"][0]["value"] == 24.0
    assert doc["custom"][1]["value"] == 26.0
    f = story.facts(doc)
    assert f["electricity_used_kwh"] == round(28 * 24 * 1.3)
    text = story.instructions("2026-02", {"2026-02": doc}, "nl")
    assert "Dutch" in text and "Do not calculate" in text
    assert "Energy costs: the household paid" in text


def test_any_brand_heat_pump_car_and_single_battery():
    src = FakeSource()
    src.prefs["energy_sources"].append({"type": "battery", "stat_energy_from": "sensor.b_out",
                                        "stat_energy_to": "sensor.b_in", "name": "Home battery",
                                        "power_config": {"stat_rate": "sensor.b_power"}, "stat_soc": "sensor.b_soc"})
    orig = src.statistics

    async def more(ids, start, end, period, units, types):
        out = await orig(ids, start, end, period, units, types)
        first = int(start.timestamp())
        n = int((end - start).total_seconds() // 3600)
        per = {"sensor.hp_kwh": 0.5, "sensor.heat_ch": 1.5, "sensor.heat_dhw": 0.5, "sensor.charger": 0.25,
               "sensor.b_in": 0.2, "sensor.b_out": 0.18}
        for i in ids:
            if i in per:
                out[i] = [{"start": first + k * 3600, "sum": per[i] * k} for k in range(n)]
        if "sensor.b_power" in ids:  # charging at up to 2 kW, discharging at up to 1.5 kW
            out["sensor.b_power"] = [{"start": first + k * 3600, "min": -2.0, "max": 1.5, "mean": 0.0} for k in range(n)]
        if "sensor.b_soc" in ids:  # full, then half, every other hour: 0.5 cycle per two hours
            out["sensor.b_soc"] = [{"start": first + k * 3600, "mean": 100.0 if k % 2 == 0 else 50.0,
                                    "max": 100.0, "min": 50.0} for k in range(n)]
        if "sensor.odometer" in ids:  # 10 km a day
            out["sensor.odometer"] = [{"start": first + k * 3600, "max": 20000 + k * 10 / 24, "mean": None} for k in range(n)]
        return out

    src.statistics = more
    opts = {"heat_pump_devices": ["sensor.hp_kwh"], "heat_pump_heat_sensor": ["sensor.heat_ch", "sensor.heat_dhw"],
            "car_odometers": ["sensor.odometer"], "car_chargers": ["sensor.charger"]}
    doc = asyncio.run(C.Collector(src, opts).collect(2026, 2))
    assert round(doc["heat_pump"]["cop"], 2) == 4.0
    assert doc["heat_pump"]["devices"] == ["Hp Kwh"]
    car = doc["car"]
    assert car["source"] == "sensors" and 270 < car["km"] < 290  # 28 days x 10 km, measured from the month start
    assert round(car["charged_home"]) == 28 * 24 * 0.25
    html = R.render_month("2026-02", {"2026-02": doc}, "nl", None, 1)
    b = doc["batteries"]
    assert b["max_charge_kw"] == 2.0 and b["max_discharge_kw"] == 1.5
    assert b["cycles"] == 28 * 24 / 2 * 0.5 and b["full_days"] == 28
    # charges 0.20 kWh and discharges 0.18 kWh every hour at the same price: it costs more than it saves
    assert b["value"] < 0 and abs(b["value"] - (b["discharge_value"] - b["charge_cost"])) < 1e-9
    assert "De batterij kostte" in html and "Cycli" in html and "De auto reed" in html and "COP" in html


def test_days_above_rain_gauge_and_evcc():
    src = FakeSource()
    orig = src.statistics

    async def more(ids, start, end, period, units, types):
        out = await orig(ids, start, end, period, units, types)
        first = int(start.timestamp())
        n = int((end - start).total_seconds() // 3600)
        if "sensor.stove" in ids:  # burning 19-23h on even days
            out["sensor.stove"] = [{"start": first + k * 3600, "mean": 1.0 if (k // 24) % 2 == 0 and 19 <= k % 24 < 23 else 0.0}
                                   for k in range(n)]
        if "sensor.rain" in ids:  # 1 mm every 6 hours
            out["sensor.rain"] = [{"start": first + k * 3600, "sum": (k // 6) * 1.0} for k in range(n)]
        return out

    sessions = [
        {"created": "2026-02-03T20:00:00+01:00", "vehicle": "Car A", "chargedEnergy": 30, "price": 6.0, "solarPercentage": 0, "odometer": 10000},
        {"created": "2026-02-10T12:00:00+01:00", "vehicle": "Car A", "chargedEnergy": 20, "price": 1.0, "solarPercentage": 100, "odometer": 10500},
        {"created": "2026-03-01T12:00:00+01:00", "vehicle": "Car A", "chargedEnergy": 99},  # next month, ignored
    ]

    async def fetch(url, allow_redirects=True):
        assert allow_redirects is False  # evcc requests never follow redirects
        if "/api/sessions" in url:
            return {"result": sessions}  # older evcc wraps the list
        raise OSError("offline")

    src.statistics = more
    src.fetch_json = fetch
    opts = {"custom_tiles": [{"name": "Stove", "statistic": "sensor.stove", "type": "days_above", "threshold": 0.5}],
            "rain_sensor": "sensor.rain", "evcc_url": "http://evcc.local:7070"}
    doc = asyncio.run(C.Collector(src, opts).collect(2026, 2))
    assert doc["custom"][0]["value"] == 14.0 and doc["custom"][0]["unit"] == "days"
    car = doc["car"]
    assert car["source"] == "evcc" and car["sessions"] == 2 and car["charged"] == 50
    assert round(car["cost"], 2) == 7.0 and round(car["solar_share"], 2) == 0.4 and car["km"] == 500
    html = R.render_month("2026-02", {"2026-02": doc}, "nl", None, 1)
    import re
    text = re.sub(r"<[^>]+>", "", html)
    assert "zonnestroom" in text, re.findall(r"Er werd.{0,120}", text)
    assert re.search(r"Stove\s*14\s*dagen", text), re.findall(r"Stove.{0,60}", text)


def test_count_runs():
    from hir.extras import count_runs

    h = 3600
    # a 2-hour run, a pause of 4 hours, a 1-hour run with a 1-hour pause inside, and a 7-hour block
    active = [0, h, 6 * h, 8 * h, 20 * h, 21 * h, 22 * h, 23 * h, 24 * h, 25 * h, 26 * h]
    assert len(count_runs(active, None)) == 3
    assert len(count_runs(active, 3)) == 4  # 2 h + 3 h blocks count once, the 7-hour block as two programmes
    assert count_runs([], 3) == []


def test_gas_split():
    from hir import gas

    dd = [float(x % 15) for x in range(30)]            # 0..14 degree days, plenty of spread
    use = [0.5 + 0.3 * x for x in dd]                   # base 0.5 per day, 0.3 per degree day
    r = gas.split(use, dd)
    assert r["base_source"] == "estimate" and abs(r["base_per_day"] - 0.5) < 1e-9
    assert abs(r["hot_water"] - 15) < 1e-6 and abs(r["heating"] - (sum(use) - 15)) < 1e-6
    assert abs(r["heating_per_degree_day"] - 0.3) < 1e-9
    r = gas.split(use, dd, base_per_day=0.4)            # the option wins
    assert r["base_source"] == "option" and abs(r["hot_water"] - 12) < 1e-9
    summer = gas.split([0.6] * 30, [0.2] * 30)
    assert summer["base_source"] == "no_heating" and summer["heating"] == 0
    flat = gas.split([3.0] * 30, [8.0] * 30)            # no spread: no reliable split
    assert flat["base_source"] == "unknown" and "heating" not in flat and flat["per_degree_day"] == 3 / 8
    assert gas.split([], []) is None


def test_year_status():
    docs = {f"2025-{m:02d}": {} for m in (11, 12)} | {f"2026-{m:02d}": {} for m in range(1, 11)}
    assert R.year_status("2025-01", docs) == "incomplete"   # over, but only Nov and Dec
    assert R.year_status("2026-01", docs) == "running"      # Jan-Oct, the year isn't over yet
    full = {f"2025-{m:02d}": {} for m in range(1, 13)}
    assert R.year_status("2025-01", full) == "complete"
    nl = Lang("nl")
    assert R.year_note(nl, "2025-01", docs) == "vanaf november"
    assert R.year_note(nl, "2026-01", docs) == "t/m oktober"


def test_trend_bars_link_to_months():
    docs = _year_docs()
    html = R.render_month("2026-05", docs, "en", None, 1)
    assert 'data-go="2026-04"' in html and 'data-go="2026-01"' in html   # earlier months are links
    year = R.render_year("2026-01", docs, "en", None, 1)
    assert 'data-go="2026-07"' in year                                      # year bars open the month


def test_hidden_slides():
    from hir.options import sanitize

    docs = _year_docs()
    full = R.render_month("2026-05", docs, "en", None, 1)
    assert 'id="energy"' in full and 'id="rhythm"' in full
    html = R.render_month("2026-05", docs, "en", None, 1, "auto", frozenset({"rhythm", "energy"}))
    assert 'id="rhythm"' not in html and 'href="#rhythm"' not in html and 'id="energy"' not in html
    assert 'id="cover"' in html and 'id="about"' in html                      # always shown
    year = R.render_year("2026-01", docs, "en", None, 1, "auto", frozenset({"energy"}))
    assert 'id="energy"' not in year and 'id="cover"' in year
    # unknown ids and the cover can't be hidden; order follows the report
    assert sanitize({"hidden_slides": ["rhythm", "cover", "nope", "energy"]})["hidden_slides"] == ["energy", "rhythm"]
    assert "hidden_slides" not in sanitize({"hidden_slides": "rhythm"})


def test_degree_day_options():
    from hir import weather

    days = [{"d": f"2026-10-{i:02d}", "mean": 12.0, "min": 8.0, "max": 16.0, "precip": 0, "sun_h": 3} for i in range(1, 32)]
    plain = weather.summarize(days, None, 10, True)
    assert plain["degree_days"] == 31 * 6 and plain["dd_base"] == 18.0
    nov = [{**d, "d": d["d"].replace("-10-", "-11-")} for d in days[:30]]
    assert round(weather.summarize(nov, None, 11, True, dd_weighted=True)["degree_days"], 6) == round(30 * 6 * 1.1, 6)
    assert weather.summarize(days, None, 10, True, dd_base=20)["degree_days"] == 31 * 8
    us = weather.summarize(days, None, 10, False)        # 12 °C = 53.6 °F, threshold 65 °F
    assert round(us["degree_days"], 6) == round(31 * (65 - 53.6), 6)


def test_weather_note_says_where():
    from hir import weather

    days = [{"d": f"2026-02-{i:02d}", "mean": 4.0, "min": 1.0, "max": 7.0, "precip": 1, "sun_h": 2} for i in range(1, 29)]
    doc = asyncio.run(C.Collector(FakeSource()).collect(2026, 2))
    doc["weather"] = {**weather.summarize(days, None, 2, True), "source": "open-meteo", "location": {"lat": 52.1, "lon": 5.2}}
    html = R.render_month("2026-02", {"2026-02": doc}, "nl", None, 1)
    assert "omgeving van 52,1° N, 5,2° E" in html and "stookgrens 18 °C" in html
    doc["weather"].update(source="sensor", sensor_name="Tuinsensor")
    html = R.render_month("2026-02", {"2026-02": doc}, "nl", None, 1)
    assert "Buitensensor: Tuinsensor." in html and "52,1° N" in html


def test_split_unit():
    split_unit = R.split_unit
    assert split_unit("17,3 kWh/100 km") == "17,3<small>kWh/100 km</small>"
    assert split_unit("12 m³") == "12<small>m³</small>"
    assert split_unit("1 234") == "1 234"  # a thousands separator is not a unit
    assert split_unit("€ 12,30") == "€ 12,30"


def test_hours_unit_translated():
    assert Lang("nl")("unit_hours") == "u"
    assert Lang("en")("unit_hours") == "h"


def test_rate_peaks_variants():
    from hir import extras as X
    rows = {"p": [{"start": 3600, "min": -2.0, "max": 1.5}], "a": [{"start": 3600, "max": 3.0}], "b": [{"start": 3600, "max": 0.7}]}
    assert X.rate_peaks({"stat": "p", "inverted": False}, rows) == ({3600: 1.5}, {3600: 2.0})
    assert X.rate_peaks({"stat": "p", "inverted": True}, rows) == ({3600: 2.0}, {3600: 1.5})
    assert X.rate_peaks({"from": "a", "to": "b"}, rows) == ({3600: 3.0}, {3600: 0.7})
    assert X.rate_peaks(None, rows) == ({}, {})


def test_power_rate_uses_raw_inverted_sensor_once():
    # Home Assistant stores its own, already inverted sensor in stat_rate; the original sensor has the longer history.
    from hir import extras as X
    for src in ({"stat_rate": "sensor.x_inverted", "power_config": {"stat_rate_inverted": "sensor.x"}},
                {"power_config": {"stat_rate_inverted": "sensor.x"}}):
        rate = C.power_rate(src)
        assert rate == {"stat": "sensor.x", "inverted": True}
        # the original sensor is positive while charging: at most 2 kW charging and 1.5 kW discharging
        rows = {"sensor.x": [{"start": 3600, "min": -1.5, "max": 2.0}]}
        assert X.rate_peaks(rate, rows) == ({3600: 1.5}, {3600: 2.0})
    assert C.power_rate({"stat_rate": "sensor.y"}) == {"stat": "sensor.y", "inverted": False}
    assert C.power_rate({"stat_rate": "sensor.y", "power_config": {"stat_rate": "sensor.y"}}) == {
        "stat": "sensor.y", "inverted": False}
    assert C.power_rate({}) is None


def test_parse_battery_per_direction():
    def battery(**src):
        return C.parse_energy_prefs({"energy_sources": [{"type": "battery", **src}]})["battery"]

    full = battery(stat_energy_from_grid="s.fg", stat_energy_from_solar="s.fs", stat_energy_to_home="s.th",
                   stat_energy_to_grid="s.tg", stat_soc="s.soc", stat_rate="s.net",
                   power_config={"stat_rate_from_grid": "s.pfg", "stat_rate_to_home": "s.pth"})
    assert full == [{"name": None, "charge": ["s.fg", "s.fs"], "discharge": ["s.th", "s.tg"],
                     "rate": {"stat": "s.net", "inverted": False}, "soc": "s.soc"}]
    # one charge and one discharge direction is enough
    part = battery(stat_energy_from_solar="s.fs", stat_energy_to_home="s.th")
    assert part[0]["charge"] == ["s.fs"] and part[0]["discharge"] == ["s.th"]
    assert battery(stat_soc="s.soc") == []


def test_battery_per_direction_gives_same_report_as_total():
    # binary fractions: the directions add up to exactly the totals
    per_hour = {"s.in": 0.75, "s.out": 0.625, "s.fg": 0.25, "s.fs": 0.5, "s.th": 0.5, "s.tg": 0.125}

    def report(battery):
        src = FakeSource()
        src.prefs["energy_sources"].append({"type": "battery", "name": "Home battery", "stat_rate": "s.net", **battery})
        orig = src.statistics

        async def more(ids, start, end, period, units, types):
            out = await orig(ids, start, end, period, units, types)
            first, n = int(start.timestamp()), int((end - start).total_seconds() // 3600)
            for i in ids & per_hour.keys():
                out[i] = [{"start": first + k * 3600, "sum": per_hour[i] * k} for k in range(n)]
            if "s.net" in ids:
                out["s.net"] = [{"start": first + k * 3600, "min": -2.0, "max": 1.5, "mean": 0.0} for k in range(n)]
            return out

        src.statistics = more
        return asyncio.run(C.Collector(src, {}).collect(2026, 2))

    total = report({"stat_energy_from": "s.out", "stat_energy_to": "s.in"})
    split = report({"stat_energy_from_grid": "s.fg", "stat_energy_from_solar": "s.fs",
                    "stat_energy_to_home": "s.th", "stat_energy_to_grid": "s.tg"})
    assert split["energy"]["battery_charge"] > 0 and split["energy"]["battery_discharge"] > 0
    assert split["batteries"]["max_charge_kw"] == 2.0 and split["batteries"]["max_discharge_kw"] == 1.5
    assert split["energy"] == total["energy"]
    assert split["batteries"] == total["batteries"]


def test_gas_split_measured():
    from hir import gas
    hours = {0: 1.0, 3600: 2.0, 7200: 0.5, 10800: 0.2}
    dhw = {0: 0.5, 7200: 0.25}
    ch = {3600: 1.0, 7200: 0.25}
    r = gas.split_measured(hours, dhw, ch, degree_days=10)
    # hour 0 hot water only, hour 1 heating only, hour 2 half/half, hour 3 neither (cooking) -> hot water
    assert r["base_source"] == "boiler"
    assert abs(r["hot_water"] - (1.0 + 0.25 + 0.2)) < 1e-9 and abs(r["heating"] - (2.0 + 0.25)) < 1e-9
    assert abs(r["heating_per_degree_day"] - 0.225) < 1e-9
    only_dhw = gas.split_measured(hours, dhw, None)
    assert abs(only_dhw["hot_water"] - 1.5) < 1e-9 and abs(only_dhw["heating"] - 2.2) < 1e-9
    only_ch = gas.split_measured(hours, None, ch)
    assert abs(only_ch["heating"] - 2.5) < 1e-9 and abs(only_ch["hot_water"] - 1.2) < 1e-9
    assert gas.split_measured(hours, None, None) is None


def test_collector_uses_boiler_on_time():
    src = FakeSource()
    src.prefs["energy_sources"].append({"type": "gas", "stat_energy_from": "sensor.gas"})
    orig = src.statistics

    async def more(ids, start, end, period, units, types):
        out = await orig(ids, start, end, period, units, types)
        first = int(start.timestamp())
        n = int((end - start).total_seconds() // 3600)
        # gas 0.2 m³ an hour; every hour 15 minutes hot water and 30 minutes heating -> one third hot water
        for sid, per in (("sensor.gas", 0.2), ("sensor.dhw_time", 0.25), ("sensor.ch_time", 0.5)):
            if sid in ids:
                out[sid] = [{"start": first + k * 3600, "sum": per * k} for k in range(n)]
        return out

    src.statistics = more
    doc = asyncio.run(C.Collector(src, {"_boiler": {"dhw": "sensor.dhw_time", "ch": "sensor.ch_time"}}).collect(2026, 2))
    g = doc["gas"]
    assert g["base_source"] == "boiler"
    assert abs(g["hot_water"] - g["amount"] / 3) < 1e-6 and abs(g["heating"] - g["amount"] * 2 / 3) < 1e-6
    html = R.render_month("2026-02", {"2026-02": doc}, "nl", None, 1)
    assert "Gemeten: per uur verdeeld" in html


def test_gas_weak_relation_and_hot_water_only():
    """A home that only heats water with gas (tester feedback): a slight slope from noise must not become heating."""
    import random

    from hir import gas
    rnd = random.Random(3)
    dd = [rnd.uniform(0, 11) for _ in range(30)]
    use = [max(0.0, 0.42 + 0.03 * d + rnd.uniform(-0.2, 0.2)) for d in dd]
    use[7], use[12], use[13] = 2.7, 0.0, 0.0  # an outlier and two days away
    r = gas.split(use, dd)
    assert r["base_source"] == "weak" and "heating" not in r
    only = gas.split(use, dd, hot_water_only=True)
    assert only["base_source"] == "hot_water_only" and only["heating"] == 0 and abs(only["hot_water"] - sum(use)) < 1e-9
    # the same slight slope over a wider spread of degree days is clear enough (R²) but far too small for heating
    wide = [d * 1.6 for d in dd]
    assert gas.split([max(0.0, 0.42 + 0.03 * d + rnd.uniform(-0.05, 0.05)) for d in wide], wide)["base_source"] == "weak"
    assert gas.split([0.45 + 0.03 * 9.77 * d for d in dd], dd, unit="kWh")["base_source"] == "weak"
    # a home heated with gas still gets its estimate
    heated = [0.45 + 0.27 * d for d in dd]
    assert gas.split(heated, dd)["base_source"] == "estimate"


def test_gas_line_below_zero_uses_summer_base():
    """Tester feedback: heating clearly follows the weather but the best-fit line meets the axis below zero."""
    from hir import gas
    pts = [(0.2, 1.0), (2, 1.6), (2.4, 0.2), (2.5, 1.1), (3.6, 2.3), (3.9, 0.2), (4.5, 0.2), (4.8, 2.4), (5.0, 0.7),
           (5.1, 3.6), (5.2, 1.1), (5.3, 1.3), (5.3, 1.5), (6.2, 1.9), (6.6, 2.9), (6.9, 1.0), (7.1, 3.6), (7.1, 2.4),
           (7.4, 3.2), (7.5, 3.8), (7.6, 3.5), (7.7, 2.3), (7.9, 2.7), (8.0, 2.5), (8.0, 3.2), (8.5, 2.4), (8.8, 5.3),
           (9.5, 3.6), (11, 5.8), (5.0, 1.2), (7.3, 2.6)]
    dd, use = [p[0] for p in pts], [p[1] for p in pts]
    assert gas.split(use, dd)["base_source"] == "no_base"
    r = gas.split(use, dd, summer_base=0.3)
    assert r["base_source"] == "summer_base" and abs(r["hot_water"] - 0.3 * 31) < 1e-9
    assert abs(r["heating"] - (sum(use) - 0.3 * 31)) < 1e-9


def test_collector_boiler_from_mid_month():
    """On-time sensors set up during the month: the measured proportion is applied to the whole month."""
    src = FakeSource()
    src.prefs["energy_sources"].append({"type": "gas", "stat_energy_from": "sensor.gas"})
    orig = src.statistics

    async def more(ids, start, end, period, units, types):
        out = await orig(ids, start, end, period, units, types)
        first = int(start.timestamp())
        n = int((end - start).total_seconds() // 3600)
        if "sensor.gas" in ids:
            out["sensor.gas"] = [{"start": first + k * 3600, "sum": 0.2 * k} for k in range(n)]
        late = 3 + 9 * 24  # the sensors start on the 10th
        for sid, per in (("sensor.dhw_time", 0.25), ("sensor.ch_time", 0.75)):
            if sid in ids:
                out[sid] = [{"start": first + k * 3600, "sum": per * (k - late)} for k in range(late, n)]
        return out

    src.statistics = more
    doc = asyncio.run(C.Collector(src, {"_boiler": {"dhw": "sensor.dhw_time", "ch": "sensor.ch_time"}}).collect(2026, 2))
    g = doc["gas"]
    assert g["base_source"] == "boiler_partial" and g["measured_from"] == "2026-02-10"
    assert abs(g["hot_water"] - g["amount"] / 4) < 1e-6 and abs(g["heating"] - g["amount"] * 3 / 4) < 1e-6
    html = R.render_month("2026-02", {"2026-02": doc}, "nl", None, 1)
    assert "sinds 10 feb" in html


def _share_json(html):
    return json.loads(html.split('<script type="application/json" id="hir-share">')[1].split("</script>")[0])


def test_share_card_payload():
    from hir import share as S
    from hir.i18n import TEXTS
    docs = _year_docs()
    for lang in TEXTS:
        missing = [k for k in S.FIGS if k != "chart" and f"ch_{k}" not in TEXTS[lang]]
        assert not missing and "share_lead_y" in TEXTS[lang], lang
        assert all(TEXTS[lang].get(k) for k in ("share_kind", "share_image", "share_video", "share_recording",
                                                "share_video_ready", "share_video_saved")), lang
    html = R.render_month("2026-05", docs, "nl", "Test", 1)
    assert 'class="share"' in html
    card = _share_json(html)
    assert set(re.findall(r"\bt\.((?:share|legend)_\w+)", S.JS)) <= set(card["t"])  # every text the script uses
    assert card["kind"] == "month" and card["big"] == "mei" and card["corner"] == "2026"
    assert len(card["bars"]["elec"]) == 31 and card["figs"]["used"]["v"]
    assert "Test" not in json.dumps(card, ensure_ascii=False)  # no home name on the card
    year = _share_json(R.render_year("2026-01", docs, "en", "Test", 1))
    assert year["kind"] == "year" and year["big"] == "2026" and len(year["bars"]["labels"]) == 12
    assert "Test" not in json.dumps(year, ensure_ascii=False)
    assert year["t"]["for_ha"] == "for Home Assistant"
    # A household with gas and without solar: gas is the headline, its chart and highlight are there.
    d = json.loads(json.dumps(docs["2026-05"]))
    d["energy"]["solar"] = 0
    d["energy"]["self_sufficiency"] = None
    d["gas"] = {"amount": 40.0, "unit": "m³", "per_day": 1.3, "daily": [{"d": f"2026-05-{i:02d}", "v": 1 + i % 3}
                                                                       for i in range(1, 32)]}
    p = S.month_payload(Lang("en"), d)
    assert p["on"][0] == "gas" and "used" not in p["on"] and "own" not in p["figs"]
    assert p["figs"]["gas"]["hl"] == "m³ of gas used" and p["bars"]["best_gas"] == "Most gas: 2 May, 3.0 m³"
    # A glitchy month (use below import) doesn't cancel out the own solar of the other months.
    bad = json.loads(json.dumps(docs))
    good = S.year_payload(Lang("en"), "2026", [f"2026-{m:02d}" for m in range(1, 13)], bad, "°C")["figs"]["own"]["f"]
    bad["2026-03"]["energy"]["self_sufficiency"] = -4.0
    y = S.year_payload(Lang("en"), "2026", [f"2026-{m:02d}" for m in range(1, 13)], bad, "°C")
    assert 0 < y["figs"]["own"]["f"] <= good and y["bars"]["elec"][2][1] == 0
    # The data block can't end the script element early.
    p["big"] = "</script><b>"
    assert "</script><b>" not in S.share_block(p).split("</script>", 1)[0]


def test_year_period():
    """An incomplete year says which months it covers, in every language, on the card and in the review."""
    from hir import share as S
    from hir.i18n import TEXTS
    full = _year_docs()
    months = [f"2026-{m:02d}" for m in range(1, 13)]
    part = lambda *ms: {k: v for k, v in full.items() if int(k[5:]) in ms}  # noqa: E731
    en = Lang("en")
    assert S.year_period(en, months, full) == ""
    assert S.year_period(en, months, part(*range(1, 12))) == "through November"
    assert S.year_period(en, months, part(*range(3, 13))) == "from March"
    assert S.year_period(en, months, part(*range(3, 11))) == "Mar – Oct"
    assert S.year_period(en, months, part(5)) == "May"
    gaps = part(1, 2, 4)
    assert S.year_period(en, months, gaps) == ""
    assert R.year_note(en, "2026-01", gaps) == "3 of 12 months so far"
    # A year that starts in July: the running one ends in the last month there is.
    assert R.year_note(en, "2025-07", part(1, 2, 3)) == "Jan – Mar"
    assert S.year_payload(en, "2026", months, full, "°C")["period"] == ""
    assert S.year_payload(en, "2026", months, gaps, "°C")["period"] == "3 of 12 months"
    for lang in TEXTS:
        L, docs = Lang(lang), part(*range(1, 12))
        period = S.year_period(L, months, docs)
        assert L.month(11) in period and "{" not in period
        assert _share_json(R.render_year("2026-01", docs, lang, "Test", 1))["period"] == period
    # Water is in the yearly bill, so the label says so.
    docs = json.loads(json.dumps(full))
    assert S.year_cost_label(en, list(docs.values())) == en("net_cost")
    docs["2026-04"]["energy"]["water_cost"] = 9.0
    assert S.year_cost_label(en, list(docs.values())) == en("cost_with_water")


def test_trend_escapes_custom_unit():
    # The unit of an own figure is free text; markup in it must never reach the page as HTML.
    from hir.i18n import Lang

    unit = "<svg onload=alert()>"
    fmt = lambda v: f"{v:g} {unit}"  # noqa: E731
    series = [(f"{2025 + (m > 12)}-{(m - 1) % 12 + 1:02d}", float(m)) for m in range(2, 15)]
    html = R.trend(Lang("en"), series, "per month", fmt)
    assert "<svg onload" not in html and "&lt;svg onload=alert()&gt;" in html
