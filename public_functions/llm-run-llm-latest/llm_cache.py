from __future__ import annotations
from collections import defaultdict
from typing import TYPE_CHECKING, Any, Generator, Literal

from langchain_core.messages import AIMessage, AIMessageChunk, BaseMessage
from langchain_core.runnables import Runnable
from langchain_core.tools import StructuredTool
from schemas import AuthSettings, LLMModels
from utils import final_response_formatter


if TYPE_CHECKING:
    try:
        from langchain_openai import ChatOpenAI
    except ImportError:
        ChatOpenAI = Any


class LLMWrapper:
    def __init__(self, llm_client: Any):
        self.__llm_client = llm_client

        super().__init__()

    @property
    def llm_client(self) -> Any:
        return self.__llm_client

    def set_temperature(self, value: float) -> None:
        self.__llm_client.temperature = value  # type: ignore[union-attr]

    def bind_tools(
        self,
        tools: list[StructuredTool],
        tool_choice: str | None = None,
    ) -> Runnable:
        return self.__llm_client.bind_tools(tools, tool_choice=tool_choice)  # type: ignore[union-attr]

    async def ainvoke(
        self,
        messages: list[BaseMessage],
        runnable: Runnable | None = None,
        response_structure: dict[str, Any] | None = None,
        name: str = "LLM",
        **kwargs: Any,
    ) -> AIMessage:
        runnable = runnable or self.__llm_client
        if response_structure is not None:
            response_structure_tool = self.response_structure_tool(response_structure)
            runnable = runnable.bind_tools([response_structure_tool])
        runnable = runnable.with_config({"run_name": name})

        return await runnable.ainvoke(messages, **kwargs)

    async def astream(
        self,
        messages: list[BaseMessage],
        runnable: Runnable | None = None,
        response_structure: dict[str, Any] | None = None,
        name: str = "LLM",
        **kwargs: Any,
    ) -> Generator[AIMessageChunk, None, None]:
        runnable = runnable or self.__llm_client
        if response_structure is not None:
            response_structure_tool = self.response_structure_tool(response_structure)
            runnable = runnable.bind_tools([response_structure_tool])
        runnable = runnable.with_config({"run_name": name})
        return runnable.astream(messages, **kwargs)

    @staticmethod
    def response_structure_tool(
        response_structure: dict[str, Any] | None,
    ) -> StructuredTool | None:
        if response_structure is None:
            return None

        args_schema = {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "title": f"Schema for final response. {response_structure.get('title', '')}",
            "type": "object",
            "properties": response_structure["properties"],
            "required": response_structure["required"],
        }

        return StructuredTool.from_function(
            coroutine=final_response_formatter,
            name=final_response_formatter.__name__,
            description=(
                "You MUST always use this tool to structure your response to the user."
                f"NOTE: you MUST stick to response structure schema.\nJson schema:\n {args_schema}"
            ),
            args_schema=args_schema,
        )


