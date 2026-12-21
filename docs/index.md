# PyCalendar API: Moroccan Holidays & Calendar Client for Python

<figure markdown="span">
    ![Calendar API Logo](assets/img/logo.webp){ width="350" }
  <figcaption>Calendar • API • Holidays • Morocco</figcaption>
</figure>

[![Latest Release](https://gitlab.com/ud-labs/py-calendar-api/-/badges/release.svg)](https://gitlab.com/ud-labs/py-calendar-api/-/releases)
[![PyPI version](https://img.shields.io/pypi/v/pycalendar-api.svg)](https://pypi.org/project/pycalendar-api/)
[![Python versions](https://img.shields.io/pypi/pyversions/pycalendar-api.svg)](https://pypi.org/project/pycalendar-api/)
[![PyPI downloads](https://img.shields.io/pypi/dm/pycalendar-api.svg)](https://pypi.org/project/pycalendar-api/)
[![License](https://img.shields.io/pypi/l/pycalendar-api.svg)](https://pypi.org/project/pycalendar-api/)

**PyCalendar API** is the **official** Python client of [Calendar-API.ma](https://calendar-api.ma).
Use it to fetch **Moroccan public holidays**, including the religious holidays of the **Hijri calendar**,
and to compute **business days**.

[Get started](getting-started.md){ .md-button .md-button--primary }
[Register for free](https://calendar-api.ma/console/register){ .md-button }

## Install

```bash
pip install pycalendar-api
```

## At a glance

```python
from datetime import date

from pycalendar_api import CalendarApi

with CalendarApi("YOUR_API_KEY") as api:
    # Is it a holiday?
    result = api.holidays.is_holiday(date(2026, 1, 14))
    print(result.is_holiday, result.description)

    # What is the next business day?
    print(api.bdays.next_date(date(2026, 1, 13)).next_date)

    # How many business days, weekend days and holidays in the month?
    print(api.tagged.month(2026, 1).counts)
```

```text title="Output"
True Nouvel An Amazigh
2026-01-15
TaggedDaysCount(business_days=20, weekend_days=9, holidays=2)
```

## Guides

<div class="grid cards" markdown>

-   :material-calendar-star: **[Holidays](guides/holidays.md)**

    Check a date, list the holidays of a year, follow the religious holidays until they are confirmed

-   :material-briefcase-clock: **[Business Days](guides/business-days.md)**

    Next and previous business day, lists and counts, start and end of a month, quarter, semester or year

-   :material-calendar-month: **[Tagged Calendar](guides/tagged-calendar.md)**

    Every day of a month or a year tagged as business day, weekend or holiday, ready for a calendar grid

-   :material-lightning-bolt: **[Async Client](guides/async.md)**

    The same operations with `async` / `await`

-   :material-tune: **[Configuration](guides/configuration.md)**

    Proxy, timeouts, retries, certificates, configuration file

-   :material-console: **[Command Line](guides/cli.md)**

    Create the configuration file, route to an internal server, check that the API is up

-   :material-alert-circle-outline: **[Error Handling](guides/error-handling.md)**

    Which exceptions to catch, and when

</div>

Before you rely on the results, read [How it Works](how-it-works.md): estimated dates, weekends, years covered.

## Useful links

- [API documentation](https://calendar-api.ma/api/v1/docs) and its [OpenAPI 3.1 schema](https://calendar-api.ma/schema/openapi.json)
- [API status](https://calendar-api.ma/health)
- [Source code](https://gitlab.com/ud-labs/py-calendar-api) and [changelog](CHANGELOG.md)

## Support

- Report a bug: [issue tracker](https://gitlab.com/ud-labs/py-calendar-api/-/issues)
- Ask a question: [support@calendar-api.ma](mailto:support@calendar-api.ma) or the [contact form](https://calendar-api.ma/contacts.html)
