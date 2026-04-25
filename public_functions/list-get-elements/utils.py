import re
from copy import deepcopy
from typing import Any

SUPPORTED_FILTERING_LOOKUPS = [
    "__in",
    "__contains",
    "__contains_elements_from_list",
    "__gt",
    "__gte",
    "__lt",
    "__lte",
    "__isnull",
]
QUERY_EXAMPLE_DESCRIPTION = f"""
You may pass non-complex types like int, string, bool, etc.
And complex ones - list, dict. If list - finds full match. If dict - finds by fields
If you pass dict with dunders - finds by dunders (in priority)
NOTE: __index__ starts from 1 (not from 0)
If you pass dict with multiple conditions - finds by all conditions

Example:
{{
    __index__: 5, 'first', 'last'
    __regex__: r"^\d{3}$"
    id: 12345
    name: 'Apple'
    author.name: 'Steve Jobs'
    hashtags__in: ['tiktok']
    likes__gte: 100
}}
NOTE: author is dict, hashtags is list of dict, so you can do nested search
Supported filtering operators: {SUPPORTED_FILTERING_LOOKUPS}
""".strip()


def match_query(obj_from_list: list | dict, query: dict) -> bool:
    """
    Check if obj_from_list matches query
    For example:
    obj_from_list = {
        'a': {
            'b': 1
        },
        'c': 1
    }
    query = {
        'a.b': 1
    }
    returns True
    """
    for key, search_value in query.items():
        path = key.split(".")
        if not match_path(obj_from_list, path, search_value):
            return False
    return True


def match_path(  # noqa: PLR0911
    obj_from_list: list | dict,
    path: str,
    search_value: Any,
    operator: str | None = None,
) -> bool:
    """
    Searching search_value in object by path
    For example:
    obj_from_list = {
        'a': {
            'b': 1
        },
        'c': 1
    }
    path = 'a.b'
    search_value = 1
    returns True
    """
    if not path:
        if operator:
            match operator:
                case "in":
                    return obj_from_list in search_value
                case "contains":
                    return search_value in obj_from_list
                case "__contains_elements_from_list":
                    match search_value:
                        case list():
                            return all(item in obj_from_list for item in search_value)
                        case _:
                            return search_value in obj_from_list
                case "gt":
                    return obj_from_list > search_value
                case "gte":
                    return obj_from_list >= search_value
                case "lt":
                    return obj_from_list < search_value
                case "lte":
                    return obj_from_list <= search_value
                case "isnull":
                    return bool(obj_from_list) != search_value
        return obj_from_list == search_value

    key = path[0]
    rest = path[1:]
    operator = (
        key.split("__")[-1]
        if any(path[0].endswith(operator) for operator in SUPPORTED_FILTERING_LOOKUPS)
        else None
    )
    # we remove operator from the key
    for oprtr in SUPPORTED_FILTERING_LOOKUPS:
        if key.endswith(oprtr):
            key = key[: -len(oprtr)]
            break

    if isinstance(obj_from_list, dict):
        if key in obj_from_list:
            # we call it recursively and pass path from the current rest
            return match_path(obj_from_list[key], rest, search_value, operator)
        return False
    elif isinstance(obj_from_list, list):
        # check if any item in the list matches the path
        return match_path(obj_from_list, path, search_value, operator)
    return False


def _get_element_by_index(lst: list, index: int) -> Any:
    try:
        return lst[index]
    except IndexError:
        return None


def get_elements(
    lst: list,
    element: dict | Any,
    should_return_first: bool = False,
) -> list[Any] | Any:
    r"""
    Retrieve element from list
    It will return list of elements or one element if should_return_first is True
    You may pass non-complex types like int, string, bool, etc.
    And complex ones - list, dict. If list - finds full match. If dict - finds by fields
    If you pass dict with dunders - finds by dunders (in priority)
    NOTE: __index__ starts from 1 (not from 0)
    If you pass dict with multiple conditions - finds by all conditions

    Example:
    {
        __index__: 5, 'first', 'last'
        __regex__: r"^\d{3}$"
        id: 12345
        name: 'Apple'
        author.name: 'Steve Jobs'
        hashtags__in: ['tiktok']
        likes__gte: 100
    }
    NOTE: author is dict, hashtags is list of dict, so you can do nested search
    See supported filtering operators in SUPPORTED_FILTERING_LOOKUPS

    TODO (TBD):  __logic__ - AND or OR
    """
    matches = deepcopy(lst)  # then we'll filter out elements, that match criteria

    if not isinstance(element, dict):
        return [item for item in matches if item == element]

    if "__index__" in element:
        index_val = element["__index__"]
        if isinstance(index_val, int):
            index = index_val - 1 if index_val > 0 else 0
        else:
            index = 0 if index_val == "first" else -1
        matches = [_get_element_by_index(matches, index)]

    if "__regex__" in element:
        elements_to_match = [item for item in matches if isinstance(item, str | int)]
        match_res = [
            item
            for item in elements_to_match
            if re.match(element["__regex__"], str(item))
        ]
        matches = [item for item in matches if item in match_res]

    # if these are not reserved keys (like above)
    if any(key for key in list(element.keys()) if not key.startswith("__")):
        fields_query = {
            key: element[key]
            for key in list(element.keys())
            if not key.startswith("__")
        }
        matches = [item for item in matches if match_query(item, fields_query)]

    if should_return_first:
        matches = matches[0] if matches else None  # type: ignore[assignment]

    return matches
