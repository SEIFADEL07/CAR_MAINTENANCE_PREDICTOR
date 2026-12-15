import sqlite3
from pathlib import Path
from datetime import date
DB_PATH = Path(__file__).resolve().parent.parent / "database" / "car_health.db"

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")

    return connection



def create_tables():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS vehicles (
           vehicle_id INTEGER PRIMARY KEY AUTOINCREMENT,
           brand TEXT NOT NULL ,
           model TEXT NOT NULL ,
           year INTEGER NOT NULL ,
           engine TEXT NOT NULL ,
           current_mileage INTEGER NOT NULL 
                CHECK(current_mileage  >=0) 
        )           
    """) 

    connection.execute("""
    CREATE TABLE IF NOT EXISTS service_history (
    service_id INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id INTEGER NOT NULL ,
    service_type TEXT NOT NULL ,
    service_date TEXT NOT NULL ,
    service_mileage INTEGER NOT NULL
     CHECK (service_mileage >=0) ,
    notes TEXT ,
    FOREIGN KEY(vehicle_id)
    REFERENCES vehicles(vehicle_id)
    )
    """)

    connection.execute("""
    CREATE TABLE IF NOT EXISTS maintenance_intervals (
        interval_id INTEGER PRIMARY KEY AUTOINCREMENT,
        service_type TEXT NOT NULL UNIQUE,

        interval_km INTEGER CHECK(interval_km > 0),
        interval_months INTEGER CHECK(interval_months > 0),

        CHECK(
            interval_km IS NOT NULL
            OR interval_months IS NOT NULL
        )
    )
""")
    

    connection.commit()
    connection.close()

def add_vehicle(brand, model, year, engine, current_mileage):

    
    if not isinstance(brand, str) or not brand.strip():
        raise ValueError("Invalid brand")

    if not isinstance(model, str) or not model.strip():
        raise ValueError("Invalid model")

    if type(year) is not int or not 1886 <= year <= date.today().year:
        raise ValueError("Invalid vehicle year")

    if not isinstance(engine, str) or not engine.strip():
        raise ValueError("Invalid engine")

    if type(current_mileage) is not int or current_mileage < 0:
        raise ValueError("Invalid mileage")

    
    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO vehicles
            (brand, model, year, engine, current_mileage)
            VALUES (?, ?, ?, ?, ?)
        """, (
            brand.strip(),
            model.strip(),
            year,
            engine.strip(),
            current_mileage
        ))

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()



def get_vehicle_by_id(vehicle_id):
    connection = get_connection()

    try:
        cursor = connection.execute("""
            SELECT * FROM vehicles
            WHERE vehicle_id = ?
        """, (vehicle_id,))
        return cursor.fetchone()
    finally:
        connection.close()

def get_all_vehicles():
    connection = get_connection()

    try:
        cursor = connection.execute("""
            SELECT * FROM vehicles
        """)

        return cursor.fetchall()

    finally:
        connection.close()

def update_vehicle_mileage(vehicle_id,new_mileage):
    vehicle =get_vehicle_by_id(vehicle_id)
    if vehicle is None:
        raise ValueError("Vehicle not found")
    if new_mileage <0 :
        raise ValueError("Mileage cannot be negative")
    if new_mileage < vehicle[5]:
        raise ValueError("New mileage cannot be lower than current mileage")

    connection=get_connection()
    cursor =connection.execute("""
         UPDATE vehicles
         SET current_mileage =?
         WHERE vehicle_id = ?
         """ ,(new_mileage , vehicle_id)
    )
    connection.commit()
    connection.close()     
    return cursor.rowcount

