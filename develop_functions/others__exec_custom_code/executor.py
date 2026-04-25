import datetime as package_datetime
import re
import sys
import traceback
from datetime import datetime
from typing import Any, TypedDict

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from pydantic import BaseModel
from pydantic import BaseModel as PydanticBaseModel
from pydantic import Field as PydanticField


class ActionExecutionError(Exception):
    def __init__(self, exception: BaseException, line_number: int) -> None:
        self.line_number = line_number
        self.exception = exception
        self.exception_class = self.exception.__class__.__name__
        super().__init__(exception)

    def __deepcopy__(self, memo: dict) -> "ActionExecutionError":
        # Create a new instance with the same exception and line number
        copy_instance = ActionExecutionError(self.exception, self.line_number)
        memo[id(self)] = copy_instance
        return copy_instance

    def format_action_error(self, action: str) -> str:
        start_line = 2 if action.strip().startswith("async def") else 1
        action_lines = action.split("\n")[start_line:-3]
        error_code = ""
        for i, line in enumerate(action_lines):
            error_code += line + "\n"
            if i == self.line_number - 1 - start_line:
                indent = len(line) - len(line.lstrip())
                error_code += indent * " " + "^" * (len(line) - indent) + "\n"
        return (
            "Action execution has failed. "
            f"Line {self.line_number} is broken:\n"
            f"{error_code}\n"
            # f"{self.exception.__class__.__name__}: {self.exception}"
        )


class ActionExecutor:
    @staticmethod
    def actions_formatter(actions_str: str, catch_errors: bool = True) -> str:
        """
        Formats actions code text block to fix indentation
        Covers the code with try-except block.
        """
        if not actions_str.strip():
            return ""

        # get first line tabulation number and remove it for all next lines
        code_lines = actions_str.split("\n")
        common_indent = len(code_lines[0]) - len(code_lines[0].lstrip())
        formatted_code_lines = [
            code_line[common_indent:] for code_line in code_lines if code_line.strip()
        ]
        if catch_errors:
            catch_expr = (
                "except Exception:\n"
                "   from sys import exc_info\n"
                "   exc_type, exc_value, exc_traceback = exc_info()\n"
                "   raise ActionExecutionError(exc_value, exc_traceback.tb_lineno)"
            )
            return (
                "try:\n    " + "\n    ".join(formatted_code_lines) + "\n" + catch_expr
            )

        return "\n".join(formatted_code_lines)

    def actions_async_formatter(self, actions_str: str) -> str:
        """
        Formats actions code text block to fix indentation.
        NOTE: wraps action to async function - actions_async
        """
        formatted_actions = self.actions_formatter(actions_str)
        if not formatted_actions:
            return ""

        async_func_str = "async def actions_async():\n"
        formatted_actions_w_indent = [
            f"    {action_line}" for action_line in formatted_actions.split("\n")
        ]
        return async_func_str + "\n".join(formatted_actions_w_indent)

    @staticmethod
    def get_allowed_variables() -> dict[str, Any]:
        """Returns tuple of allowed vars"""
        allowed_vars: dict[str, Any] = {
            "HumanMessage": HumanMessage,
            "AIMessage": AIMessage,
            "SystemMessage": SystemMessage,
            "TypedDict": TypedDict,
            "PydanticBaseModel": PydanticBaseModel,
            "PydanticField": PydanticField,
            "BaseModel": BaseModel,
        }
        return allowed_vars

    @property
    def allowed_builtins(self) -> dict:
        """Collects safe built-in methods, that should available while executing actions"""
        return {
            "max": max,
            "min": min,
            "sum": sum,
            "round": round,
            "print": print,
            "bool": bool,
            "len": len,
            "str": str,
            "any": any,
            "Any": Any,
            "range": range,
            "sorted": sorted,
            "zip": zip,
            "type": type,
            "exc_info": sys.exc_info,
            "Exception": Exception,
            "re": re,
            "all": all,
            "int": int,
            "dict": dict,
            "list": list,
            "tuple": tuple,
            "set": set,
            "datetime": datetime,
            "getattr": getattr,
            "__build_class__": __build_class__,
            "__name__": __name__,
            # "__import__": __import__,
            "timedelta": package_datetime.timedelta,
            "next": next,
            "enumerate": enumerate,
        }

    async def arun(self, action: str) -> None:
        """Runs the text-block code asynchronously"""
        action = self.actions_async_formatter(action)
        # NOTE: local vars are defined in globals, because we run code in inner function (no access to locals)
        globals_ = {
            "__builtins__": self.allowed_builtins,
            **self.get_allowed_variables(),
            "ActionExecutionError": ActionExecutionError,  # TODO: hotfix - had to add here to avoid NameError
        }
        locals_: dict = {}
        exec(
            # exec() can be quite slow, so we should compile it beforehand
            compile(action, "", "exec"),  # exec, eval, single
            globals_,
            locals_,
        )
        try:
            return await locals_["actions_async"]()
        except ActionExecutionError as e:
            error_str = e.format_action_error(action) + "".join(
                traceback.format_exception(e),
            )
            raise Exception(error_str)
