from datetime import date, datetime, timedelta
from typing import Optional


def get_month_range(d: Optional[date] = None) -> tuple[date, date]:
    if d is None:
        d = date.today()
    
    start = d.replace(day=1)
    if d.month == 12:
        end = d.replace(day=31)
    else:
        next_month = d.replace(month=d.month + 1, day=1)
        end = next_month - timedelta(days=1)
    
    return start, end


def get_week_range(d: Optional[date] = None) -> tuple[date, date]:
    if d is None:
        d = date.today()
    
    start = d - timedelta(days=d.weekday())
    end = start + timedelta(days=6)
    
    return start, end


def date_range(start: date, end: date) -> list[date]:
    delta = end - start
    return [start + timedelta(days=i) for i in range(delta.days + 1)]