def update_vehicle(vehicle_id , model , engine , year ,brand):
    vehicle=get_vehicle_by_id(vehicle_id)
    current_year = date.today().year
    if vehicle is None:
        raise ValueError(" vehicle not found")
    if brand is None or not brand.strip():
        raise ValueError("Brand cannot be empty")
    if year is None or year<1886 or year>current_year:
        raise ValueError("invalid year")
    
    if model is None or not model.strip():
        raise ValueError("Model cannot be empty")

    if engine is None or not engine.strip():
        raise ValueError("Engine cannot be empty")

    

    connection = get_connection()
    cursor=connection.execute("""
    UPDATE vehicles
    SET model = ?,
    brand = ?,
    year = ?,
    engine = ?
    WHERE vehicle_id= ?
    """,(model , brand , year , engine,vehicle_id))
    connection.commit()
    connection.close()
    return cursor.rowcount
    



def delete_vehicle(vehicle_id):
    vehicle=get_vehicle_by_id(vehicle_id)   
    if vehicle is None:
        raise ValueError("vechile not found")
    connection=get_connection()
    cursor=connection.execute("""
        DELETE FROM vehicles 
        WHERE vehicle_id =?
        """,(vehicle_id,)
    )
    connection.commit()
    connection.close()

    return cursor.rowcount


def add_service(vehicle_id , service_type , service_date , service_mileage ,notes=None):
    vehicle=get_vehicle_by_id(vehicle_id)
    if vehicle is None:
        raise ValueError(" vehicle not found")
    if service_type is None or not service_type.strip():
        raise ValueError("service type cannot be empty")

    try:
        parsed_date =date.fromisoformat(service_date)
    except (ValueError,TypeError):
        raise ValueError("Invalid service date")

    if parsed_date>date.today():
        raise ValueError("service date cannot be in the future")

    if service_mileage <0 or service_mileage>vehicle[5]:
        raise ValueError("Invalid servie mileage")

    connection=get_connection()
    cursor =connection.execute("""
    INSERT INTO service_history(
    vehicle_id ,
    service_type ,
    service_date ,
    service_mileage,
    notes)
    VALUES(?,?,?,?,?)
    """,(vehicle_id ,service_type ,parsed_date.isoformat(),service_mileage ,notes)
)
    connection.commit()
    connection.close()
    return cursor.lastrowid

def get_service_history(vehicle_id):
    vehicle=get_vehicle_by_id(vehicle_id)
    if vehicle is None:
        raise ValueError("vehicle not found")
    
    connection=get_connection()
    cursor=connection.execute("""
    SELECT * FROM service_history
    WHERE vehicle_id = ?
    ORDER BY service_date DESC , service_id DESC
    """,(vehicle_id,))
    services = cursor.fetchall()
    connection.close()
    return services

def get_latest_service(vehicle_id , service_type):
    vehicle=get_vehicle_by_id(vehicle_id)
    if vehicle is None:
        raise ValueError("vehicle not found")
    if service_type is None or not service_type.strip():
        raise ValueError("Invalid service_type")
    connection=get_connection()
    cursor=connection.execute("""
    SELECT * FROM service_history
    WHERE vehicle_id = ?
    AND LOWER(TRIM(service_type))=LOWER(TRIM(?))
    ORDER BY service_date DESC , service_id DESC
    LIMIT 1 
    """,(vehicle_id,service_type))
    last_services=cursor.fetchone()
    connection.close()
    return last_services


def get_service_by_id(service_id):
    if service_id is None:
        raise ValueError("invalid service id")

    connection=get_connection()
    cursor=connection.execute("""
    SELECT * FROM service_history
    WHERE service_id= ?
    """,(service_id,)
    )
    servicedone = cursor.fetchone()
    connection.close()
    return servicedone


