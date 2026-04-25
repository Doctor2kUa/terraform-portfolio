import re

TIMER_TIME_PATTERN = r"(\d+d)?\s*(\d+h)?\s*(\d+m)?\s*(\d+s)?"


def convert_time_str_to_seconds(time: str) -> float:
    """
    Converts time str to seconds.
    Args:
        :param str time: in format "_d _h _m", ex: "1d 5h 10m 3s". ex: "3s"
    """
    matches = re.findall(TIMER_TIME_PATTERN, time)

    days = 0
    hours = 0
    minutes = 0
    seconds = 0
    # Extract the first (and should be the only) match
    if matches:
        match = matches[0]

        # remove the 'd'/'h'/'m'/'s' and convert to int
        days = int(match[0][:-1]) if match[0] else 0
        hours = int(match[1][:-1]) if match[1] else 0
        minutes = int(match[2][:-1]) if match[2] else 0
        seconds = int(match[3][:-1]) if match[3] else 0

        # validation
        if 0 > days > 365 or 0 > hours > 24 or 0 > minutes > 60:
            raise ValueError("Invalid time format")

    time_in_seconds = days * 86400 + hours * 3600 + minutes * 60 + seconds
    if time_in_seconds == 0:
        raise ValueError("Invalid time format. Time can't be 0")

    return time_in_seconds
