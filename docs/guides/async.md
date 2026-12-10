# Async Client

`AsyncCalendarApi` has the same operations as `CalendarApi`, with the same arguments and results. Add `await` to each call.

=== "Async"

    ```python
    import asyncio
    from datetime import date

    from pycalendar_api import AsyncCalendarApi


    async def main():
        async with AsyncCalendarApi.from_env() as api:
            result = await api.bdays.next_date(date(2026, 1, 13))
            print(result.next_date)


    asyncio.run(main())
    ```

=== "Sync"

    ```python
    from datetime import date

    from pycalendar_api import CalendarApi


    def main():
        with CalendarApi.from_env() as api:
            result = api.bdays.next_date(date(2026, 1, 13))
            print(result.next_date)


    main()
    ```

```text title="Output"
2026-01-15
```

## Run requests concurrently

```python
async def main():
    async with AsyncCalendarApi.from_env() as api:
        holidays, bdays, january = await asyncio.gather(
            api.holidays.year(2026),
            api.bdays.bdays_of(2026),
            api.tagged.month(2026, 1),
        )
        print(len(holidays), len(bdays), january.label)


asyncio.run(main())
```

```text title="Output"
20 244 January 2026
```

## Close the client

`async with` closes the connections for you. Without it, call `await api.aclose()` (the sync client has `close()`).

In a web application, create the client once at startup and close it at shutdown, rather than for each request.

## See also

- [Configuration](configuration.md): the options are the same for both clients
- Reference: [`AsyncCalendarApi`](../reference-docs/client.md#pycalendar_api.api.AsyncCalendarApi)
