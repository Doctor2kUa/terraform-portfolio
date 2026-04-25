import contextvars
import datetime
import inspect
import traceback
from typing import TypedDict, Any, cast

from aiologger.loggers.json import JsonLogger

aiologger_logger = JsonLogger.with_default_handlers(
    exclude_fields=[
        "line_number",
        "function",
        "file_path",
    ],
    flatten=True,
    serializer_kwargs={"ensure_ascii": False},
)

logger_var: contextvars.ContextVar["ScopedLogger"] = contextvars.ContextVar("current_logger")


def logger_() -> "ScopedLogger":
    return logger_var.get()


# for supporting older versions of functions
def _logger_info(msg, **kwargs):
    try: logger_var.get().info(msg, **kwargs)
    except Exception as e: aiologger_logger.info(msg)
def _logger_error(msg, exc, **kwargs):
    try: logger_var.get().error(msg, exc, **kwargs)
    except Exception as e: aiologger_logger.error(msg)

print = lambda *args: _logger_info(''.join(args))  # NOTE: we override print, so when user calls print, it will be logged and passed to func's output
logger_.info = lambda msg, **kwargs: _logger_info(msg, **kwargs)
logger_.error = lambda msg, exc=None, **kwargs: _logger_error(msg, exc, **kwargs)
logger_.exception = lambda msg, exc=None, **kwargs: _logger_error(msg, exc, **kwargs)



class ExceptionInfo(TypedDict):
    type: str
    message: str
    traceback: str


class StaticContext(TypedDict, total=False):
    filepath: str
    line_number: int
    function_name: str
    service_name: str
    instance_id: str
    commit_hash: str


class StaticContextExtra(TypedDict, total=False):
    instance_id: str
    commit_hash: str


class ContextMessage(TypedDict, total=False):
    timestamp: str
    message: str
    filepath: str
    line_number: int
    function_name: str
    service_name: str
    instance_id: str | None
    commit_hash: str | None
    trace_id: str | None
    correlation_id: str | None
    env: str | None
    user_id: str | None
    exception: ExceptionInfo


class MessageContextBuilder:
    def __init__(
            self,
            service_name: str,
            commit_hash: str | None = None,
            instance_id: str | None = None,
            default_trace_id: str | None = None,
            default_correlation_id: str | None = None,
            extra: dict | None = None,
    ):
        self.service_name = service_name
        self.commit_hash = commit_hash
        self.instance_id = instance_id
        self.default_trace_id = default_trace_id
        self.default_correlation_id = default_correlation_id
        self.extra = extra or {}

        self._context_cache: dict[Any, Any] = {}

    def build_message(
            self,
            msg: str,
            exc: BaseException | None = None,
            trace_id: str | None = None,
            correlation_id: str | None = None,
            extra: dict | None = None,
    ) -> ContextMessage:
        static_context = self._get_static_context()

        enriched_message: ContextMessage = {
            "timestamp": datetime.datetime.now().isoformat(),
            "message": msg,
            **static_context,
        }

        if exc is not None:
            enriched_message["exception"] = {
                "type": type(exc).__name__,
                "message": str(exc),
                "traceback": self._process_exception(exc),
            }

        if (final_trace_id := trace_id or self.default_trace_id) is not None:
            enriched_message["trace_id"] = final_trace_id

        if (
                final_correlation_id := correlation_id or self.default_correlation_id
        ) is not None:
            enriched_message["correlation_id"] = final_correlation_id

        merged_extra = {**self.extra, **(extra or {})}
        merged_extra = {k: v for k, v in merged_extra.items() if v is not None}
        enriched_message.update(cast(ContextMessage, merged_extra))
        return enriched_message

    def _get_static_context(self, caller_depth: int = 5) -> StaticContext:
        frame_info = inspect.stack()[caller_depth]
        key = (frame_info.filename, frame_info.lineno, frame_info.function)

        if key not in self._context_cache:
            static_context: StaticContext = {
                "filepath": frame_info.filename,
                "line_number": frame_info.lineno,
                "function_name": frame_info.function,
                "service_name": self.service_name,
            }

            if self.instance_id is not None:
                static_context["instance_id"] = self.instance_id

            if self.commit_hash is not None:
                static_context["commit_hash"] = self.commit_hash

            self._context_cache[key] = static_context

        return self._context_cache[key]

    @staticmethod
    def _process_exception(exc: BaseException) -> str:
        tb_str = traceback.format_exception(type(exc), exc, exc.__traceback__)
        return "".join(tb_str)


class ScopedLogger:
    def __init__(self, builder: MessageContextBuilder):
        self.builder = builder
        self.messages: list[ContextMessage] = []

    def info(self, msg: str, **kwargs):
        message = self.builder.build_message(msg, **kwargs)
        aiologger_logger.info(msg)
        self.messages.append(message)

    def error(self, msg: str, exc: BaseException, **kwargs):
        message = self.builder.build_message(msg, exc=exc, **kwargs)
        aiologger_logger.error(msg)
        self.messages.append(message)

    def get_logs(self) -> list[ContextMessage]:
        return self.messages
