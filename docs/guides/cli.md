# Command Line

The `pycalendar-api` command creates the [configuration file](configuration.md#configuration-file), routes the client to another server, exports the environment variables and checks that the API is up.

## Install

The command needs an optional dependency, installed with the `cli` extra:

```bash
pip install "pycalendar-api[cli]"
```

`python -m pycalendar_api` is equivalent to `pycalendar-api`. Add `--help` to any command to list its options.

## Create the configuration file

```bash
pycalendar-api init --api-key
```

`--api-key` without a value asks for the key, so that it stays out of your shell history. Leave the option out to set the key in the file later.

```text title="Output"
API key: 
Configuration file created: /home/me/pycalendar-api/pycalendar-api.toml
API      https://calendar-api.ma/api/v1
Health   https://calendar-api.ma/health
API key  ********6789
```

The file contains every option with its default value, `"UNDEFINED"` meaning that the option is not set. It is created in the [default location](configuration.md#default-location), or at the path given by `--path`. Only your user can read it.

An existing file is never overwritten, unless you add `--force`.

## Check the API

```bash
pycalendar-api health
```

```text title="Output"
Status   UP
URL      https://calendar-api.ma/health
Proxy    none
Config   /home/me/pycalendar-api/pycalendar-api.toml
Latency  368 ms
```

The check uses the proxy, certificates and timeouts of the configuration file, or the default options if there is none. It does not need an API key.

The exit code can be used in a script or a container health check:

| Exit code | Meaning |
| --- | --- |
| `0` | The API is up |
| `1` | The API is down, cannot be reached, or the URL is not the health check of Calendar API |
| `2` | Invalid arguments or configuration |

## Route to an internal server

If you reach Calendar API through a gateway of your company, test its address first. Nothing is saved:

```bash
pycalendar-api health --host https://gateway.corp/calendar --health-endpoint /internal/healthz
```

Then save it in the configuration file:

```bash
pycalendar-api route --host https://gateway.corp/calendar --health-endpoint /internal/healthz
```

```text title="Output"
Routing updated: /home/me/pycalendar-api/pycalendar-api.toml
API      https://gateway.corp/calendar/api/v1
Health   https://gateway.corp/calendar/internal/healthz
Use CalendarApi(config=load_settings()) to follow this routing: CalendarApi.from_env() only reads the API key.
```

| Option | Default | Description |
| --- | --- | --- |
| `--host` | `https://calendar-api.ma` | URL of the server, with its path prefix if it has one |
| `--endpoint` | `/api/v1` | Path of the API on the server |
| `--health-endpoint` | `/health` | Path of the health check on the server |

The other options and the comments of the file are kept. Without any option, `route` shows the current routing. `route --reset` restores the default one.

!!! warning "`from_env()` ignores the routing"

    `CalendarApi.from_env()` only reads the API key, and always calls `calendar-api.ma`. Load the configuration file instead:

    ```python
    from pycalendar_api import CalendarApi, load_settings

    api = CalendarApi(config=load_settings())
    ```

!!! note

    Your API key is sent to the server you choose. The requests still go through the proxy defined by `HTTPS_PROXY`, if any: add an internal host to `NO_PROXY`.

## Export the environment variables

`env` prints the [environment variables](configuration.md#environment-variables) `PYCALENDAR_APIKEY` and `PYCALENDAR_API_HOME`, from the configuration file. A command cannot change the variables of your shell: evaluate its output.

=== "macOS / Linux"

    ```bash
    eval "$(pycalendar-api env)"
    ```

=== "Windows (PowerShell)"

    ```powershell
    pycalendar-api env --format powershell | Out-String | Invoke-Expression
    ```

=== ".env file"

    ```bash
    pycalendar-api env --output .env
    ```

The client does not read `.env` files by itself: they are meant for tools such as Docker Compose or direnv.

!!! warning

    The output contains your API key: do not commit the `.env` file, and do not run `env` in a log that others can read.

## See also

- [Configuration](configuration.md): the options of the file
- [Error Handling](error-handling.md): the same errors, from Python
