# Holidays

The examples below use this client:

```python
from datetime import date

from pycalendar_api import CalendarApi

api = CalendarApi.from_env()
```

## Check a date

```python
result = api.holidays.is_holiday(date(2026, 1, 14))
print(result)
```

```text title="Output"
HolidayCheckResult(date=datetime.date(2026, 1, 14), is_holiday=True, description='Nouvel An Amazigh', holiday_type=<CalHolidayType.NATIONAL: 'National'>, status=<CalHolidayStatus.OFFICIAL: 'Official'>, country_code='MA')
```

When the date is not a holiday, `is_holiday` is `False` and `description`, `holiday_type` and `status` are `None`.

!!! note "Weekends are not holidays"

    `is_holiday` is `False` for an ordinary Saturday or Sunday. To know if a day is worked, see [Business Days](business-days.md#check-a-date).

## List the holidays of a year

```python
holidays = api.holidays.year(2026)

for holiday in sorted(holidays, key=lambda h: h.date)[:3]:
    print(holiday.date, holiday.holiday_type, holiday.description)
```

```text title="Output"
2026-01-01 National Jour de l'AN
2026-01-11 National Manifeste de l'Indépendance
2026-01-14 National Nouvel An Amazigh
```

!!! note "Sort the results yourself"

    The API does not return the holidays in chronological order.

## List the holidays of several years

```python
holidays = api.holidays.years([2025, 2026])
```

A request accepts **10 years at most**. Beyond that, split the years:

```python
from itertools import batched

holidays = [
    holiday
    for years in batched(range(2010, 2027), 10)
    for holiday in api.holidays.years(years)
]
```

## Filter by type

`year()` and `years()` accept a `holiday_type`:

```python
from pycalendar_api import CalHolidayType

religious = api.holidays.year(2026, holiday_type=CalHolidayType.RELIGIOUS)
```

| `CalHolidayType` | Value | Description |
| --- | --- | --- |
| `NATIONAL` | `"National"` | Fixed date holiday |
| `RELIGIOUS` | `"Religious"` | Holiday of the Hijri calendar, its date changes every year |
| `EXCEPTIONAL` | `"Exceptional"` | One-off or bridge holiday |

!!! tip "Do not match on the description"

    Descriptions are in French, and the same holiday can be worded differently from one year to another.
    Rely on the `date` and the `holiday_type`.

## Follow the estimated dates

Religious holidays depend on the moon sighting. Their `status` tells whether the date is confirmed:

| `CalHolidayStatus` | Value | Description |
| --- | --- | --- |
| `OFFICIAL` | `"Official"` | The date is confirmed |
| `ESTIMATED` | `"Estimated"` | Religious holiday, before the moon sighting. **The date may shift by one day** |

```python
from pycalendar_api import CalHolidayStatus

estimated = [h for h in api.holidays.year(2027) if h.status == CalHolidayStatus.ESTIMATED]

for holiday in sorted(estimated, key=lambda h: h.date):
    print(holiday.date, holiday.description)
```

```text title="Output in December 2026"
2027-03-27 Aid al Fitr
2027-03-28 Aid al Fitr
2027-05-17 Aid al Adha
2027-05-18 Aid al Adha
```

When an estimated date gets close, poll the API every hour to know as soon as it is confirmed.

Estimates are not available for every future year, see [Years covered](../how-it-works.md#years-covered).

## See also

- Reference: [`HolidaysResource`](../reference-docs/domains.md#pycalendar_api.domains.holidays.HolidaysResource), [`Holiday`](../reference-docs/models.md#pycalendar_api.models.Holiday), [`HolidayCheckResult`](../reference-docs/models.md#pycalendar_api.models.HolidayCheckResult), [`CalHolidayType`](../reference-docs/properties.md#pycalendar_api.properties.CalHolidayType), [`CalHolidayStatus`](../reference-docs/properties.md#pycalendar_api.properties.CalHolidayStatus)
