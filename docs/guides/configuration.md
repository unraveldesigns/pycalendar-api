# Configuration

The client works without any configuration other than the API key. Use the options below if you are behind a proxy, need a custom certificate, or want other timeouts.

## Pass options to the client

Options are keyword arguments of `CalendarApi` and `AsyncCalendarApi`, and of their `from_env()` and `from_config_file()` constructors:

```python
from pycalendar_api import CalendarApi

api = CalendarApi(
    "YOUR_API_KEY",
    proxy="http://user:password@proxy.corp:3128",
    timeout=30,
    verify="/etc/ssl/certs/corp-ca.pem",
)

api = CalendarApi.from_env(proxy="http://proxy.corp:3128")
```

They override the [configuration file](#configuration-file). An unknown option raises `TypeError`.

## Options

| Option | Default | Description |
| --- | --- | --- |
| `proxy` | `None` | Proxy URL. When unset, the [environment variables](#environment-variables) are used |
| `trust_env` | `True` | Use the proxy and certificate environment variables |
| `timeout` | `10` | Time allowed to connect and to send the request, in seconds |
| `read_timeout` | `None` | Time allowed to receive the response, in seconds. `timeout * 5` when unset |
| `retries` | `3` | Number of retries when the connection fails |
| `verify` | `True` | Verify the certificate of the server, or path to a CA bundle (file or directory) |
| `cert` | `None` | Client certificate (PEM file), for mutual TLS |
| `cert_key` | `None` | Private key of `cert`, when it is in another file |
| `follow_redirects` | `True` | Follow the HTTP redirects |
| `default_encoding` | `"utf-8"` | Encoding of the responses that do not declare one |

!!! danger "Keep the certificate verification on"

    `verify=False` exposes your API key to anyone able to intercept the connection.
    If your company uses its own certificate authority, pass the path of its CA bundle instead.

### Other `httpx` options

The client is built on [`httpx`](https://www.python-httpx.org). Pass anything else it supports with `client_kwargs`:

```python
import httpx

api = CalendarApi("YOUR_API_KEY", client_kwargs={"limits": httpx.Limits(max_connections=10)})
```

## Configuration file

Store the options in a `toml` file, with the API key in the `[api]` section and the options in `[http_client]`:

```toml title="pycalendar-api.toml"
[api]
api_key = "YOUR_API_KEY"

[http_client]
timeout = 30
proxy = "http://proxy.corp:3128"
verify = "/etc/ssl/certs/corp-ca.pem"
```

```python
api = CalendarApi.from_config_file("pycalendar-api.toml")
```

The [command line](cli.md) creates this file with all the options: `pycalendar-api init`.

!!! warning

    The file contains your API key: do not commit it.

### Server

The `[api]` section also defines the server, if you reach the API through an internal gateway:

| Option | Default | Description |
| --- | --- | --- |
| `host` | `"https://calendar-api.ma"` | URL of the server, with its path prefix if it has one |
| `api_endpoint` | `"/api/v1"` | Path of the API on the server |
| `health_endpoint` | `"/health"` | Path of the health check on the server |

```toml title="pycalendar-api.toml"
[api]
api_key = "YOUR_API_KEY"
host = "https://gateway.corp/calendar"
health_endpoint = "/internal/healthz"
```

`from_env()` ignores these options: use `from_config_file()` or `load_settings()`. An unknown option, or an invalid file, raises `ConfigurationError`.

### Default location

`load_settings()` reads the file from a default location, so that several scripts can share it:

```python
from pycalendar_api import load_settings

api = CalendarApi(config=load_settings())
```

The file must be named `pycalendar-api.toml`, in the directory:

1. given by the `PYCALENDAR_API_HOME` environment variable, if it is defined
2. `pycalendar-api` in your home directory otherwise

The settings are read once. To read them again, call `load_settings.cache_clear()` first. This also applies to `from_env()`.

## Environment variables

| Variable | Description |
| --- | --- |
| `PYCALENDAR_APIKEY` | API key used by `from_env()` |
| `PYCALENDAR_API_HOME` | Directory of the configuration file read by `load_settings()` |
| `HTTPS_PROXY`, `HTTP_PROXY`, `ALL_PROXY` | Proxy URL, when `proxy` is not set |
| `NO_PROXY` | Hosts reached without a proxy |
| `SSL_CERT_FILE`, `SSL_CERT_DIR` | CA bundle, when `verify` is `True` |

The last three rows are ignored with `trust_env=False`.

## Test your code without the API

Pass a `transport` to replace the network. With `httpx.MockTransport`, you choose the responses:

```python
from datetime import date

import httpx

from pycalendar_api import CalendarApi


def handler(request: httpx.Request) -> httpx.Response:
    return httpx.Response(200, json={"date": "2026-01-14", "is_holiday": True})


with CalendarApi("test", transport=httpx.MockTransport(handler)) as api:
    print(api.holidays.is_holiday(date(2026, 1, 14)).is_holiday)
```

```text title="Output"
True
```

## See also

- [Command Line](cli.md): create the file, test the connection
- Reference: [Config](../reference-docs/config.md), [`CalendarApi`](../reference-docs/client.md#pycalendar_api.api.CalendarApi)
