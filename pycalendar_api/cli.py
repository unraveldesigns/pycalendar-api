"""Command line interface. Needs the `cli` extra, the entry point is `pycalendar_api.__main__`

Exit codes: 0 success, 1 the API is down or unreachable, 2 usage or configuration error
"""
import argparse
import re
import shlex
import sys
import textwrap
import time
from pathlib import Path

import httpx
import tomlkit
from rich.console import Console
from rich.prompt import Prompt
from rich.text import Text

from pycalendar_api.api import CalendarApi
from pycalendar_api.config import CONSTANTS, ApiConfig, ConfigurationError, Settings
from pycalendar_api.config.loader import CONFIG_NAME, default_config_path
from pycalendar_api.exceptions import CalendarAPIError
from pycalendar_api.models.health import ERROR_STATUS
from pycalendar_api.utils.app_utils import get_app_version
from pycalendar_api.utils.http_client import resolve_proxy

EXIT_OK, EXIT_DOWN, EXIT_ERROR = 0, 1, 2

PROG = CONSTANTS.APPLICATION_NAME
ROUTING_FIELDS = ('host', 'api_endpoint', 'health_endpoint')
ASK = object()  # `--api-key` without a value

out = Console(highlight=False)
err = Console(highlight=False, stderr=True)


# ---- Types of the arguments ----
def _host(value: str) -> str:
    try:
        url = httpx.URL(value.strip())
    except httpx.InvalidURL as exc:
        raise argparse.ArgumentTypeError(f"invalid URL {value!r}: {exc}") from exc
    if url.scheme not in ('http', 'https') or not url.host or url.query or url.fragment:
        raise argparse.ArgumentTypeError(f"invalid host {value!r}, expected a URL such as https://gateway.corp/calendar")
    return str(url).rstrip('/')


def _path(value: str) -> str:
    if '://' in value:
        raise argparse.ArgumentTypeError(f"invalid path {value!r}, expected a path on the host such as /api/v1")
    return '/' + value.strip().lstrip('/')


def _seconds(value: str) -> float:
    try:
        seconds = float(value)
    except ValueError:
        seconds = 0
    if not 0 < seconds < float('inf'):
        raise argparse.ArgumentTypeError(f"invalid duration {value!r}, expected a positive number of seconds")
    return seconds


# ---- Display ----
def _report(*rows: tuple[str, str | tuple[str, str]]):
    """Aligned `label value` lines, the value may be a `(text, style)`. Never wrapped, so that paths and URLs can be copied"""
    for label, value in rows:
        out.print(Text.assemble((f"{label:<9}", 'bold'), value), soft_wrap=True)


def _message(text: str):
    """`text` is not interpreted as Rich markup: a path may contain brackets"""
    out.print(Text(text), soft_wrap=True)


def _alert(text: str, *, label: str = 'Error', style: str = 'red'):
    err.print(Text.assemble((f"{label}: ", f"bold {style}"), text), soft_wrap=True)


def _warn(text: str):
    _alert(text, label='Warning', style='yellow')


def _display_url(url: str) -> str:
    """URL without its credentials"""
    return str(httpx.URL(url).copy_with(userinfo=b''))


def _has_key(key: str | None) -> bool:
    return key not in (None, '', CONSTANTS.NONE_VALUE)


def _mask(key: str | None) -> str:
    if not _has_key(key):
        return 'not set'
    return '*' * 8 + (key[-4:] if len(key) >= 16 else '')


def _routing_rows(api: ApiConfig) -> list[tuple[str, str]]:
    return [('API', _display_url(api.api_base_url)), ('Health', _display_url(api.health_url))]


# ---- Files ----
def _load_config(args: argparse.Namespace, *, required: bool = False) -> tuple[Path | None, Settings]:
    """Configuration file of a command and its options: the one of `--config`, which must exist, or the default one

    Without a default file, returns None and the default options, unless it is `required`
    """
    fpath = args.config or default_config_path()
    if fpath.exists():
        return fpath, Settings.from_config_file(fpath)
    if args.config or required:
        raise ConfigurationError(f"No configuration file at {fpath}. Create it with: {PROG} init")
    return None, Settings()


def _create_private_file(fpath: Path, *, force: bool):
    """Make sure the file exists and is only accessible to its owner, before the API key is written to it"""
    if fpath.exists() and not force:
        raise ConfigurationError(f"{fpath} already exists. Use --force to overwrite it")
    fpath.parent.mkdir(parents=True, exist_ok=True)
    fpath.touch(mode=0o600)
    fpath.chmod(0o600)


# ---- Arguments ----
def _routing_args(args: argparse.Namespace) -> dict:
    """Routing options given on the command line"""
    return {name: getattr(args, name) for name in ROUTING_FIELDS if getattr(args, name, None) is not None}


