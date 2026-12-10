import datetime as dt

from dateutil import parser


class UtilsError(Exception):
    """Base exception of the Utils functions"""


def get_app_version() -> dict:
    """Version metadata of the installed package"""
    try:
        # importlib.metadata.version('calendar_api')
        from pycalendar_api import __version__ as v
        commit_id = v.commit_id
        version_id = v.version
        version_tuple = v.version_tuple
    except ImportError:
        commit_id = None
        version_id = 'dev'
        version_tuple = ()
    rv = {
        'commit_id': commit_id,
        'version_id': version_id,
        'version_tuple': version_tuple,
    }
    return rv


def to_date(value: str|None) -> dt.date:
    """Convert a string to a date

    Args:
        value (str | None): ISO date (`yyyy-mm-dd`) or day first date (`dd/mm/yyyy`, `dd-mm-yyyy`, `dd.mm.yyyy`).
            A `date` is returned as is, a `datetime` is truncated

    Returns:
        datetime.date: The date. `None` for an empty value (`None`, `""`, `"None"`, `"-"`)

    Raises:
        UtilsError: The date is malformed
    """
    if isinstance(value, dt.datetime):
        return value.date()

    if isinstance(value, dt.date):
        return value

    if value in (None, '', 'None', '-'):
        return None

    if isinstance(value, str):
        # Fast path: ISO format, as returned by the API
        try:
            return dt.date.fromisoformat(value)
        except ValueError:
            pass

    try:
        if isinstance(value, str):
            sep = ' '
            dayfirst = True

            if '-' in value:
                sep = '-'
            elif '/' in value:
                sep = '/'
            elif '.' in value:
                sep = '.'

            first, *sp_value = value.split(sep)
            # Strings must not be interpreted as MM/DD/YYYY
            if int(first) > 31:
                dayfirst = False

            return parser.parse(value, dayfirst=dayfirst).date()

        else:
            return value

    except (ValueError, parser.ParserError) as err:
        msg = f"to_date: Malformed date: {value}"
        raise UtilsError(msg) from err


def to_datetime(value: str) -> dt.datetime:
    """Convert a string to a datetime

    Args:
        value (str): ISO or day first date (`dd/mm/yyyy`, `dd-mm-yyyy`, `dd.mm.yyyy`), with an optional time

    Returns:
        datetime.datetime: The datetime. `None` for an empty value (`None`, `""`, `"None"`)

    Raises:
        UtilsError: The date is malformed
    """
    if value in (None, '', 'None'):
        return None

    if isinstance(value, dt.datetime):
        return value

    if isinstance(value, dt.date):
        rv = dt.datetime.fromisoformat(str(value))
        return rv

    try:
        if isinstance(value, str):
            sep = ' '
            dayfirst = True

            if '-' in value:
                sep = '-'
            elif '/' in value:
                sep = '/'
            elif '.' in value:
                sep = '.'

            first, *sp_value = value.split(sep)
            if int(first) > 31:
                dayfirst = False

            return parser.parse(value, dayfirst=dayfirst)

        else:
            return value

    except (ValueError, parser.ParserError) as err:
        msg = f"to_datetime: Malformed date: {value}"
        raise UtilsError(msg) from err


def to_bool(value: str|int) -> bool:
    """Convert a string to a boolean, from its English or French spelling (`yes`, `true`, `oui`, `vrai`, `1`...)

    Args:
        value (str | int): Value describing a boolean state, case insensitive

    Returns:
        bool: True or False

    Raises:
        UtilsError: The value is not recognized
    """
    svalue = str(value)

    dico = {
        1: True, '1': True,
        'o': True, 'oui': True,
        'vrai': True, 'true': True,
        'y': True, 'yes': True,

        0: False, '0': False,
        'n': False, 'non': False,
        'faux': False,
        'false': False, 'no': False,
        'none': False, 'null': False,
    }

    try:
        return dico[svalue.lower()]

    except KeyError:
        msg = f"to_bool: The value cannot be converted to bool. Got: {value}"
        raise UtilsError(msg)


def to_float(float_value: str) -> float:
    """Convert a string to a float. The decimal separator can be a comma

    Args:
        float_value (str): Number as text

    Returns:
        float: The number. `0` for `"NC"`, `"ND"`, `"-"` and `""`, `None` for `None`

    Raises:
        UtilsError: The value is not a number
    """
    if float_value is None:
        return None

    try:
        return float(float_value)

    except (TypeError, ValueError):
        if isinstance(float_value, str):
            stripped = float_value.strip()
            zero_str = ('NC', '-', '', 'ND')
            if stripped in zero_str:
                return 0
            if ',' in float_value:
                return float(float_value.replace(',', '.').replace(' ', ''))

        msg = f"to_float: The value cannot be converted to float. Got: {float_value}"
        raise UtilsError(msg)


def to_int(int_value: str) -> int:
    """Convert a string to an integer

    Args:
        int_value (str): Integer as text

    Returns:
        int: The integer. `None` for `None`

    Raises:
        UtilsError: The value is not an integer
    """
    if int_value is None:
        return None

    try:
        ivalue = int(int_value)
        return ivalue

    except (TypeError, ValueError):
        msg = f"to_int: The value cannot be converted to int. Got: {int_value}"
        raise UtilsError(msg)
