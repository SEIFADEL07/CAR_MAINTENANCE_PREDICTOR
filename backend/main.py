from database import (
    get_vehicle_by_id,
    get_latest_service,
    get_maintenance_interval
)
from datetime import date
from maintenance import (
    calculate_maintenance,
    get_maintenance_status,
    calculate_date_maintenance,
    get_date_status,
    get_final_status
    )
from maintenance_service import get_maintenance_prediction

try:

    vehicle_id = int(input("Enter vehicle ID: "))
    service_type = input("Enter service type: ")

    result = get_maintenance_prediction(
        vehicle_id,
        service_type
    )

    for key, value in result.items():
        print(f"{key}: {value}")

except ValueError as e:
    print(f"Error: {e}")