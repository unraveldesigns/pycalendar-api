# Getting Started

## Requirements

- **Python 3.12** or later
- **An API key**: [register for free](https://calendar-api.ma/console/register), then copy an active key from your console

## Install

```bash
pip install pycalendar-api
```

## Set your API key

Store the key in the `PYCALENDAR_APIKEY` environment variable rather than in your code.

=== "macOS / Linux"

    ```bash
    export PYCALENDAR_APIKEY="YOUR_API_KEY"
    ```

=== "Windows (PowerShell)"

    ```powershell
    $env:PYCALENDAR_APIKEY = "YOUR_API_KEY"
    ```

## Make your first request

```python
from datetime import date

from pycalendar_api import CalendarApi

api = CalendarApi.from_env()

result = api.holidays.is_holiday(date(2026, 1, 14))
print(result.is_holiday)
print(result.description)
print(result.holiday_type)
```

```text title="Output"
True
Nouvel An Amazigh
National
```

If the key is rejected, the client raises [`CalendarAPIAuthError`](guides/error-handling.md).

To check that the API is reachable, call `health()`. It does not need a key:

```python
print(api.health().api_status)
```

```text title="Output"
UP
```

The [command line](guides/cli.md) does the same with `pycalendar-api health`.

## Create the client

| How | Where the API key comes from |
| --- | --- |
| `CalendarApi("YOUR_API_KEY")` | The argument |
| `CalendarApi.from_env()` | The `PYCALENDAR_APIKEY` environment variable |
| `CalendarApi.from_config_file("pycalendar-api.toml")` | A [configuration file](guides/configuration.md#configuration-file) |

Create one client and reuse it: it keeps the connections to the server open. Close it when you are done, with `close()` or a `with` block:

```python
with CalendarApi.from_env() as api:
    print(api.bdays.next_date(date(2026, 1, 13)).next_date)
```

```text title="Output"
2026-01-15
```

## Pass dates

The operations expect `datetime.date` objects. `to_date` creates them from strings, ISO or day first:

```python
from pycalendar_api import to_date

print(to_date("2026-02-01"))
print(to_date("01/02/2026"))
```

```text title="Output"
2026-02-01
2026-02-01
```

## Next steps

- [Holidays](guides/holidays.md), [Business Days](guides/business-days.md) and [Tagged Calendar](guides/tagged-calendar.md): what the API can do
- [How it Works](how-it-works.md): estimated dates, weekends, years covered
- [Configuration](guides/configuration.md): if you are behind a proxy or need other timeouts