def _api_key_arg(args: argparse.Namespace) -> str | None:
    """API key given on the command line, or typed by the user. None without `--api-key`"""
    key = args.api_key
    if key is None:
        return None
    if key is ASK:
        try:
            key = Prompt.ask('API key', password=True, console=err)
        except EOFError:
            key = ''
    key = key.strip()
    if not key:
        raise ConfigurationError('The API key is empty')
    return key


# ---- init ----
def cmd_init(args: argparse.Namespace) -> int:
    fpath = args.path or default_config_path()
    if fpath.is_dir():
        fpath = fpath / CONFIG_NAME

    options = _routing_args(args)
    if key := _api_key_arg(args):
        options['api_key'] = key
    config = Settings(api=options)

    _create_private_file(fpath, force=args.force)
    config.save_current_config(fpath)

    _message(f"Configuration file created: {fpath}")
    _report(*_routing_rows(config.api), ('API key', _mask(config.api.api_key)))
    if not key:
        _message('Set `api_key` in the file to call the API. The health check does not need it.')
    return EXIT_OK


# ---- route ----
def cmd_route(args: argparse.Namespace) -> int:
    fpath, config = _load_config(args, required=True)

    defaults = {name: getattr(ApiConfig, name) for name in ROUTING_FIELDS}
    changes = {**(defaults if args.reset else {}), **_routing_args(args)}
    if changes:
        # Edit the document rather than saving `config`, to keep the comments and the layout of the file
        doc = tomlkit.parse(fpath.read_text(encoding=CONSTANTS.ENCODING))
        doc.setdefault(ApiConfig.section, tomlkit.table()).update(changes)
        fpath.write_text(tomlkit.dumps(doc), encoding=CONSTANTS.ENCODING)
        config = Settings.from_config_file(fpath)
        _message(f"Routing updated: {fpath}")

    _report(*_routing_rows(config.api))
    if any(getattr(config.api, name) != default for name, default in defaults.items()):
        loader = f"CalendarApi.from_config_file({str(fpath)!r})" if args.config else 'CalendarApi(config=load_settings())'
        _message(f"Use {loader} to follow this routing: CalendarApi.from_env() only reads the API key.")
    return EXIT_OK


# ---- env ----
def _quote_dotenv(value: str) -> str:
    """Quotes understood by Docker Compose, python-dotenv... which do not parse the output of `shlex.quote`"""
    if re.fullmatch(r"[\w@%+=:,./-]+", value, flags=re.ASCII):
        return value
    if "'" not in value:
        return f"'{value}'"
    return '"' + re.sub(r'(["\\$])', r'\\\1', value) + '"'


