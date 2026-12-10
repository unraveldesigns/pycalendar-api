# How it Works

The rules behind the dates returned by the API.

## National holidays

National holidays have a fixed date in the Gregorian calendar.

Morocco is a kingdom, and some of them depend on the reigning King: his accession to the throne (*Fête du trône*) and his birthday (*Fête de la jeunesse*).

## Religious holidays

Religious holidays follow the Hijri calendar, where a month starts with the sighting of the moon. Their exact date is only known a few days ahead.

- Before the moon sighting, the date is calculated and its status is `CalHolidayStatus.ESTIMATED`. **It may shift by one day.**
- Once confirmed, the status changes to `CalHolidayStatus.OFFICIAL`.

## Exceptional holidays

The government sometimes grants an additional day off, for instance to extend Aid al Fitr. Its type is `CalHolidayType.EXCEPTIONAL`.

## Weekends

Saturdays and Sundays are days off. Officially only Sunday is, but since the economy runs from Monday to Friday, we consider both for a better user and developer experience.

## What each API returns

| | [Holidays](guides/holidays.md) | [Business Days](guides/business-days.md) | [Tagged Calendar](guides/tagged-calendar.md) |
| --- | --- | --- | --- |
| **National or religious holiday** | Returned | Day off | `HOLIDAY` |
| **Estimated religious holiday** | Returned, with the status `Estimated` | Day off | `HOLIDAY` |
| **Exceptional holiday** | Returned | Day off | Not tagged: a regular day |
| **Holiday on a weekend** | Returned | Day off | `WEEKEND`, with `is_holiday=True` |
| **Weekend** | Not returned | Day off | `WEEKEND` |

## History

A holiday is returned from the year it came into force, not before. For instance, the Amazigh New Year (January 14th) only appears from 2024 onwards.

Holidays are stored as a [slowly changing dimension of type 2](https://en.wikipedia.org/wiki/Slowly_changing_dimension), which keeps the past calendars as they were.

## Years covered

| | Years |
| --- | --- |
| **National holidays** | Every year, see [History](#history) |
| **Religious holidays** | From **2006**. Earlier years will be added, back to **1985** |
| **Business Days** | **1990 to 2044**, the API returns an error for the other years |
| **Tagged Calendar** | **2000 to 2040** |

Two limits to keep in mind:

- **Future years.** Religious holidays are added progressively: as of December 2026, the estimates stop at 2027. The following years only contain the national holidays, so **their business days are overestimated**.
- **Past years.** Some religious holidays that fell on a weekend are missing. The business days are not affected.
