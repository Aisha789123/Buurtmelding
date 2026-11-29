from meldingen import db
from meldingen.rules import can_change, in_amsterdam, validate_new

GOOD = {"category": "afval", "description": "Grofvuil naast de container", "lat": 52.312, "lng": 4.95}


def test_places_in_and_outside_amsterdam():
    assert in_amsterdam(52.3676, 4.9041)       # Dam
    assert in_amsterdam(52.3121, 4.9470)       # Zuidoost
    assert not in_amsterdam(52.0907, 5.1214)   # Utrecht


def test_good_melding_has_no_errors():
    assert validate_new(GOOD) == []


def test_bad_melding():
    errors = validate_new({"category": "vuurwerk", "description": "kort", "lat": None, "lng": None})
    assert len(errors) == 3


def test_melding_in_utrecht_is_refused():
    errors = validate_new({**GOOD, "lat": 52.09, "lng": 5.12})
    assert errors == ["Deze plek ligt niet in Amsterdam"]


def test_status_flow():
    assert can_change("nieuw", "in_behandeling")
    assert can_change("afgehandeld", "heropend")
    assert not can_change("nieuw", "afgehandeld")      # eerst in behandeling
    assert not can_change("afgewezen", "nieuw")


def test_database(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.init_db()

    melding = db.create("afval", "Grofvuil naast de container", 52.31, 4.95)
    assert melding["status"] == "nieuw"

    db.update_status(melding["id"], "in_behandeling")
    assert db.get(melding["id"])["status"] == "in_behandeling"
    assert len(db.list_all(status="nieuw")) == 0
