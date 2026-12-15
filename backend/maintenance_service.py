from datetime import date

from database import (
    get_vehicle_by_id,
    get_latest_service,
    get_maintenance_interval
)

from maintenance import (
    calculate_maintenance,
    get_maintenance_status,
    calculate_date_maintenance,
    get_date_status,
    get_final_status
)


def unknown_prediction(vehicle_id, service_type, reason):

    return {
        "vehicle_id": vehicle_id,
        "service_type": service_type,
        "remaining_km": None,
        "remaining_days": None,
        "mileage_status": "Unknown",
        "date_status": "Unknown",
        "final_status": "Unknown",
        "reason": reason
    }


def get_maintenance_prediction(vehicle_id, service_type):

    # 1. Validate service type
    if not service_type or not service_type.strip():
        raise ValueError("Invalid service type")

    service_type = service_type.strip()

    # 2. Get vehicle
    vehicle = get_vehicle_by_id(vehicle_id)

    if vehicle is None:
        raise ValueError("Vehicle not found")

    # 3. Get latest service
    service = get_latest_service(vehicle_id, service_type)

    if service is None:
        return unknown_prediction(
        vehicle_id,
        service_type,
        "No service history found"
    )

    # 4. Get maintenance interval
    interval = get_maintenance_interval(service_type)

    if interval is None:
        return unknown_prediction(
        vehicle_id,
        service_type,
        "Maintenance interval not configured"
    )

    # 5. Extract data
    current_mileage = vehicle[5]

    last_service_date = date.fromisoformat(service[3])
    last_service_mileage = service[4]

    interval_km = interval[2]
    interval_months = interval[3]

    remaining_km = None
    remaining_days = None

    mileage_status = "Not applicable"
    date_status = "Not applicable"

# Mileage-based calculation
    if interval_km is not None:

     remaining_km = calculate_maintenance(
        current_mileage,
        last_service_mileage,
        interval_km
    )

    mileage_status = get_maintenance_status(
        remaining_km
    )

# Time-based calculation
    if interval_months is not None:

     remaining_days = calculate_date_maintenance(
        last_service_date,
        interval_months
    )

    date_status = get_date_status(
        remaining_days
    )

# Final status
    if interval_km is None and interval_months is None:

     return unknown_prediction(
        vehicle_id,
        service_type,
        "No applicable maintenance limits"
    )

    elif interval_km is None:

     final_status = date_status

    elif interval_months is None:

     final_status = mileage_status

    else:

     final_status = get_final_status(
        mileage_status,
        date_status
    )

    # 9. Return structured result
    return {
        "vehicle_id": vehicle_id,
        "service_type": service_type,
        "remaining_km": remaining_km,
        "remaining_days": remaining_days,
        "mileage_status": mileage_status,
        "date_status": date_status,
        "final_status": final_status,
        "reason": None
    }

    
    