def update_service(service_id, service_date ,service_type,service_mileage ,notes):
    service=get_service_by_id(service_id)
    if service is None:
        raise ValueError("invalid service id")
    
    vehicle =get_vehicle_by_id(service[1])
    parsed_date =date.fromisoformat(service_date)

    if parsed_date > date.today():
        raise ValueError(" service date cannot be in the future")
    if service_type is None or not service_type.strip():
        raise ValueError(" invalid service type")
    if service_mileage <=0 or service_mileage > vehicle[5]:
            raise ValueError("Invalid servie mileage")

    connection=get_connection()
    cursor=connection.execute("""
    UPDATE service_history
    SET service_date = ?,
    service_type =?,
    service_mileage=?,
    notes = ?
    WHERE service_id =?
    """,(parsed_date.isoformat() , service_type,service_mileage , notes,service_id)
    )
    connection.commit()
    connection.close()
    return cursor.rowcount

def delete_service(service_id):
    service=get_service_by_id(service_id)
    if service is None:
        raise ValueError("invalid service")

    connection=get_connection()
    cursor=connection.execute("""
    DELETE FROM service_history
    WHERE service_id = ?
    """ ,(service_id,)
    )
    connection.commit()
    connection.close()
    return cursor.rowcount
     
def add_maintenance_interval(service_type, interval_km, interval_months):

    if service_type is None or not service_type.strip():
        raise ValueError("Invalid service type")

    service_type = service_type.strip().lower()

    if interval_km is None and interval_months is None:
        raise ValueError("At least one interval is required")

    if interval_km is not None and interval_km <= 0:
        raise ValueError("Invalid km interval")

    if interval_months is not None and interval_months <= 0:
        raise ValueError("Invalid months interval")

    if get_maintenance_interval(service_type) is not None:
        raise ValueError("Maintenance interval already exists")

    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO maintenance_intervals
            (service_type, interval_km, interval_months)
            VALUES (?, ?, ?)
        """, (service_type, interval_km, interval_months))

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()

def get_maintenance_interval(service_type):
    if service_type is None or not service_type.strip().lower():
        raise ValueError("invalid service type")
    service_type = service_type.strip().lower()
    connection=get_connection()
    cursor=connection.execute("""
    SELECT * FROM maintenance_intervals
    WHERE service_type = ?
    """,(service_type,)
    )
    maintenance_intervals=cursor.fetchone()
    connection.close()
    return maintenance_intervals

def update_maintenance_intervals(service_type, interval_km, interval_months):

    if service_type is None or not service_type.strip():
        raise ValueError("Invalid service type")

    service_type = service_type.strip().lower()

    if interval_km is None and interval_months is None:
        raise ValueError("At least one interval is required")

    if interval_km is not None and interval_km <= 0:
        raise ValueError("Invalid km interval")

    if interval_months is not None and interval_months <= 0:
        raise ValueError("Invalid months interval")

    maintenance_interval = get_maintenance_interval(service_type)

    if maintenance_interval is None:
        raise ValueError("Maintenance interval not found")

    connection = get_connection()

    try:
        cursor = connection.execute("""
            UPDATE maintenance_intervals
            SET interval_km = ?, interval_months = ?
            WHERE LOWER(TRIM(service_type)) = ?
        """, (interval_km, interval_months, service_type))

        connection.commit()
        return cursor.rowcount

    finally:
        connection.close()


def delete_maintenance_interval(service_type):
    if service_type is None or not service_type.strip().lower():
        raise ValueError("invalid service type ")
    service_type = service_type.strip().lower()
    maintenance_interval=get_maintenance_interval(service_type)
    if maintenance_interval is None:
        raise  ValueError("maintenance interval invalid")
    connection=get_connection()
    cursor=connection.execute("""
    DELETE FROM maintenance_intervals 
    WHERE service_type = ?
    """,(service_type ,)
    )
    connection.commit()
    connection.close()
    return cursor.rowcount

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


if __name__ == "__main__":

    try:
        print(add_maintenance_interval("test_km", 5000, None))

        print(add_maintenance_interval("test_months", None, 12))

        print(add_maintenance_interval("test_both", 10000, 6))

        print(update_maintenance_intervals("test_km", 7000, None))

        print(get_maintenance_interval("test_km"))

        print(get_maintenance_interval("test_months"))

    except Exception as e:
        print(e)   