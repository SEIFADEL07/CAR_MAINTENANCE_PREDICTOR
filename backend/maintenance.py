from datetime import date
from dateutil.relativedelta import relativedelta 


def calculate_maintenance(current_mileage, last_service, interval):

    if current_mileage < 0:
        raise ValueError("Current mileage cannot be negative")

    if interval <= 0:
        raise ValueError("Interval must be positive")

    if last_service is None:
        return None

    if last_service < 0:
        raise ValueError("Last service cannot be negative")

    if last_service > current_mileage:
        raise ValueError("Last service cannot exceed current mileage")

    next_service = last_service + interval
    remaining = next_service - current_mileage

    return remaining


def get_maintenance_status(remaining):
    if remaining is None:
        return "Unknown"
    if remaining < 0 :
        return "Overdue"

    elif remaining ==0:
        return "Due"

    elif remaining <=1000:
        return "Upcoming"

    else:
        return "Not due yet"


def calculate_date_maintenance(last_date, interval_months):

    if last_date is None:
        return None

    if last_date > date.today():
        raise ValueError("Last service date cannot be in the future")

    if interval_months <= 0:
        raise ValueError("Month interval must be positive")

    next_date = last_date + relativedelta(months=interval_months)
    remaining_days = (next_date - date.today()).days

    return remaining_days

def get_date_status(remaining_days):
    if remaining_days is None:
        return "Unknown"
    if remaining_days <0:
        return "Overdue"

    elif remaining_days ==0:
        return "Due"

    elif remaining_days <=30:
        return "Upcoming"

    else:
        return "Not due yet"

def get_final_status(mileage_status , date_status):
    if "Overdue" in (mileage_status , date_status):
        return "Overdue"

    elif "Due" in (mileage_status , date_status):
        return "Due"

    elif "Unknown" in (mileage_status , date_status):
        return "Unknown"

    elif "Upcoming" in (mileage_status , date_status):
        return "Upcoming"

    else:
        return "Not due yet"

