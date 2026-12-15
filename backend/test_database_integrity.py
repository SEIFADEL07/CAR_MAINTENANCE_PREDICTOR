import pytest
import sqlite3
import database


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test.db"
    )

    database.create_tables()

def test_persistence(test_db):

    vehicle_id = database.add_vehicle(
        "Toyota", "Corolla", 2020, "1.6L", 20000
    )

    vehicle = database.get_vehicle_by_id(vehicle_id)

    assert vehicle is not None
    assert vehicle[1] == "Toyota"
    assert vehicle[5] == 20000

def test_vehicle_isolation(test_db):

    car1 = database.add_vehicle(
        "Toyota", "Corolla", 2020, "1.6L", 20000
    )

    car2 = database.add_vehicle(
        "BMW", "M4", 2025, "3.0L", 30000
    )

    database.add_service(
        car1, "oil change", "2026-12-01",
        18000, "Test service"
    )

    history1 = database.get_service_history(car1)
    history2 = database.get_service_history(car2)

    assert len(history1) == 1
    assert len(history2) == 0



def test_invalid_foreign_key(test_db):

    connection = database.get_connection()

    try:
        with pytest.raises(sqlite3.IntegrityError):

            connection.execute("""
                INSERT INTO service_history
                (
                    vehicle_id,
                    service_type,
                    service_date,
                    service_mileage,
                    notes
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                9999,
                "oil change",
                "2026-12-01",
                10000,
                "Invalid vehicle"
            ))

            connection.commit()

    finally:
        connection.close()        

@pytest.mark.parametrize("brand, model, year, engine, mileage", [
    ("", "Corolla", 2020, "1.6L", 20000),
    ("Toyota", "", 2020, "1.6L", 20000),
    ("Toyota", "Corolla", 1500, "1.6L", 20000),
    ("Toyota", "Corolla", 2050, "1.6L", 20000),
    ("Toyota", "Corolla", 2020, "", 20000),
    ("Toyota", "Corolla", 2020, "1.6L", -100),
    ("   ", "Corolla", 2020, "1.6L", 20000),
])
def test_invalid_vehicle(test_db, brand, model, year, engine, mileage):

    with pytest.raises(ValueError):
        database.add_vehicle(
            brand, model, year, engine, mileage
        )