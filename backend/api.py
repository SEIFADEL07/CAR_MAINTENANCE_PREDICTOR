from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from maintenance_service import get_maintenance_prediction

from database import (
    get_connection,
    get_all_vehicles,
    get_vehicle_by_id,
    add_vehicle,
    update_vehicle,
    delete_vehicle,
    update_vehicle_mileage,
    get_service_history,
    get_latest_service,
    get_service_by_id,
    add_service,
    update_service,
    delete_service,
    get_maintenance_interval,
    add_maintenance_interval,
    update_maintenance_intervals,
    delete_maintenance_interval
)


# ========================================
# APPLICATION
# ========================================

app = FastAPI(
    title="Car Health Predictor",
    version="1.0.0"
)


# ========================================
# MODELS
# ========================================

class VehicleCreate(BaseModel):
    brand: str
    model: str
    year: int
    engine: str
    current_mileage: int


class VehicleUpdate(BaseModel):
    brand: str
    model: str
    year: int
    engine: str


class MileageUpdate(BaseModel):
    current_mileage: int


class ServiceCreate(BaseModel):
    service_type: str
    service_date: str
    service_mileage: int
    notes: str = ""


class IntervalCreate(BaseModel):
    service_type: str
    interval_km: int | None = None
    interval_months: int | None = None


class IntervalUpdate(BaseModel):
    interval_km: int | None = None
    interval_months: int | None = None


# ========================================
# HELPER FUNCTIONS
# ========================================

def vehicle_to_dict(v):
    return {
        "vehicle_id": v[0],
        "brand": v[1],
        "model": v[2],
        "year": v[3],
        "engine": v[4],
        "current_mileage": v[5]
    }


def service_to_dict(s):
    return {
        "service_id": s[0],
        "vehicle_id": s[1],
        "service_type": s[2],
        "service_date": s[3],
        "service_mileage": s[4],
        "notes": s[5]
    }


def interval_to_dict(i):
    return {
        "interval_id": i[0],
        "service_type": i[1],
        "interval_km": i[2],
        "interval_months": i[3]
    }


def require_vehicle(vehicle_id):
    vehicle = get_vehicle_by_id(vehicle_id)

    if vehicle is None:
        raise HTTPException(404, "Vehicle not found")

    return vehicle


def require_service(service_id):
    service = get_service_by_id(service_id)

    if service is None:
        raise HTTPException(404, "Service not found")

    return service


def require_interval(service_type):
    interval = get_maintenance_interval(service_type)

    if interval is None:
        raise HTTPException(
            404,
            "Maintenance interval not found"
        )

    return interval


def get_all_maintenance_intervals():
    connection = get_connection()

    try:
        cursor = connection.execute("""
            SELECT
                interval_id,
                service_type,
                interval_km,
                interval_months
            FROM maintenance_intervals
            ORDER BY interval_id
        """)

        return cursor.fetchall()

    finally:
        connection.close()


# ========================================
# GENERAL ENDPOINTS
# ========================================

@app.get("/", tags=["General"])
def home():
    return {
        "message": "Car Health Predictor API"
    }


@app.get("/health", tags=["General"])
def health():
    return {
        "status": "running"
    }


# ========================================
# VEHICLE API
# ========================================

# Get all vehicles

@app.get("/vehicles", tags=["Vehicles"])
def list_vehicles():

    vehicles = get_all_vehicles()

    return [
        vehicle_to_dict(v)
        for v in vehicles
    ]


# Get specific vehicle

@app.get("/vehicles/{vehicle_id}", tags=["Vehicles"])
def get_vehicle(vehicle_id: int):

    vehicle = require_vehicle(vehicle_id)

    return vehicle_to_dict(vehicle)


# Create vehicle

@app.post(
    "/vehicles",
    status_code=201,
    tags=["Vehicles"]
)
def create_vehicle(vehicle: VehicleCreate):

    try:
        vehicle_id = add_vehicle(
            brand=vehicle.brand,
            model=vehicle.model,
            year=vehicle.year,
            engine=vehicle.engine,
            current_mileage=vehicle.current_mileage
        )

        return {
            "message": "Vehicle created successfully",
            "vehicle_id": vehicle_id
        }

    except ValueError as e:
        raise HTTPException(400, str(e))


# Update vehicle

@app.put(
    "/vehicles/{vehicle_id}",
    tags=["Vehicles"]
)
def edit_vehicle(
    vehicle_id: int,
    vehicle: VehicleUpdate
):

    require_vehicle(vehicle_id)

    try:
        update_vehicle(
            vehicle_id=vehicle_id,
            model=vehicle.model,
            engine=vehicle.engine,
            year=vehicle.year,
            brand=vehicle.brand
        )

        return {
            "message": "Vehicle updated successfully"
        }

    except ValueError as e:
        raise HTTPException(400, str(e))


# Update mileage

@app.patch(
    "/vehicles/{vehicle_id}/mileage",
    tags=["Vehicles"]
)
def edit_mileage(
    vehicle_id: int,
    data: MileageUpdate
):

    require_vehicle(vehicle_id)

    try:
        update_vehicle_mileage(
            vehicle_id=vehicle_id,
            new_mileage=data.current_mileage
        )

        return {
            "message": "Mileage updated successfully"
        }

    except ValueError as e:
        raise HTTPException(400, str(e))


