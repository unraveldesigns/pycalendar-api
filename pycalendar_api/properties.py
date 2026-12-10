from collections.abc import Sequence
from enum import StrEnum
from typing import Self


class CalHolidayType(StrEnum):
    """Type of a holiday

    - **National**: Fixed date holiday, i.e: Labour Day, Throne Day
    - **Religious**: Holiday of the Hijri calendar, i.e: Aid al Fitr, Aid al Adha
    - **Exceptional**: One-off or bridge holiday
    - **ND**: Not determined. As a filter, behaves like `None` (no filter)
    """
    ND = "ND"
    RELIGIOUS = "Religious"
    NATIONAL = "National"
    EXCEPTIONAL = "Exceptional"


class CalHolidayStatus(StrEnum):
    """Status of a holiday

    Religious holidays depend on the moon sighting: they are **Estimated** until it is confirmed, then **Official**.
    The confirmation may **shift the estimated date by one day**. The other types of holidays are always Official.

    - **Official**: The date of the holiday is confirmed
    - **Estimated**: Religious holiday, before the moon sighting
    - **ND**: Not determined
    """
    ND = "ND"
    ESTIMATED = 'Estimated'
    OFFICIAL = 'Official'


class DayKind(StrEnum):
    """Kind of a day of the Tagged Calendar. Every day has exactly one kind:

    - **BUSINESS**: The day is an open business day
    - **WEEKEND**: The day is a Saturday or a Sunday. A holiday falling on a weekend is a `WEEKEND`
    - **HOLIDAY**: The day is a holiday falling on a weekday
    - **ND**: Not determined
    """
    ND = "ND"
    BUSINESS = "BUSINESS"
    WEEKEND = "WEEKEND"
    HOLIDAY = "HOLIDAY"


class CalMode(StrEnum):
    """Mode used to calculate the reference dates of dynamic periods. i.e: 3:M, 23:W, 12:Y, ...

    - **D**: Daily, based on the business days
    - **W**: Weekly, based on the **Fridays**. Returns the last week date related to the provided period
    """
    DAILY = "D"
    WEEKLY = "W"

    @classmethod
    def align_mode_calendar(cls, *modes_calendars: Sequence[Self]):
        """Common mode of several calendars, according to the frequency they represent

        A `DAILY` calendar can be represented as `WEEKLY`, but a `WEEKLY` one does not have all the dates of a `DAILY` one.
        """
        if all(x == cls.DAILY for x in modes_calendars):
            return cls.DAILY

        return cls.WEEKLY


class CalFreq(StrEnum):
    """Frequency of a series of dates

    - **D**: Daily
    - **W**: Weekly
    - **M**: Monthly
    - **Q**: Quarterly
    - **S**: Semi-annually
    - **Y**: Yearly
    - **ND**: Not determined
    """
    ND = "ND"
    DAILY = "D"
    WEEKLY = "W"
    MONTHLY = "M"
    QUARTERLY = "Q"
    SEMIANNUALLY = "S"
    YEARLY = "Y"

    @classmethod
    def ordered(cls, as_str: bool=False) -> tuple["CalFreq"]:
        """Frequencies from the shortest to the longest, without `ND`"""
        gen = (m for m in cls if m != "ND")
        if as_str:
            return tuple(str(m) for m in gen)

        return tuple(gen)


class CalStep(StrEnum):
    """Steps of the dynamic periods, in the format `number:step`

    - **D**: Days, i.e: `180:D` is 180 days
    - **W**: Weeks, i.e: `26:W` is 26 weeks
    - **M**: Months, i.e: `6:M` is 6 months
    - **Y**: Years, i.e: `2:Y` is 2 years
    """
    D = 'D'
    M = 'M'
    W = 'W'
    Y = 'Y'
