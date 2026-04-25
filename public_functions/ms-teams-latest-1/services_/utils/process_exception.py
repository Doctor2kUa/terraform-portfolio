import traceback


def process_exception(exc: BaseException | None) -> str:
    if not isinstance(exc, BaseException):
        return ""
    tb_str = traceback.format_exception(type(exc), exc, exc.__traceback__)
    return f"\nException {type(exc)} {exc}: {''.join(tb_str)}"
