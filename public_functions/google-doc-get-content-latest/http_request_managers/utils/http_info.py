from enum import Enum, StrEnum  # type: ignore[attr-defined]


class HTTPMethod(Enum):
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"


class HTTPHeaderValue(StrEnum):
    APPLICATION_JSON = "application/json"
    APPLICATION_URLENCODED = "application/x-www-form-urlencoded"
    APPLICATION_OCTET_STREAM = "application/octet-stream"


class HTTPHeaderKey(StrEnum):
    CONTENT_TYPE = "Content-Type"
    AUTHORIZATION = "Authorization"
