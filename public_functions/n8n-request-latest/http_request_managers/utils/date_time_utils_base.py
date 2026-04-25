from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo


class DateTimeUtils:
    def __init__(self, app_time_zone: str = "UTC") -> None:
        self._app_time_zone = ZoneInfo(app_time_zone)
        self.seconds_in_minute = 60
        self.seconds_in_hour = 3600
        self.seconds_in_day = 86400
        self.seconds_in_week = 604800
        self.seconds_in_month = 2592000
        self.seconds_in_year = 31536000

    def get_date_time_from_timestamp(self, date_time_timestamp: int) -> datetime:
        return datetime.fromtimestamp(date_time_timestamp, tz=self._app_time_zone)

    @staticmethod
    def get_date_time_from_isoformat(date_time_isoformat: str) -> datetime:
        return datetime.fromisoformat(date_time_isoformat)

    def get_date_time_now(self) -> datetime:
        return datetime.now(tz=self._app_time_zone)

    def get_date_time_now_strftime(self) -> str:
        return self.get_date_time_now().strftime("%Y-%m-%dT%H:%M:%S.%f")

    def get_date_time_now_isoformat(self) -> str:
        return self.get_date_time_now().isoformat()

    def get_date_time_now_isoformat_no_milliseconds(self) -> str:
        return self.get_date_time_now().replace(microsecond=0).isoformat()

    def get_date_time_now_timestamp(self) -> int:
        return int(self.get_date_time_now().timestamp())

    def convert_app_date_time_to_date_time_by_time_zone(
        self,
        date_time_app: datetime,
        time_zone: str,
    ) -> datetime:
        if date_time_app.tzinfo is None:

            date_time_app = date_time_app.replace(tzinfo=self._app_time_zone)

        target_time_zone = ZoneInfo(time_zone)
        return date_time_app.astimezone(target_time_zone)

    def convert_date_to_datetime(
        self,
        date_: date,
    ) -> datetime:
        date_time = datetime.combine(date_, datetime.min.time())
        return date_time.replace(tzinfo=self._app_time_zone)

    def get_last_moment_previous_minute(
        self,
        date_time_now: datetime | None = None,
    ) -> datetime:
        """
        Returns the datetime for the last moment of the previous minute (e.g., 12:34:59).
        """
        if date_time_now is None:
            date_time_now = self.get_date_time_now()
        previous_minute = date_time_now.replace(
            second=0,
            microsecond=0,
        ) - timedelta(minutes=1)
        return previous_minute.replace(second=59, microsecond=999999)

    def get_last_moment_previous_hour(
        self,
        date_time_now: datetime | None = None,
    ) -> datetime:
        """
        Returns the datetime for the last moment of the previous hour (e.g., 12:59:59).
        """
        if date_time_now is None:
            date_time_now = self.get_date_time_now()
        previous_hour = date_time_now.replace(
            minute=0,
            second=0,
            microsecond=0,
        ) - timedelta(hours=1)
        return previous_hour.replace(minute=59, second=59, microsecond=999999)

    def get_last_moment_previous_day(
        self,
        date_time_now: datetime | None = None,
    ) -> datetime:
        """
        Returns the datetime for the last moment of the previous day (e.g., 23:59:59).
        """
        if date_time_now is None:
            date_time_now = self.get_date_time_now()
        previous_day = date_time_now.replace(
            hour=0,
            minute=0,
            second=0,
            microsecond=0,
        ) - timedelta(days=1)
        return previous_day.replace(
            hour=23,
            minute=59,
            second=59,
            microsecond=999999,
        )

    @staticmethod
    def get_seconds_from_hour_minute_second(
        hour: int,
        minute: int,
        second: int,
    ) -> int:
        return hour * 3600 + minute * 60 + second

    def format_seconds_verbose(self, seconds: float) -> str:
        years, seconds = divmod(
            seconds, self.seconds_in_year
        )  # 1 year = 365 * 24 * 3600
        months, seconds = divmod(
            seconds, self.seconds_in_month
        )  # 1 month = 30 * 24 * 3600
        days, seconds = divmod(seconds, self.seconds_in_day)  # 1 day = 24 * 3600
        hours, seconds = divmod(seconds, self.seconds_in_hour)  # 1 hour = 3600 seconds
        minutes, seconds = divmod(
            seconds, self.seconds_in_minute
        )  # 1 minute = 60 seconds

        parts = []
        if years > 0:
            parts.append(f"{round(years)} year" + ("s" if years != 1 else ""))
        if days > 0 or years > 0:
            parts.append(f"{round(days)} day" + ("s" if days != 1 else ""))
        if hours > 0 or days > 0 or years > 0:
            parts.append(f"{round(hours)} hour" + ("s" if hours != 1 else ""))
        if minutes > 0 or hours > 0 or days > 0 or years > 0:
            parts.append(f"{round(minutes)} minute" + ("s" if minutes != 1 else ""))
        if seconds > 0 or minutes > 0 or hours > 0 or days > 0 or years > 0:
            parts.append(f"{round(seconds)} second" + ("s" if seconds != 1 else ""))
        else:
            parts.append("0 seconds")

        return ", ".join(parts)
