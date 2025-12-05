import os
from datetime import date, datetime
from typing import Any, Optional, Union

import arrow
from arrow import Arrow
from arrow.parser import TzinfoParser

DEFAULT_FORMAT = "YYYY-MM-DD HH:mm:ss"
SIMPLE_FORMAT = "YYYY-MM-DD"
SHORT_DATE_FORMAT = "YYYYMMDD"
DEFAULT_TZ = TzinfoParser.parse(os.getenv("TZ", "Asia/Shanghai"))


def get_now_millis():
    return arrow.now().int_timestamp * 1000


def get_now(
    days: Optional[int] = None,
    hour: Optional[int] = None,
    minute: Optional[int] = None,
    second: Optional[int] = None,
    microsecond: Optional[int] = None,
) -> Arrow:
    now_date = arrow.now()
    shift_kwargs = {}
    if days:
        shift_kwargs["days"] = days
    if shift_kwargs:
        now_date = now_date.shift(**shift_kwargs)
    replace_kwargs = {}
    if hour is not None:
        replace_kwargs["hour"] = hour
    if minute is not None:
        replace_kwargs["minute"] = minute
    if second is not None:
        replace_kwargs["second"] = second
    if microsecond is not None:
        replace_kwargs["microsecond"] = microsecond
    if replace_kwargs:
        return now_date.replace(**replace_kwargs)
    return now_date


def get_today() -> date:
    return arrow.now().date()


def date_format(
    value: Union[Arrow | datetime | date | int], format_str: str = DEFAULT_FORMAT, tz: Optional[str] = None
) -> str:
    if isinstance(value, Arrow):
        return value.format(format_str)
    if isinstance(value, int):
        return arrow.get(value, tzinfo=DEFAULT_TZ).format(format_str)
    return arrow.get(value).format(format_str)


def now_format(format_str: str = DEFAULT_FORMAT):
    return date_format(get_now(), format_str)


def date_parse(value: Union[str | datetime, date, Any], tz_info="local") -> Arrow:
    return arrow.get(value, tzinfo=tz_info)


def date_parse_to_date(value: Union[str | datetime, date]) -> date:
    return date_parse(value).date()
