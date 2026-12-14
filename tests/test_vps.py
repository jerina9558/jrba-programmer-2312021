import pytest

import algorithms
import billing
import models
import vps


def test_binary_search_finds_item():
    assert algorithms.binary_search([3, 8, 15, 21], 15) == 2


def test_standard_parcel_charge():
    p = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    assert p.charge() == 100


def test_round_up_kg_rounds_up():
    assert billing.round_up_kg(2.3) == 3


def test_summary_command(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    assert "Valid bookings: 11" in capsys.readouterr().out

# ---- my own tests below ----


def test_round_up_kg_minimum_and_exact():
    assert billing.round_up_kg(0.2) == 1
    assert billing.round_up_kg(4) == 4


def test_chargeable_weight_picks_higher():
    assert billing.chargeable_weight(2, 40, 30, 20) == 5
    assert billing.chargeable_weight(7.2, 10, 10, 10) == 8


def test_parse_amount_handles_commas_and_spaces():
    assert billing.parse_amount("Rs 1,250") == 1250
    assert billing.parse_amount(" 980 ") == 980


def test_discount_percent_inclusive_slabs():
    assert billing.discount_percent(4999) == 0
    assert billing.discount_percent(5000) == 5
    assert billing.discount_percent(19999) == 5
    assert billing.discount_percent(20000) == 10


def test_add_line_starts_fresh_list_by_default():
    first = billing.add_line("Parcel VPS1001", 100)
    second = billing.add_line("Parcel VPS1002", 90)
    assert first == [{"description": "Parcel VPS1001", "amount": 100}]
    assert second == [{"description": "Parcel VPS1002", "amount": 90}]


def test_invoice_total_includes_first_line():
    assert billing.invoice_total([{"amount": 3000}, {"amount": 2500}]) == {
        "subtotal": 5500,
        "discount": 275,
        "gst": 940,
        "total": 6165,
    }
    assert billing.invoice_total([{"amount": 4000}]) == {
        "subtotal": 4000,
        "discount": 0,
        "gst": 720,
        "total": 4720,
    }
    assert billing.invoice_total([]) == {
        "subtotal": 0,
        "discount": 0,
        "gst": 0,
        "total": 0,
    }


def test_binary_search_boundaries_and_empty():
    nums = [3, 8, 15, 21, 34, 55]
    assert algorithms.binary_search(nums, 3) == 0
    assert algorithms.binary_search(nums, 55) == 5
    assert algorithms.binary_search(nums, 4) == -1
    assert algorithms.binary_search([], 5) == -1


def test_merge_sort_stable_and_non_mutating():
    original = [42, 7, 19, 7, 3, 25]
    assert algorithms.merge_sort(original) == [3, 7, 7, 19, 25, 42]
    assert original == [42, 7, 19, 7, 3, 25]
    assert algorithms.merge_sort([]) == []

    rows = [
        ("VPS1003", "Karur"),
        ("VPS1001", "Madurai"),
        ("VPS1002", "Thanjavur"),
        ("VPS1011", "Madurai"),
        ("VPS1005", "Kumbakonam"),
    ]
    sorted_rows = algorithms.merge_sort(rows, key=lambda r: r[1])
    assert sorted_rows == [
        ("VPS1003", "Karur"),
        ("VPS1005", "Kumbakonam"),
        ("VPS1001", "Madurai"),
        ("VPS1011", "Madurai"),
        ("VPS1002", "Thanjavur"),
    ]


def test_find_duplicates_sorted_unique():
    ids = ["VPS1002", "VPS1005", "VPS1002", "VPS1009", "VPS1005", "VPS1002", "VPS1001"]
    assert algorithms.find_duplicates(ids) == ["VPS1002", "VPS1005"]
    assert algorithms.find_duplicates(["VPS1001", "VPS1002"]) == []
    assert algorithms.find_duplicates([]) == []


def test_top_k_heaviest_tie_breaking_and_limits():
    parcels = [
        ("VPS1001", 2.5),
        ("VPS1002", 0.8),
        ("VPS1003", 12),
        ("VPS1005", 4.2),
        ("VPS1008", 6.75),
        ("VPS1011", 9.1),
        ("VPS1012", 18.4),
        ("VPS1014", 2),
        ("VPS1016", 5),
        ("VPS1013", 12),
    ]
    assert algorithms.top_k_heaviest(parcels, 3) == ["VPS1012", "VPS1003", "VPS1013"]
    assert algorithms.top_k_heaviest(parcels, 0) == []
    assert algorithms.top_k_heaviest(parcels, -2) == []
    assert len(algorithms.top_k_heaviest(parcels, 50)) == len(parcels)


def test_build_graph_and_shortest_route():
    graph = algorithms.build_graph(
        [
            ("Tiruchirappalli", "Dindigul", 100),
            ("Dindigul", "Madurai", 65),
            ("Tiruchirappalli", "Pudukkottai", 55),
            ("Pudukkottai", "Madurai", 120),
            ("Ramanathapuram", "Rameswaram", 55),
        ]
    )
    assert algorithms.shortest_route(graph, "Tiruchirappalli", "Madurai") == (
        165,
        ["Tiruchirappalli", "Dindigul", "Madurai"],
    )
    assert algorithms.shortest_route(graph, "Madurai", "Madurai") == (0, ["Madurai"])
    assert algorithms.shortest_route(graph, "Tiruchirappalli", "Rameswaram") == (None, [])

    with pytest.raises(ValueError, match="Unknown town: Trichy"):
        algorithms.shortest_route(graph, "Trichy", "Madurai")


def test_parcel_services_inheritance_and_repr():
    express = models.make_parcel("VPS1002", "Kaveri Textiles", "Thanjavur", 0.8, " Express ")
    fragile = models.make_parcel("VPS1003", "Arul Pharma", "Karur", 12, "fragile")
    max_parcel = models.StandardParcel("VPS1001", "A", "B", 30)

    assert express.charge() == 90
    assert fragile.charge() == 305
    assert isinstance(fragile, models.FragileParcel)
    assert isinstance(fragile, models.StandardParcel)
    assert max_parcel.charge() == 640
    assert "StandardParcel('VPS1001', 'B', 30 kg, BOOKED)" == repr(max_parcel)
    assert fragile.to_dict() == {
        "parcel_id": "VPS1003",
        "sender": "Arul Pharma",
        "destination": "Karur",
        "service": "fragile",
        "weight_kg": 12,
        "charge": 305,
    }


@pytest.mark.parametrize(
    "parcel_id,sender,dest,weight",
    [
        ("VPS12", "Shop", "Madurai", 2),
        ("VP1010", "Shop", "Madurai", 2),
        ("VPS1001", "   ", "Madurai", 2),
        ("VPS1001", "Shop", "", 2),
        ("VPS1001", "Shop", "Madurai", 0),
        ("VPS1001", "Shop", "Madurai", -2),
        ("VPS1001", "Shop", "Madurai", 30.5),
        ("VPS1001", "Shop", "Madurai", True),
        ("VPS1001", "Shop", "Madurai", "5"),
    ],
)
def test_parcel_validation_errors(parcel_id, sender, dest, weight):
    with pytest.raises(ValueError):
        models.StandardParcel(parcel_id, sender, dest, weight)


def test_make_parcel_unknown_service():
    with pytest.raises(ValueError, match="Unknown service: overnight"):
        models.make_parcel("VPS1009", "Arul Pharma", "Ariyalur", 3, "overnight")


def test_parcel_status_transitions_and_invalid_moves():
    p = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    with pytest.raises(models.InvalidStatusError):
        p.mark_returned()

    p.advance()
    p.advance()
    p.advance()
    assert p.history == ["BOOKED", "IN_TRANSIT", "OUT_FOR_DELIVERY", "DELIVERED"]
    with pytest.raises(models.InvalidStatusError):
        p.advance()

    ret = models.make_parcel("VPS1002", "Kaveri Textiles", "Thanjavur", 0.8, "express")
    ret.advance()
    ret.mark_returned()
    assert ret.status == "RETURNED"
    with pytest.raises(models.InvalidStatusError):
        ret.advance()


def test_hub_operations_and_revenue():
    hub = models.Hub("Tiruchirappalli")
    p1 = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    p2 = models.make_parcel("VPS1002", "Kaveri Textiles", "Thanjavur", 0.8, "Express")
    p3 = models.make_parcel("VPS1003", "Arul Pharma", "Karur", 12, "fragile")
    p4 = models.make_parcel("VPS1004", "Meenakshi Sweets", "Madurai", 1, "standard")

    for p in (p1, p2, p3, p4):
        hub.add(p)

    assert len(hub) == 4
    assert [p.parcel_id for p in hub] == ["VPS1001", "VPS1002", "VPS1003", "VPS1004"]
    assert [p.parcel_id for p in hub.parcels_for("Madurai")] == ["VPS1001", "VPS1004"]
    assert hub.find("VPS9999") is None

    with pytest.raises(ValueError, match="Duplicate parcel id: VPS1002"):
        hub.add(models.make_parcel("VPS1002", "X", "Y", 1, "standard"))

    p2.advance()
    p2.mark_returned()
    assert hub.total_revenue() == 100 + 305 + 60
    assert hub.count_by_status() == {"BOOKED": 3, "RETURNED": 1}


def test_load_bookings_official_csv():
    hub, rejected = vps.load_bookings("data/bookings.csv")
    assert len(hub) == 11
    assert hub.total_revenue() == 2085
    assert [row["line"] for row in rejected] == [5, 9, 10, 12, 13, 18, 20]
    assert hub.find("VPS1003").sender == "Arul Pharma"


def test_cli_summary_exact_lines(capsys):
    code = vps.main(["summary", "data/bookings.csv"])
    out = capsys.readouterr().out.strip().splitlines()
    assert code == 0
    assert out == [
        "Valid bookings: 11",
        "Rejected rows: 7",
        "Total charge: Rs 2085",
        "By service: express=4, fragile=3, standard=4",
    ]


def test_cli_export_creates_dir_and_json(tmp_path, capsys):
    out_file = tmp_path / "nested" / "report.json"
    code = vps.main(["export", "data/bookings.csv", str(out_file)])
    captured = capsys.readouterr().out.strip()

    assert code == 0
    assert f"Wrote {out_file} (11 parcels)" == captured
    assert out_file.exists()

    import json
    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert data["valid_count"] == 11
    assert data["total_charge"] == 2085
    assert len(data["rejected"]) == 7
    assert len(data["parcels"]) == 11
    assert data["parcels"][0]["parcel_id"] == "VPS1001"
    assert data["parcels"][2]["sender"] == "Arul Pharma"


def test_cli_route_and_error_handling(tmp_path, capsys):
    assert vps.main(["route", "Tiruchirappalli", "Madurai"]) == 0
    assert "Tiruchirappalli -> Dindigul -> Madurai (165 km)" in capsys.readouterr().out

    assert vps.main(["route", "Tiruchirappalli", "Rameswaram"]) == 0
    assert "No route from Tiruchirappalli to Rameswaram" in capsys.readouterr().out

    custom_roads = tmp_path / "roads.csv"
    custom_roads.write_text("from,to,km\nTownA,TownB,42\n", encoding="utf-8")
    assert vps.main(["route", "TownA", "TownB", "--roads", str(custom_roads)]) == 0
    assert "TownA -> TownB (42 km)" in capsys.readouterr().out

    assert vps.main(["route", "Trichy", "Madurai"]) == 1
    assert "Error: Unknown town: Trichy" in capsys.readouterr().err

    assert vps.main(["summary", "missing.csv"]) == 1
    assert "Error: file not found: missing.csv" in capsys.readouterr().err