def _quote_powershell(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


ENV_FORMATS = {
    'sh': lambda name, value: f"export {name}={shlex.quote(value)}",
    'powershell': lambda name, value: f"$env:{name} = {_quote_powershell(value)}",
    'dotenv': lambda name, value: f"{name}={_quote_dotenv(value)}",
}


def cmd_env(args: argparse.Namespace) -> int:
    fpath, config = _load_config(args)
    key = _api_key_arg(args) or config.api.api_key

    variables = {}
    if _has_key(key):
        variables[CONSTANTS.APPLICATION_APIKEY] = key
    if fpath and fpath.name == CONFIG_NAME:
        variables[CONSTANTS.APPLICATION_HOME_KEY] = str(fpath.parent.absolute())

    if not variables:
        raise ConfigurationError(f"Nothing to export: no API key, and no {CONFIG_NAME}. Use --api-key, or: {PROG} init")
    if CONSTANTS.APPLICATION_APIKEY not in variables:
        _warn(f"{CONSTANTS.APPLICATION_APIKEY} is left out, no API key in {fpath}")
    if fpath and CONSTANTS.APPLICATION_HOME_KEY not in variables:
        _warn(f"{CONSTANTS.APPLICATION_HOME_KEY} is left out, load_settings() only reads files named {CONFIG_NAME}")

    to_line = ENV_FORMATS[args.format or ('dotenv' if args.output else 'sh')]
    content = ''.join(f"{to_line(name, value)}\n" for name, value in variables.items())

    if args.output:
        _create_private_file(args.output, force=args.force)
        args.output.write_text(content, encoding=CONSTANTS.ENCODING)
        _message(f"Environment file created: {args.output}")
        if CONSTANTS.APPLICATION_APIKEY in variables:
            _warn('the file contains your API key, do not commit it')
    else:
        # Evaluated by a shell: no Rich here, it would wrap the lines
        sys.stdout.write(content)
    return EXIT_OK


# ---- health ----
def cmd_health(args: argparse.Namespace) -> int:
    fpath, config = _load_config(args)
    source = str(fpath or 'default options, no configuration file')

    for name, value in _routing_args(args).items():
        setattr(config.api, name, value)
    if args.timeout:
        config.http_client = config.http_client.override(timeout=args.timeout, read_timeout=args.timeout)

    options = config.http_client
    try:
        proxy = resolve_proxy(config.api.api_base_url, proxy=options.proxy, trust_env=options.trust_env)
        rows = [
            ('URL', _display_url(config.api.health_url)),
            ('Proxy', _display_url(proxy) if proxy else 'none'),
            ('Config', source),
        ]
        api = CalendarApi(config=config)
    except (OSError, ValueError, httpx.InvalidURL) as exc:
        raise ConfigurationError(f"Invalid configuration ({source}): {exc}") from exc

    status, error = 'DOWN', None
    start = time.perf_counter()
    try:
        with api, err.status('Checking the API...'):
            status = api.health().api_status
        if status == ERROR_STATUS:
            status, error = 'UNKNOWN', 'The server answered, but not with the health status of Calendar API. Check the URL'
    except (CalendarAPIError, httpx.HTTPError) as exc:
        # The message may contain the whole body of the response
        error = textwrap.shorten(str(exc), width=300, placeholder='...') or type(exc).__name__
    latency = time.perf_counter() - start

    is_up = status == 'UP'
    _report(('Status', (str(status), 'bold green' if is_up else 'bold red')), *rows, ('Latency', f"{latency * 1000:.0f} ms"))
    if error:
        _alert(error)
    return EXIT_OK if is_up else EXIT_DOWN


# ---- Parser ----
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog=PROG, description='Configure the Python client of Calendar API and check the connection.')
    parser.add_argument('--version', action='version', version=f"{PROG} {get_app_version()['version_id']}")
    commands = parser.add_subparsers(title='commands', metavar='COMMAND', required=True)

    def add_command(name: str, func, description: str) -> argparse.ArgumentParser:
        cmd = commands.add_parser(name, help=description, description=description)
        cmd.set_defaults(func=func)
        return cmd

    def add_routing(cmd: argparse.ArgumentParser, *, endpoint: bool = True):
        cmd.add_argument('--host', type=_host, metavar='URL', help=f"server, with its path prefix if any (default: {ApiConfig.host})")
        if endpoint:
            cmd.add_argument('--endpoint', dest='api_endpoint', type=_path, metavar='PATH',
                             help=f"path of the API on the server (default: {ApiConfig.api_endpoint})")
        cmd.add_argument('--health-endpoint', type=_path, metavar='PATH',
                         help=f"path of the health check on the server (default: {ApiConfig.health_endpoint})")

    def add_config(cmd: argparse.ArgumentParser):
        cmd.add_argument('--config', type=Path, metavar='FILE', help='configuration file (default: the one read by load_settings())')

    def add_api_key(cmd: argparse.ArgumentParser):
        cmd.add_argument('--api-key', nargs='?', const=ASK, metavar='KEY',
                         help='API key. Without a value, it is asked and stays out of the shell history')

    init = add_command('init', cmd_init, 'Create the configuration file with the default options.')
    init.add_argument('--path', type=Path, metavar='FILE', help='file to create (default: the one read by load_settings())')
    add_routing(init)
    add_api_key(init)
    init.add_argument('--force', action='store_true', help='overwrite the file, including its API key')

    route = add_command('route', cmd_route, 'Show the routing of the configuration file, or send the requests to another server.')
    add_config(route)
    add_routing(route)
    route.add_argument('--reset', action='store_true', help='restore the default routing')

    env = add_command('env', cmd_env, f"Print the environment variables of the configuration file. Usage: eval \"$({PROG} env)\"")
    add_config(env)
    add_api_key(env)
    env.add_argument('--format', choices=list(ENV_FORMATS), help='default: sh, or dotenv with --output')
    env.add_argument('--output', type=Path, metavar='FILE', help='write to a file, such as .env, instead of the terminal')
    env.add_argument('--force', action='store_true', help='overwrite the --output file')

    health = add_command('health', cmd_health, 'Check that the API is up. The options do not change the configuration file.')
    add_config(health)
    add_routing(health, endpoint=False)
    health.add_argument('--timeout', type=_seconds, metavar='SECONDS', help='connection and read timeout')

    return parser


def main(argv: list[str] = None) -> int:
    """Run a command

    Args:
        argv (list[str], optional): Arguments. Default: those of the process

    Returns:
        int: Exit code
    """
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (CalendarAPIError, OSError) as exc:
        _alert(str(exc))
        return EXIT_ERROR
    except KeyboardInterrupt:
        return 130
