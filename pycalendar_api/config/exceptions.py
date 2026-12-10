from pycalendar_api.exceptions import CalendarAPIConfigError


class ConfigurationError(CalendarAPIConfigError):
    """The configuration is missing or cannot be read: API key not found in the environment, configuration file not found..."""
