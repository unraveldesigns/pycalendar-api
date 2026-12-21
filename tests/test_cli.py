"""Command line interface: `init`, `route`, `env` and `health`"""
import functools
import shlex
import stat
import subprocess
import sys
import tomllib
from pathlib import Path

import httpx
import pytest

from pycalendar_api import CalendarApi, Settings, load_settings
from pycalendar_api.cli import main
from pycalendar_api.config import CONSTANTS, ApiConfig

from .conftest import FakeServer

pytestmark = [pytest.mark.client, pytest.mark.usefixtures('clear_settings_cache', 'clear_proxy_env')]

KEY = "secret-apikey-0123456789"
GATEWAY = "https://gw.corp/calendar"
UP = {'api_status': 'UP', 'appname': 'calendar-api'}


@pytest.fixture(name='home', autouse=True)
def fx_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Never touch the configuration of the machine running the tests"""
    home = tmp_path / 'home'
    monkeypatch.setenv(CONSTANTS.APPLICATION_HOME_KEY, str(home))
    monkeypatch.delenv(CONSTANTS.APPLICATION_APIKEY, raising=False)
    return home


@pytest.fixture(name='config_file')
def fx_config_file(home: Path) -> Path:
    return home / 'pycalendar-api.toml'


@pytest.fixture(name='server')
def fx_server(fake_server: FakeServer, monkeypatch: pytest.MonkeyPatch) -> FakeServer:
    """The client of the CLI, plugged on the fake server"""
    monkeypatch.setattr('pycalendar_api.cli.CalendarApi', functools.partial(CalendarApi, transport=httpx.MockTransport(fake_server)))
    return fake_server


def usage_error(*argv: str) -> int:
    """Exit code of arguments rejected by the parser"""
    with pytest.raises(SystemExit) as exc:
        main(list(argv))
    return exc.value.code


# ---- init ----
def test_init_creates_the_default_configuration(config_file: Path, capsys: pytest.CaptureFixture):
    assert main(['init']) == 0
    assert load_settings().http_client == Settings().http_client
    assert load_settings().api.api_base_url == 'https://calendar-api.ma/api/v1'
    assert tomllib.loads(config_file.read_text())['api']['health_endpoint'] == '/health'
    assert str(config_file) in capsys.readouterr().out, "The path must not be wrapped"


@pytest.mark.skipif(sys.platform == 'win32', reason="POSIX permissions")
def test_init_file_is_private(config_file: Path):
    main(['init', '--api-key', KEY])
    assert stat.S_IMODE(config_file.stat().st_mode) == 0o600


def test_init_options(tmp_path: Path, capsys: pytest.CaptureFixture):
    fpath = tmp_path / 'sub' / 'custom.toml'
    argv = ['init', '--path', str(fpath), '--host', f'{GATEWAY}/', '--endpoint', 'internal/v1', '--health-endpoint', '/healthz', '--api-key', KEY]
    assert main(argv) == 0
    assert Settings.from_config_file(fpath).api == ApiConfig(GATEWAY, '/internal/v1', KEY, '/healthz')
    captured = capsys.readouterr()
    assert KEY not in captured.out + captured.err


def test_init_in_a_directory(tmp_path: Path):
    assert main(['init', '--path', str(tmp_path)]) == 0
    assert (tmp_path / 'pycalendar-api.toml').exists()


def test_init_does_not_overwrite(config_file: Path, capsys: pytest.CaptureFixture):
    main(['init', '--api-key', KEY])
    before = config_file.read_text()
    assert main(['init']) == 2
    assert config_file.read_text() == before
    assert '--force' in capsys.readouterr().err

    assert main(['init', '--force']) == 0
    assert load_settings().api.api_key is None


def test_init_asks_for_the_key(monkeypatch: pytest.MonkeyPatch):
    def ask(*args, password: bool = False, **kwargs) -> str:
        assert password, "The key must not be displayed"
        return f' {KEY}\n'

    monkeypatch.setattr('pycalendar_api.cli.Prompt.ask', ask)
    assert main(['init', '--api-key']) == 0
    assert load_settings().api.api_key == KEY


def test_empty_key_is_refused(config_file: Path):
    """i.e. `--api-key "$UNDEFINED_VARIABLE"`"""
    assert main(['init', '--api-key', '']) == 2
    assert not config_file.exists()


# ---- route ----
def test_route_only_changes_the_routing(config_file: Path):
    config_file.parent.mkdir()
    config_file.write_text(f'# My comment\n[api]\napi_key = "{KEY}"  # prod\n\n[http_client]\ntimeout = 5\n')
    assert main(['route', '--host', GATEWAY, '--health-endpoint', '/healthz']) == 0

    content = config_file.read_text()
    assert '# My comment' in content
    assert '# prod' in content
    conf = load_settings()
    assert conf.api == ApiConfig(GATEWAY, '/api/v1', KEY, '/healthz')
    assert conf.http_client.timeout == 5


def test_route_without_api_section(config_file: Path):
    config_file.parent.mkdir()
    config_file.write_text('[http_client]\ntimeout = 5\n')
    assert main(['route', '--host', GATEWAY]) == 0
    assert (load_settings().api.host, load_settings().http_client.timeout) == (GATEWAY, 5)


def test_route_reset(config_file: Path):
    main(['init', '--host', GATEWAY, '--endpoint', '/v2', '--health-endpoint', '/healthz', '--api-key', KEY])
    assert main(['route', '--reset']) == 0
    assert load_settings().api == ApiConfig(api_key=KEY)


def test_route_shows_the_routing(config_file: Path, capsys: pytest.CaptureFixture):
    main(['init', '--host', GATEWAY, '--api-key', KEY])
    before = config_file.read_text()
    capsys.readouterr()
    assert main(['route']) == 0
    captured = capsys.readouterr().out
    assert f'{GATEWAY}/api/v1' in captured
    assert f'{GATEWAY}/health' in captured
    assert 'load_settings()' in captured, "from_env() ignores the routing, it must be said"
    assert config_file.read_text() == before


def test_route_without_file(capsys: pytest.CaptureFixture):
    assert main(['route', '--host', GATEWAY]) == 2
    assert 'pycalendar-api init' in capsys.readouterr().err


@pytest.mark.parametrize("argv", [
    ['--host', 'gw.corp'], ['--host', 'ftp://gw.corp'], ['--host', 'https://'], ['--host', 'https://gw.corp?a=1'],
    ['--endpoint', 'https://gw.corp/api'], ['--health-endpoint', 'https://gw.corp/health'],
])
def test_invalid_routing(argv: list[str]):
    assert usage_error('route', *argv) == 2


# ---- env ----
def test_env_output_is_exactly_the_exports(home: Path, capsys: pytest.CaptureFixture):
    main(['init', '--api-key', KEY])
    capsys.readouterr()
    assert main(['env']) == 0
    captured = capsys.readouterr()
    assert captured.out == f'export PYCALENDAR_APIKEY={KEY}\nexport PYCALENDAR_API_HOME={shlex.quote(str(home))}\n'
    assert captured.err == ''


@pytest.mark.parametrize(("fmt", "key", "expected"), [
    ('sh', "it's $HOME", """export PYCALENDAR_APIKEY='it'"'"'s $HOME'"""),
    ('powershell', "it's $HOME", "$env:PYCALENDAR_APIKEY = 'it''s $HOME'"),
    ('dotenv', 'a-b_c', 'PYCALENDAR_APIKEY=a-b_c'),
    ('dotenv', 'a $b', "PYCALENDAR_APIKEY='a $b'"),
    ('dotenv', "it's $b", 'PYCALENDAR_APIKEY="it\'s \\$b"'),
])
def test_env_quoting(fmt: str, key: str, expected: str, capsys: pytest.CaptureFixture):
    """Without a configuration file, only the key is exported"""
    assert main(['env', '--format', fmt, '--api-key', key]) == 0
    assert capsys.readouterr().out == expected + '\n'


@pytest.mark.skipif(sys.platform == 'win32', reason="POSIX shell")
def test_env_is_evaluated_by_a_shell(tmp_path: Path, capsys: pytest.CaptureFixture):
    fdir = tmp_path / "it's a $dir"
    key = 'k"e\'y `$(x)`'
    main(['init', '--path', str(fdir / 'pycalendar-api.toml'), '--api-key', key])
    capsys.readouterr()
    main(['env', '--config', str(fdir / 'pycalendar-api.toml')])
    script = capsys.readouterr().out + 'printf "%s\\n" "$PYCALENDAR_APIKEY" "$PYCALENDAR_API_HOME"'
    res = subprocess.run(['sh', '-c', script], capture_output=True, text=True, check=True)
    assert res.stdout == f'{key}\n{fdir}\n'


def test_env_without_key(capsys: pytest.CaptureFixture):
    main(['init'])
    capsys.readouterr()
    assert main(['env']) == 0
    captured = capsys.readouterr()
    assert 'PYCALENDAR_APIKEY' not in captured.out
    assert 'PYCALENDAR_APIKEY' in captured.err


def test_env_of_a_file_load_settings_cannot_find(tmp_path: Path, capsys: pytest.CaptureFixture):
    fpath = tmp_path / 'custom.toml'
    main(['init', '--path', str(fpath), '--api-key', KEY])
    capsys.readouterr()
    assert main(['env', '--config', str(fpath)]) == 0
    captured = capsys.readouterr()
    assert captured.out == f'export PYCALENDAR_APIKEY={KEY}\n'
    assert 'PYCALENDAR_API_HOME' in captured.err


def test_env_with_nothing_to_export(capsys: pytest.CaptureFixture):
    assert main(['env']) == 2
    assert capsys.readouterr().out == ''


def test_env_output_file(tmp_path: Path, capsys: pytest.CaptureFixture):
    fpath = tmp_path / '.env'
    argv = ['env', '--api-key', KEY, '--output', str(fpath)]
    assert main(argv) == 0
    assert fpath.read_text() == f'PYCALENDAR_APIKEY={KEY}\n'
    captured = capsys.readouterr()
    assert KEY not in captured.out + captured.err
    if sys.platform != 'win32':
        assert stat.S_IMODE(fpath.stat().st_mode) == 0o600

    fpath.write_text('OTHER=1\n')
    assert main(argv) == 2
    assert fpath.read_text() == 'OTHER=1\n'


# ---- health ----
def test_health_up(server: FakeServer, config_file: Path, capsys: pytest.CaptureFixture):
    server.route('/health', UP)
    assert main(['health']) == 0
    assert str(server.last.url) == 'https://calendar-api.ma/health'
    assert 'UP' in capsys.readouterr().out
    assert not config_file.parent.exists(), "A check must not create anything"


def test_health_follows_the_routing(server: FakeServer, capsys: pytest.CaptureFixture):
    server.route('/calendar/internal/healthz', UP)
    main(['init', '--host', GATEWAY, '--health-endpoint', '/internal/healthz', '--api-key', KEY])
    assert main(['health']) == 0
    assert str(server.last.url) == f'{GATEWAY}/internal/healthz'
    captured = capsys.readouterr()
    assert KEY not in captured.out + captured.err


def test_health_options_do_not_change_the_file(server: FakeServer, config_file: Path):
    server.route('/calendar/healthz', UP)
    main(['init'])
    before = config_file.read_text()
    assert main(['health', '--host', GATEWAY, '--health-endpoint', 'healthz', '--timeout', '2']) == 0
    assert server.last.extensions['timeout'] == {'connect': 2, 'read': 2, 'write': 2, 'pool': 2}
    assert config_file.read_text() == before


@pytest.mark.parametrize(("payload", "status_code", "expected"), [
    ({'api_status': 'DOWN'}, 200, 'DOWN'),
    ({'detail': 'Maintenance'}, 503, 'Maintenance'),
    ({'status': 'ok'}, 200, 'not with the health status of Calendar API'),
    (['not', 'a', 'dict'], 200, 'Error'),
])
def test_health_down(server: FakeServer, capsys: pytest.CaptureFixture, payload: object, status_code: int, expected: str):
    server.route('/health', payload, status_code)
    assert main(['health']) == 1
    captured = capsys.readouterr()
    assert expected in captured.out + captured.err


def test_health_unreachable(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture):
    def refuse(request: httpx.Request):
        raise httpx.ConnectError('Connection refused', request=request)

    monkeypatch.setattr('pycalendar_api.cli.CalendarApi', functools.partial(CalendarApi, transport=httpx.MockTransport(refuse)))
    assert main(['health']) == 1
    assert 'Connection refused' in capsys.readouterr().err


def test_health_shows_the_proxy_without_its_password(server: FakeServer, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture):
    server.route('/health', UP)
    monkeypatch.setenv('HTTPS_PROXY', 'http://user:p4ss@proxy.test:3128')
    assert main(['health']) == 0
    captured = capsys.readouterr().out
    assert 'http://proxy.test:3128' in captured
    assert 'p4ss' not in captured


@pytest.mark.parametrize("content", ['[api', '[api]\nunknown = 1\n', '[http_client]\ncert = "/missing.pem"\n'])
def test_health_with_an_invalid_configuration(config_file: Path, content: str, capsys: pytest.CaptureFixture):
    config_file.parent.mkdir()
    config_file.write_text(content)
    assert main(['health']) == 2
    assert 'Error' in capsys.readouterr().err


@pytest.mark.parametrize("timeout", ['0', '-1', 'nan', 'inf', 'abc'])
def test_health_invalid_timeout(timeout: str):
    assert usage_error('health', f'--timeout={timeout}') == 2


# ---- --config ----
@pytest.mark.parametrize("command", ['route', 'env', 'health'])
def test_config_file_must_exist(command: str, server: FakeServer, tmp_path: Path, capsys: pytest.CaptureFixture):
    """Even if the default file exists: a typo in the path must not be ignored"""
    main(['init', '--api-key', KEY])
    capsys.readouterr()
    assert main([command, '--config', str(tmp_path / 'missing.toml')]) == 2
    captured = capsys.readouterr()
    assert captured.out == ''
    assert 'missing.toml' in captured.err
    assert not server.requests


# ---- Entry point ----
def test_version(capsys: pytest.CaptureFixture):
    assert usage_error('--version') == 0
    assert capsys.readouterr().out.startswith('pycalendar-api ')


def test_command_is_required():
    assert usage_error() == 2


def test_without_the_cli_extra():
    """The library works without Rich, the command explains how to install it"""
    script = (
        "import sys; sys.modules['rich'] = None\n"
        "import pycalendar_api; from pycalendar_api.__main__ import main\n"
        "sys.exit(main())"
    )
    res = subprocess.run([sys.executable, '-c', script], capture_output=True, text=True)
    assert res.returncode == 2
    assert 'pip install "pycalendar-api[cli]"' in res.stderr
    assert 'Traceback' not in res.stderr
