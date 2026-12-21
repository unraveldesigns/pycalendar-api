# PyCalendar API: Official Python Client for Moroccan Holidays & Business Days

[![Release](https://gitlab.com/ud-labs/py-calendar-api/-/badges/release.svg)](https://gitlab.com/ud-labs/py-calendar-api/-/releases)
[![PyPI version](https://img.shields.io/pypi/v/pycalendar-api.svg)](https://pypi.org/project/pycalendar-api/)
[![Python versions](https://img.shields.io/pypi/pyversions/pycalendar-api.svg)](https://pypi.org/project/pycalendar-api/)
[![PyPI downloads](https://img.shields.io/pypi/dm/pycalendar-api.svg)](https://pypi.org/project/pycalendar-api/)
[![License](https://img.shields.io/pypi/l/pycalendar-api.svg)](https://pypi.org/project/pycalendar-api/)

**PyCalendar API** is the **official**, fully typed Python client of [Calendar-API.ma](https://calendar-api.ma).
Use it to fetch **Moroccan public holidays**, including the religious holidays of the **Hijri calendar**, and to compute **business days**.

🔗 [📚 Documentation](https://docs.calendar-api.ma) | [📝 Register for Free](https://calendar-api.ma/console/register) | [⚡ Live API Docs](https://calendar-api.ma/api/v1/docs) | [🟢 Health Check](https://calendar-api.ma/health)

## Features

- **Moroccan public holidays**: national, religious and exceptional, with the status (`Estimated` or `Official`) of the religious ones
- **Business days**: next, previous, list, count, and the start and end of a month, quarter, semester or year
- **Tagged calendar**: every day of a month or a year tagged `BUSINESS`, `WEEKEND` or `HOLIDAY`, ready for a calendar grid
- **Sync and async** clients, with the same operations
- **Typed results**: dataclasses, dates and enums instead of raw JSON
- **Configurable**: proxy, timeouts, retries, CA bundles and client certificates
- **Command line** (optional): create the configuration file, route to an internal server, check that the API is up

## Install

Python 3.12 or later is required.

```bash
pip install pycalendar-api
```

## Quick start

[Register for free](https://calendar-api.ma/console/register), copy an active API key from your console, and store it in an environment variable:

```bash
export PYCALENDAR_APIKEY="YOUR_API_KEY"
```

### Holidays

```python
from datetime import date

from pycalendar_api import CalendarApi

api = CalendarApi.from_env()  # or CalendarApi("YOUR_API_KEY")

result = api.holidays.is_holiday(date(2026, 1, 14))
print(result.is_holiday, result.description)

holidays = api.holidays.year(2026)
print(len(holidays))
```

```text
True Nouvel An Amazigh
20
```

### Business days

```python
print(api.bdays.next_date(date(2026, 1, 13)).next_date)
print(api.bdays.count(date(2026, 1, 1), date(2026, 12, 31)).count)

# From the last business day of the previous quarter to the last one of the quarter
q1 = api.bdays.span(2026, quarter=1)
print(q1.start_date, q1.end_date)
```

```text
2026-01-15
244
2025-12-31 2026-03-31
```

### Tagged calendar

```python
january = api.tagged.month(2026, 1)
print(january.counts)
print(january.days[13].label)
```

```text
TaggedDaysCount(business_days=20, weekend_days=9, holidays=2)
Jan 14 — Nouvel An Amazigh
```

### Async

```python
import asyncio

from pycalendar_api import AsyncCalendarApi


async def main():
    async with AsyncCalendarApi.from_env() as api:
        print((await api.bdays.next_date(date(2026, 1, 13))).next_date)


asyncio.run(main())
```

```text
2026-01-15
```

### Command line

```bash
pip install "pycalendar-api[cli]"

pycalendar-api init --api-key   # create the configuration file, the key is asked
pycalendar-api health           # check that the API is up
```

## Documentation

| | |
| --- | --- |
| [Getting Started](https://docs.calendar-api.ma/getting-started/) | API key, first request |
| [Holidays](https://docs.calendar-api.ma/guides/holidays/) | Check, list, filter, estimated dates |
| [Business Days](https://docs.calendar-api.ma/guides/business-days/) | Next, previous, count, spans |
| [Tagged Calendar](https://docs.calendar-api.ma/guides/tagged-calendar/) | Calendar grids |
| [Async Client](https://docs.calendar-api.ma/guides/async/) | `async` / `await` |
| [Configuration](https://docs.calendar-api.ma/guides/configuration/) | Proxy, timeouts, certificates, configuration file |
| [Command Line](https://docs.calendar-api.ma/guides/cli/) | Configuration file, internal server, health check |
| [Error Handling](https://docs.calendar-api.ma/guides/error-handling/) | Exceptions to catch |
| [How it Works](https://docs.calendar-api.ma/how-it-works/) | Estimated dates, weekends, years covered |

## Support

- 🐛 [Report a bug](https://gitlab.com/ud-labs/py-calendar-api/-/issues)
- ✉️ [support@calendar-api.ma](mailto:support@calendar-api.ma)
- 📝 [Contact form](https://calendar-api.ma/contacts.html)
