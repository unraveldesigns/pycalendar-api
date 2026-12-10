# Tagged Calendar

The Tagged Calendar returns **every day** of a month or a year with its kind: business day, weekend or holiday.
Use it to display a calendar.

The examples below use this client:

```python
from pycalendar_api import CalendarApi, DayKind

api = CalendarApi.from_env()
```

## Get a month

```python
january = api.tagged.month(2026, 1)

print(january.label)
print(january.counts)

for day in january:
    if day.day_kind == DayKind.HOLIDAY:
        print(day.label)
```

```text title="Output"
January 2026
TaggedDaysCount(business_days=20, weekend_days=9, holidays=2)
Jan 1 — Jour de l'AN
Jan 14 — Nouvel An Amazigh
```

## Get a year

```python
year = api.tagged.year(2026)

print(year.counts.total)
print(year.month(7).label)
```

```text title="Output"
365
July 2026
```

`year.months` lists the 12 months, and `year.days` all the days. The API covers the years **2000 to 2040**.

## Display a calendar

`weeks` holds the rows of the calendar: lists of 7 days, from Monday to Sunday. The days outside the month are `None`.
`weekday_labels` holds the column headers.

```python
MARKS = {DayKind.BUSINESS: " ", DayKind.WEEKEND: "-", DayKind.HOLIDAY: "*"}

print("  ".join(january.weekday_labels))
for week in january.weeks:
    print(" ".join(f"{day.date.day:>2}{MARKS[day.day_kind]}" if day else "   " for day in week))
```

```text title="Output"
MO  TU  WE  TH  FR  SA  SU
             1*  2   3-  4-
 5   6   7   8   9  10- 11-
12  13  14* 15  16  17- 18-
19  20  21  22  23  24- 25-
26  27  28  29  30  31-
```

## Read the kind of a day

| `DayKind` | Description |
| --- | --- |
| `BUSINESS` | Business day |
| `WEEKEND` | Saturday or Sunday, **even when a holiday falls on it** |
| `HOLIDAY` | Holiday falling on a weekday |

A day has exactly one kind, so the `counts` always add up to the number of days of the period.

To find every holiday, including those that fall on a weekend, test `is_holiday` instead:

```python
sunday = january.days[10]

print(sunday.date, sunday.day_kind, sunday.is_holiday)
print(sunday.label)
```

```text title="Output"
2026-01-11 WEEKEND True
Jan 11 — Manifeste de l'Indépendance
```

The label of an [estimated](holidays.md#follow-the-estimated-dates) religious holiday ends with ` (estimated)`.

!!! warning "Exceptional holidays are not tagged"

    The Tagged Calendar ignores the exceptional holidays, and tags them as regular days.
    March 23rd, 2026 (bridge day of Aid al Fitr) is tagged `BUSINESS`, although it is a day off.

    To compute business days, use [Business Days](business-days.md): it takes the exceptional holidays into account.

## See also

- Reference: [`TaggedCalendarResource`](../reference-docs/domains.md#pycalendar_api.domains.tagged.TaggedCalendarResource), [`TaggedMonth`](../reference-docs/models.md#pycalendar_api.models.TaggedMonth), [`TaggedDay`](../reference-docs/models.md#pycalendar_api.models.TaggedDay), [`DayKind`](../reference-docs/properties.md#pycalendar_api.properties.DayKind)
