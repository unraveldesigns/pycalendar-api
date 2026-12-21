import logging
import tomllib
from dataclasses import asdict, dataclass, fields
from pathlib import Path
from typing import ClassVar, Self

import tomlkit as tk

from .constants import CONSTANTS
from .exceptions import ConfigurationError
from .utils import dict_to_toml, toml_doc_to_dict

logger = logging.getLogger(__name__)


@dataclass
class ConfigSection:
    """Base class of the configuration sections, loaded from and saved to a `toml` file"""
    section: ClassVar[str] = 'root'
    key: ClassVar[str|None] = None
    encoding: ClassVar[str] = CONSTANTS.ENCODING
    appname: ClassVar[str] = CONSTANTS.APPLICATION_NAME

    def duplicate(self) -> Self:
        """Independent copy of the configuration"""
        return self.__class__(**asdict(self))

    def get_sections(self) -> list["ConfigSection"]:
        rv = [getattr(self, f.name) for f in fields(self) if issubclass(f.type, ConfigSection)]
        return rv

    def save_current_config(self, fpath: str|Path, *, sort_keys: bool=False, include_section: bool=True):
        """Save the configuration to a `toml` file

        Args:
            fpath (str | Path): Path of the file, overwritten if it exists
            sort_keys (bool, optional): Sort the keys of the file
            include_section (bool, optional): Nest the options under the section name

        Raises:
            ConfigurationError: The configuration cannot be written as toml
        """
        fpath = Path(fpath)
        dico = dict_to_toml(asdict(self))
        try:
            if include_section and self.section != 'root':
                dico = {self.section: dico}
            fpath.write_text(tk.dumps(dico, sort_keys=sort_keys), encoding=self.encoding)
            logger.info("Configuration of %s saved to the file -> %s", self.section, fpath)
        except tk.exceptions.TOMLKitError as err:
            raise ConfigurationError(err)

    @classmethod
    def from_config_file(cls, fpath: str|Path, *, with_section: bool=True) -> "ConfigSection":
        """Load the configuration from a `toml` file

        Args:
            fpath (str | Path): Path of the `.toml` file
            with_section (bool, optional): The options are nested under the section name

        Returns:
            ConfigSection: Instance configured from the file

        Raises:
            ConfigurationError: The file does not exist, cannot be read, is not a valid toml or has an unknown option
        """
        fpath = Path(fpath)
        if not fpath.exists():
            raise ConfigurationError(f"The configuration file does not exist. {fpath=}")

        dico = {}
        try:
            with open(fpath, encoding=cls.encoding) as fd:
                dico = tomllib.loads(fd.read())

            dico = toml_doc_to_dict(dico)
        except PermissionError:
            msg = f"Permission denied: {fpath=}"
            raise ConfigurationError(msg)
        except (tomllib.TOMLDecodeError, UnicodeDecodeError) as err:
            raise ConfigurationError(f"The configuration file is not a valid toml: {fpath}. {err}") from err

        try:
            return cls._from_dict(dico, with_section=with_section)
        except TypeError as err:
            raise ConfigurationError(f"Unknown option in the configuration file {fpath}. {err}") from err

    @classmethod
    def _from_dict(cls, dico: dict, *, with_section: bool) -> "ConfigSection":
        if cls.section == 'root':
            return cls(**dico)

        if with_section:
            kwargs = dico.get(cls.section, {})
            if cls.key is None:
                return cls(**kwargs)
            else:
                return cls(**kwargs.get(cls.key, {}))
        else:
            # Flat file without nesting
            if cls.key:
                return cls(**dico.get(cls.key, {}))

    def to_dict(self) -> dict:
        """Options of the section as a `dict`"""
        return asdict(self)
