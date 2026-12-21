# Error Handling

## Catch the errors

Two exceptions cover the failures of a request: `CalendarAPIError` for the errors of the API and of the client, `httpx.HTTPError` for the network.

```python
from datetime import date

import httpx

from pycalendar_api import CalendarApi, CalendarAPIAuthError, CalendarAPIError

try:
    with CalendarApi.from_env() as api:
        result = api.holidays.is_holiday(date(2026, 1, 14))
        print(result.is_holiday)
except CalendarAPIAuthError:
    print("Check your API key")
except CalendarAPIError as err:
    print(f"Request refused: {err}")
except httpx.HTTPError as err:
    print(f"Calendar API cannot be reached: {err!r}")
```

```text title="Output"
True
```

## Which error, and why

All of these are subclasses of `CalendarAPIError`:

| Exception | Cause |
| --- | --- |
| `CalendarAPIAuthError` | The API key is missing or invalid (status 401 or 403) |
| `CalendarAPIClientError` | The API returned another error. The message is the one of the API |
| `CalendarAPIParamError` | Invalid arguments, i.e. `span(2026, month=1, quarter=1)`. No request is sent |
| `CalendarAPIStructError` | The response does not match the expected model |
| `ConfigurationError` | `PYCALENDAR_APIKEY` is not defined, or the configuration file is missing, invalid or has an unknown option |

`CalendarAPIAuthError` is itself a `CalendarAPIClientError`: catch it first.

```python
try:
    with CalendarApi.from_env() as api:
        api.tagged.year(2041)
except CalendarAPIError as err:
    print(f"{type(err).__name__}: {err}")
```

```text title="Output"
CalendarAPIClientError: Validation failed for GET /api/v1/tagged-calendar/2041
```

These are **not** subclasses of `CalendarAPIError`:

| Exception | Cause |
| --- | --- |
| `httpx.HTTPError` | Network failure: timeout, DNS, proxy, certificate... See the [`httpx` exceptions](https://www.python-httpx.org/exceptions/) |
| `UtilsError` | A helper such as `to_date` received a value it cannot convert |
| `TypeError` | Unknown [option](configuration.md#options), in the arguments or in the configuration file |
| `tomllib.TOMLDecodeError` | The configuration file is not valid TOML |

## Retries

The client tries again when the **connection** fails, 3 times by default (see the [`retries`](configuration.md#options) option).

It does not retry when the API answers with an error, nor when the response takes too long.

## See also

- Reference: [Exceptions](../reference-docs/exceptions.md)