class LLMCache:

    def __init__(self):
        self.__cache: dict[str, dict[LLMModels, dict[float, LLMWrapper]]] = defaultdict(
            dict
        )
        self.max_retries_default = 1
        self.timeout_default = 10 * 60
        self.max_tokens_default = None

    def get_model(
        self, model_name: LLMModels, auth_data: AuthSettings, temperature: float = 0
    ) -> ChatOpenAI:
        return self.get_model_wrapper(model_name, auth_data, temperature).llm_client

    def get_model_wrapper(
        self, model_name: LLMModels, auth_data: AuthSettings, temperature: float = 0
    ) -> LLMWrapper:
        model_cache_obj = self.__cache[
            self.get_api_key_for_model_vendor(model_name, auth_data)
        ]
        if (
            model_name not in model_cache_obj
            or temperature not in model_cache_obj[model_name]
        ):
            model_cache_obj[model_name] = {}
            model_cache_obj[model_name][temperature] = self._create_model(
                model_name, auth_data, temperature
            )
        return model_cache_obj[model_name][temperature]

    def _create_model(
        self,
        model_name: LLMModels,
        auth_data: AuthSettings,
        temperature: float = 0,
    ) -> LLMWrapper:
        common_params = {
            "model": model_name,
            "temperature": temperature,
            "timeout": self.timeout_default,
            "max_tokens": self.max_tokens_default,
            "max_retries": self.max_retries_default,
        }
        model_vendor = self.get_model_vendor(model_name)
        api_key = self.get_api_key_for_model_vendor(model_name, auth_data)

        if model_vendor == "openai":
            from langchain_openai import AzureChatOpenAI, ChatOpenAI

            model_instance = ChatOpenAI(
                **common_params,
                api_key=api_key,
            )
        elif model_vendor == "azure":
            from langchain_openai import AzureChatOpenAI, ChatOpenAI

            model_instance = AzureChatOpenAI(
                **common_params,
                azure_deployment=auth_data.azure_deployment,
                azure_endpoint=auth_data.azure_endpoint,
                api_version=auth_data.azure_api_version,
                api_key=api_key,
            )
        elif model_vendor == "claude":
            from langchain_anthropic import ChatAnthropic

            del common_params["max_tokens"]
            del common_params["max_retries"]
            model_instance = ChatAnthropic(
                **common_params,
                api_key=api_key,
            )
        elif model_vendor == "grok":
            from langchain_xai import ChatXAI

            model_instance = ChatXAI(
                **common_params,
                xai_api_key=api_key,
            )
        elif model_vendor == "deepseek":
            from langchain_deepseek import ChatDeepSeek

            model_instance = ChatDeepSeek(
                **common_params,
                api_key=api_key,
            )
        elif model_vendor == "google":
            from langchain_google_genai import ChatGoogleGenerativeAI

            model_instance = ChatGoogleGenerativeAI(
                **common_params,
                api_key=api_key,
            )
        elif model_vendor == "mistral":
            from langchain_mistralai import ChatMistralAI

            model_instance = ChatMistralAI(
                **common_params,
                api_key=api_key,
            )
        elif model_vendor == "qwen":
            from langchain_qwq import ChatQwen

            model_instance = ChatQwen(
                **common_params,
                api_key=api_key,
            )
        else:
            raise ValueError(f"Invalid model name: {model_name}")
        return LLMWrapper(model_instance)

    @staticmethod
    def get_model_vendor(
        model_name: str,
    ) -> Literal[
        "openai",
        "azure",
        "claude",
        "grok",
        "deepseek",
        "google",
        "mistral",
        "qwen",
    ]:
        if model_name == LLMModels.DEFAULT:
            return "openai"
        elif LLMModels.get_key(model_name).startswith("GPT_OPENAI"):
            return "openai"
        elif LLMModels.get_key(model_name).startswith("GPT_AZURE"):
            return "azure"
        elif LLMModels.get_key(model_name).startswith("CLAUDE_"):
            return "claude"
        elif LLMModels.get_key(model_name).startswith("GROK_"):
            return "grok"
        elif LLMModels.get_key(model_name).startswith("DEEPSEEK_"):
            return "deepseek"
        elif LLMModels.get_key(model_name).startswith("GEMINI_"):
            return "google"
        elif LLMModels.get_key(model_name).startswith("MISTRAL_"):
            return "mistral"
        elif LLMModels.get_key(model_name).startswith("QWEN_"):
            return "qwen"
        else:
            raise ValueError(f"Invalid model name: {model_name}")

    @staticmethod
    def get_api_key_for_model_vendor(model_name: str, auth_data: AuthSettings) -> str:
        model_vendor = LLMCache.get_model_vendor(model_name)
        if model_vendor == "openai":
            if auth_data.openai_api_key is None:
                raise ValueError(
                    f"OpenAI API key is required for model {model_name}. Please set openai_api_key in AuthSettings."
                )
            return auth_data.openai_api_key
        elif model_vendor == "azure":
            if auth_data.azure_openai_api_key is None:
                raise ValueError(
                    f"Azure OpenAI API key is required for model {model_name}. Please set azure_openai_api_key in AuthSettings."
                )
            return auth_data.azure_openai_api_key
        elif model_vendor == "claude":
            if auth_data.anthropic_api_key is None:
                raise ValueError(
                    f"Anthropic API key is required for model {model_name}. Please set anthropic_api_key in AuthSettings."
                )
            return auth_data.anthropic_api_key
        elif model_vendor == "grok":
            if auth_data.xai_api_key is None:
                raise ValueError(
                    f"XAI API key is required for model {model_name}. Please set xai_api_key in AuthSettings."
                )
            return auth_data.xai_api_key
        elif model_vendor == "deepseek":
            if auth_data.deepseek_api_key is None:
                raise ValueError(
                    f"DeepSeek API key is required for model {model_name}. Please set deepseek_api_key in AuthSettings."
                )
            return auth_data.deepseek_api_key
        elif model_vendor == "google":
            if auth_data.google_api_key is None:
                raise ValueError(
                    f"Google API key is required for model {model_name}. Please set google_api_key in AuthSettings."
                )
            return auth_data.google_api_key
        elif model_vendor == "mistral":
            if auth_data.mistral_api_key is None:
                raise ValueError(
                    f"Mistral API key is required for model {model_name}. Please set mistral_api_key in AuthSettings."
                )
            return auth_data.mistral_api_key
        elif model_vendor == "qwen":
            if auth_data.qwen_api_key is None:
                raise ValueError(
                    f"Qwen API key is required for model {model_name}. Please set qwen_api_key in AuthSettings."
                )
            return auth_data.qwen_api_key
        else:
            raise ValueError(f"Invalid model name: {model_name}")


llm_cache = LLMCache()