# Delete vehicle

@app.delete(
    "/vehicles/{vehicle_id}",
    tags=["Vehicles"]
)
def remove_vehicle(vehicle_id: int):

    require_vehicle(vehicle_id)

    try:
        delete_vehicle(vehicle_id)

        return {
            "message": "Vehicle deleted successfully"
        }

    except ValueError as e:
        raise HTTPException(400, str(e))


# ========================================
# SERVICE HISTORY API
# ========================================

# Get vehicle service history

@app.get(
    "/vehicles/{vehicle_id}/services",
    tags=["Service History"]
)
def list_services(vehicle_id: int):

    require_vehicle(vehicle_id)

    services = get_service_history(vehicle_id)

    return [
        service_to_dict(s)
        for s in services
    ]


# Get latest service

@app.get(
    "/vehicles/{vehicle_id}/services/latest",
    tags=["Service History"]
)
def latest_service(
    vehicle_id: int,
    service_type: str
):

    require_vehicle(vehicle_id)

    try:
        service = get_latest_service(
            vehicle_id=vehicle_id,
            service_type=service_type
        )

        if service is None:
            raise HTTPException(404, "Service not found")

        return service_to_dict(service)

    except ValueError as e:
        raise HTTPException(400, str(e))


# Get specific service

@app.get(
    "/services/{service_id}",
    tags=["Service History"]
)
def retrieve_service(service_id: int):

    service = require_service(service_id)

    return service_to_dict(service)


# Create service

@app.post(
    "/vehicles/{vehicle_id}/services",
    status_code=201,
    tags=["Service History"]
)
def create_service(
    vehicle_id: int,
    service: ServiceCreate
):

    require_vehicle(vehicle_id)

    try:
        service_id = add_service(
            vehicle_id=vehicle_id,
            service_type=service.service_type,
            service_date=service.service_date,
            service_mileage=service.service_mileage,
            notes=service.notes
        )

        return {
            "message": "Service added successfully",
            "service_id": service_id
        }

    except ValueError as e:
        raise HTTPException(400, str(e))


# Update service

@app.put(
    "/services/{service_id}",
    tags=["Service History"]
)
def edit_service(
    service_id: int,
    service: ServiceCreate
):

    require_service(service_id)

    try:
        update_service(
            service_id=service_id,
            service_date=service.service_date,
            service_type=service.service_type,
            service_mileage=service.service_mileage,
            notes=service.notes
        )

        return {
            "message": "Service updated successfully"
        }

    except ValueError as e:
        raise HTTPException(400, str(e))


# Delete service

@app.delete(
    "/services/{service_id}",
    tags=["Service History"]
)
def remove_service(service_id: int):

    require_service(service_id)

    try:
        delete_service(service_id)

        return {
            "message": "Service deleted successfully"
        }

    except ValueError as e:
        raise HTTPException(400, str(e))


# ========================================
# MAINTENANCE INTERVALS API
# ========================================

# Get all intervals

@app.get(
    "/intervals",
    tags=["Maintenance Intervals"]
)
def list_intervals():

    intervals = get_all_maintenance_intervals()

    return [
        interval_to_dict(i)
        for i in intervals
    ]


# Get specific interval

@app.get(
    "/intervals/{service_type}",
    tags=["Maintenance Intervals"]
)
def retrieve_interval(service_type: str):

    try:
        interval = require_interval(service_type)

        return interval_to_dict(interval)

    except ValueError as e:
        raise HTTPException(400, str(e))


# Create interval

@app.post(
    "/intervals",
    status_code=201,
    tags=["Maintenance Intervals"]
)
def create_interval(data: IntervalCreate):

    try:
        interval_id = add_maintenance_interval(
            service_type=data.service_type,
            interval_km=data.interval_km,
            interval_months=data.interval_months
        )

        return {
            "message": "Maintenance interval created successfully",
            "interval_id": interval_id
        }

    except ValueError as e:
        raise HTTPException(400, str(e))


# Update interval

@app.put(
    "/intervals/{service_type}",
    tags=["Maintenance Intervals"]
)
def edit_interval(
    service_type: str,
    data: IntervalUpdate
):

    try:
        require_interval(service_type)

        update_maintenance_intervals(
            service_type=service_type,
            interval_km=data.interval_km,
            interval_months=data.interval_months
        )

        return {
            "message": "Maintenance interval updated successfully"
        }

    except ValueError as e:
        raise HTTPException(400, str(e))


# Delete interval

@app.delete(
    "/intervals/{service_type}",
    tags=["Maintenance Intervals"]
)
def remove_interval(service_type: str):

    try:
        require_interval(service_type)

        delete_maintenance_interval(
            service_type=service_type
        )

        return {
            "message": "Maintenance interval deleted successfully"
        }

    except ValueError as e:
        raise HTTPException(400, str(e))


# ========================================
# MAINTENANCE PREDICTION API
# ========================================

@app.get(
    "/vehicles/{vehicle_id}/prediction",
    tags=["Maintenance Prediction"]
)
def predict_maintenance(
    vehicle_id: int,
    service_type: str
):

    require_vehicle(vehicle_id)

    try:
        return get_maintenance_prediction(
            vehicle_id,
            service_type
        )

    except ValueError as e:
        raise HTTPException(400, str(e))