# Exceptions

See the [Error Handling](../guides/error-handling.md) guide for what to catch, and when.

## Hierarchy

```text
CalendarAPIError
├── CalendarAPIClientError
│   └── CalendarAPIAuthError
├── CalendarAPIParamError
├── CalendarAPIStructError
└── CalendarAPIConfigError
    └── ConfigurationError
```

[`UtilsError`](utils.md#pycalendar_api.utils.app_utils.UtilsError), raised by the conversion helpers, is not part of it.

## Exception classes

::: pycalendar_api.exceptions.CalendarAPIError
    options:
      heading_level: 3

::: pycalendar_api.exceptions.CalendarAPIClientError
    options:
      heading_level: 3

::: pycalendar_api.exceptions.CalendarAPIAuthError
    options:
      heading_level: 3

::: pycalendar_api.exceptions.CalendarAPIParamError
    options:
      heading_level: 3

::: pycalendar_api.exceptions.CalendarAPIStructError
    options:
      heading_level: 3

::: pycalendar_api.exceptions.CalendarAPIConfigError
    options:
      heading_level: 3

::: pycalendar_api.config.exceptions.ConfigurationError
    options:
      heading_level: 3
