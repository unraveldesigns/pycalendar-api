# Resources

The operations of the API, grouped by domain. A resource is an attribute of the [client](client.md): `api.holidays`, `api.bdays`, `api.tagged`.

## Sync resources

::: pycalendar_api.domains.holidays.HolidaysResource
    options:
      heading_level: 3
      inherited_members: false

::: pycalendar_api.domains.bdays.BDaysResource
    options:
      heading_level: 3
      inherited_members: false

::: pycalendar_api.domains.tagged.TaggedCalendarResource
    options:
      heading_level: 3
      inherited_members: false

::: pycalendar_api.domains.health.HealthsResource
    options:
      heading_level: 3
      inherited_members: false

## Async resources

The resources of `AsyncCalendarApi`. They share the requests and the models of the sync ones.

::: pycalendar_api.domains.holidays.AsyncHolidaysResource
    options:
      heading_level: 3
      inherited_members: false

::: pycalendar_api.domains.bdays.AsyncBDaysResource
    options:
      heading_level: 3
      inherited_members: false

::: pycalendar_api.domains.tagged.AsyncTaggedCalendarResource
    options:
      heading_level: 3
      inherited_members: false

::: pycalendar_api.domains.health.AsyncHealthsResource
    options:
      heading_level: 3
      inherited_members: false

## Internals

The building blocks of the resources. You do not need them to use the client.

::: pycalendar_api.domains.base.BaseMixin
    options:
      heading_level: 3

::: pycalendar_api.domains.base.ApiCall
    options:
      heading_level: 3
