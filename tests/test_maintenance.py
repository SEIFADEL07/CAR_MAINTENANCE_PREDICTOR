import pytest 
from datetime import date
from backend.maintenance import (
    calculate_maintenance , 
    get_maintenance_status ,
    calculate_date_maintenance ,
    get_date_status ,
    get_final_status
)

def test_normal_mileage():
    assert calculate_maintenance(23000,20000,5000) == 2000 
def test_upcoming_mileage():
    assert calculate_maintenance(24500,20000,5000) == 500
def test_due_mileage():
    assert calculate_maintenance(25000,20000,5000) == 0
def test_Overdue_mileage():
    assert calculate_maintenance(26000,20000,5000) == -1000
def test_missing_mileage():
    assert calculate_maintenance(23000,None , 5000) is None               


def test_normal_status():
    assert get_maintenance_status(2000) == "Not due yet"
def test_upcoming_status():
    assert get_maintenance_status(500) == "Upcoming"
def test_due_status():
    assert get_maintenance_status(0) == "Due"
def test_Overdue_status():
    assert get_maintenance_status(-1000) =="Overdue"
def test_unknown_status():
    assert get_maintenance_status(None) == "Unknown"

def test_negative_mileage():
    with pytest.raises(ValueError):
        calculate_maintenance(-1000,20000,5000)
def test_invalid_service_history():
    with pytest.raises(ValueError):
        calculate_maintenance(15000,20000,5000)
def test_invalid_interval():
    with pytest.raises(ValueError):
        calculate_maintenance(23000,20000,0) 

def test_date_calculation():
    assert calculate_date_maintenance(date.today(), 1) in range(28, 32)

def test_date_upcoming():
    assert get_date_status(15) == "Upcoming"

def test_date_due():
    assert get_date_status(0) == "Due"

def test_date_overdue():
    assert get_date_status(-10) == "Overdue"

def test_date_normal():
    assert get_date_status(60) == "Not due yet"

def test_missing_date():
    assert calculate_date_maintenance(None, 6) is None

def test_unknown_date_status():
    assert get_date_status(None) == "Unknown"

def test_final_overdue():
    assert get_final_status("Overdue", "Not due yet") == "Overdue"

def test_final_due():
    assert get_final_status("Upcoming", "Due") == "Due"

def test_final_upcoming():
    assert get_final_status("Upcoming", "Not due yet") == "Upcoming"

def test_final_normal():
    assert get_final_status("Not due yet", "Not due yet") == "Not due yet"

def test_final_unknown():
    assert get_final_status("Unknown", "Not due yet") == "Unknown"

def test_overdue_with_unknown():
    assert get_final_status("Unknown", "Overdue") == "Overdue"                                       
       