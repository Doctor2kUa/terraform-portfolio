"""Context variables for sharing LLM wrapper across the application."""

from contextvars import ContextVar
from typing import Optional

# Context variable to store the LLM wrapper for current execution context
llm_wrapper_context: ContextVar[Optional[object]] = ContextVar(
    "llm_wrapper", default=None
)


def set_llm_wrapper(wrapper):
    """Set the LLM wrapper in the current context."""
    llm_wrapper_context.set(wrapper)


def get_llm_wrapper():
    """Get the LLM wrapper from the current context."""
    wrapper = llm_wrapper_context.get()
    if wrapper is None:
        raise RuntimeError(
            "LLM wrapper not found in context. Make sure to call set_llm_wrapper() first."
        )
    return wrapper
