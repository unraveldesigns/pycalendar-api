import os
from functools import lru_cache
from pathlib import Path

from .constants import CONSTANTS
from .exceptions import ConfigurationError
from .settings import Settings


def select_confdir_path() -> Path:
    """Configuration directory: the `PYCALENDAR_API_HOME` environment variable if defined, `~/pycalendar-api` otherwise

    Returns:
        Path: Path of the directory
    """
    config_dir = os.environ.get(CONSTANTS.APPLICATION_HOME_KEY)
    if config_dir:
        print(f'Load Settings: Using {CONSTANTS.APPLICATION_HOME_KEY=}')
        return Path(config_dir)
    else:
        config_dir = Path.home() / CONSTANTS.APPLICATION_NAME
        print(f'Config directory path = {config_dir}')
        return config_dir


def get_config_path() -> Path:
    """Path of the default configuration file: `pycalendar-api.toml` in the configuration directory

    The directory is created if needed. See `select_confdir_path`.

    Returns:
        Path: Path of the configuration file

    Raises:
        ConfigurationError: The file does not exist
    """
    fname = f"{CONSTANTS.APPLICATION_NAME}{CONSTANTS.CONFIG_EXTENSION}"
    confdir = select_confdir_path()
    if not confdir.exists():
        confdir.mkdir(exist_ok=True, parents=True)

    fpath = confdir / fname

    if not fpath.exists():
        msg = f"Configuration file {fname} not found in the directory {confdir}"
        raise ConfigurationError(msg)

    return fpath


@lru_cache(maxsize=1)
def load_settings(*, cache_key: str=None, from_env: bool=False) -> Settings:
    """Load the configuration from the default file, or the API key from the environment

    The last result is cached. Call `load_settings.cache_clear()` to read it again.

    Args:
        cache_key (str, optional): Another value bypasses the cached result
        from_env (bool, optional): Only read the API key, from the `PYCALENDAR_APIKEY` environment variable

    Returns:
        Settings: Configuration

    Raises:
        ConfigurationError: The environment variable is not defined or the file does not exist
    """
    if from_env:
        envkey = os.environ.get(CONSTANTS.APPLICATION_APIKEY)
        if not envkey:
            msg = f"Environment variable `{CONSTANTS.APPLICATION_APIKEY}` not found."
            raise ConfigurationError(msg)

        conf = Settings()
        conf.api.api_key = envkey
        return conf

    fpath = get_config_path()
    # print(f'Load Settings: Using {fpath=}')
    return Settings.from_config_file(fpath)
