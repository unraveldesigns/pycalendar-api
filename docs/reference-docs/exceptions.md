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

::: pycalendar_api.exceptions.CalendarAPIError

::: pycalendar_api.exceptions.CalendarAPIClientError

::: pycalendar_api.exceptions.CalendarAPIAuthError

::: pycalendar_api.exceptions.CalendarAPIParamError

::: pycalendar_api.exceptions.CalendarAPIStructError

::: pycalendar_api.exceptions.CalendarAPIConfigError

::: pycalendar_api.config.exceptions.ConfigurationError
