# Business Days

A business day is neither a Saturday, nor a Sunday, nor a holiday of any type (national, religious or exceptional).

The examples below use this client:

```python
from datetime import date

from pycalendar_api import CalendarApi

api = CalendarApi.from_env()
```

## Get the next or previous business day

```python
print(api.bdays.next_date(date(2026, 1, 13)).next_date)
print(api.bdays.previous_date(date(2026, 1, 15)).previous_date)
```

```text title="Output"
2026-01-15
2026-01-13
```

January 14th is a holiday, so it is skipped. The date you pass is never returned, even when it is a business day.

## List the business days of a year or a month

```python
june = api.bdays.bdays_of(2026, month=6)

print(len(june))
print(june[0], june[-1])
```

```text title="Output"
21
2026-06-01 2026-06-30
```

Leave out `month` to get the whole year: `api.bdays.bdays_of(2026)`.

The result is a [`DateSeries`](../reference-docs/models.md#pycalendar_api.models.DateSeries): a sorted collection of dates. You can loop over it, index it and test it with `in`.

## Check a date

Test whether the date is in the business days of its month:

```python
print(date(2026, 6, 16) in june)
print(date(2026, 6, 17) in june)  # 1st Moharram
```

```text title="Output"
True
False
```

## List or count the business days between two dates

Both dates are **included**:

```python
days = api.bdays.between(date(2026, 1, 12), date(2026, 1, 16))
print([day.isoformat() for day in days])

print(api.bdays.count(date(2026, 1, 1), date(2026, 12, 31)).count)
```

```text title="Output"
['2026-01-12', '2026-01-13', '2026-01-15', '2026-01-16']
244
```

!!! warning "The range must contain a business day"

    The API returns an error, raised as `CalendarAPIClientError`, when the range holds no business day
    (a weekend alone, for instance) or when the start is after the end.

## Get the span of a period

`span()` returns the interval between the **last business day of the previous period** and the **last business day of the period**.
It is meant for calculations such as the performance of a month, from one closing price to the next.

```python
q1 = api.bdays.span(2026, quarter=1)
q2 = api.bdays.span(2026, quarter=2)

print(q1.key, q1.start_date, q1.end_date)
print(q2.key, q2.start_date, q2.end_date)
```

```text title="Output"
2026-Q1 2025-12-31 2026-03-31
2026-Q2 2026-03-31 2026-06-30
```

Successive spans are linked: a period starts where the previous one ends.

| Period | Call |
| --- | --- |
| Year | `api.bdays.span(2026)` |
| Semester | `api.bdays.span(2026, semester=1)` |
| Quarter | `api.bdays.span(2026, quarter=3)` |
| Month | `api.bdays.span(2026, month=7)` |

Pass only one of `semester`, `quarter` and `month`. Otherwise the client raises `CalendarAPIParamError`.

!!! warning "The start of a span is outside the period"

    A span is the interval `]start_date, end_date]`, while `between()` and `count()` include both dates.
    Remove one day to count the business days of a span:

    ```python
    count = api.bdays.count(q1.start_date, q1.end_date).count - 1
    print(count)
    ```

    ```text title="Output"
    60
    ```

## See also

- [Years covered](../how-it-works.md#years-covered): business days are overestimated for the years without religious holidays
- Reference: [`BDaysResource`](../reference-docs/domains.md#pycalendar_api.domains.bdays.BDaysResource), [`CalSpan`](../reference-docs/models.md#pycalendar_api.models.CalSpan), [`DaysCount`](../reference-docs/models.md#pycalendar_api.models.DaysCount)
