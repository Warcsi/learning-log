# checks/helpers.py: small helpers shared by several checks
from datetime import date, datetime, timedelta


def last_business_day(today=None):
    """The last working day before today: Monday -> Friday. (Holidays: not yet.)"""
    today = today or date.today()
    day = today - timedelta(days=1)
    while day.weekday() >= 5:  # 5 = Saturday, 6 = Sunday
        day -= timedelta(days=1)
    return day


def sap_date(day):
    """date(2026, 12, 11) -> '20261211', the format SAP tables use."""
    return day.strftime("%Y%m%d")

def sap_datetime(date_text, time_text="000000"):
    """SAP 'YYYYMMDD' + 'HHMMSS' -> datetime. Returns None if the format is unexpected."""
    try:
        return datetime.strptime(date_text + time_text, "%Y%m%d%H%M%S")
    except ValueError:
        return None