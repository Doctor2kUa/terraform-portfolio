import json

from bson import ObjectId, json_util
from pydantic import BaseModel
from pymongo import AsyncMongoClient


class InputDataSchema(BaseModel):
    connection_string: str
    database: str
    collection: str
    filter: dict = {}
    (
        "You can specify values for first-level keys in the following form:\n\n"
        "`ObjectId(xxxxxxxxxxxxxxxxxxxxxxxx)`\n\n"
        "to denote that they have the ObjectId type"
    )
    projection: dict[str, bool] = {}
    (
        "We only support projection in the form of dict right now. "
        "Keys should be field names and values True (if the field should be included in the output) "
        "or False (if the field should be excluded)"
    )
    limit: int = 0
    skip: int = 0
    sort: dict[str, int] = {}
    (
        "Must be a dict where the keys are fields to sort by "
        "and values are either -1 (which means sort by this field in descending order) "
        "or 1 (which means ascending order)"
    )


class OutputDataSchema(BaseModel):
    result: list


async def main_func(input_data: InputDataSchema) -> OutputDataSchema:
    try:
        client = AsyncMongoClient(input_data.connection_string)
        db = client[input_data.database]

        for key, value in input_data.filter.items():
            if isinstance(value, str):
                value = value.strip()
                if value.startswith("ObjectId("):
                    if value[-1] != ")":
                        raise ValueError(
                            f"""The value for field {key} starts with "ObjectId(": {value}.
Values like this are parsed and passed to MongoDB as ObjectId.
They must be in the following format:
ObjectId(xxxxxxxxxxxxxxxxxxxxxxxx)
The value you provided is missimg the closing bracket ")" at the end"""
                        )
                    else:
                        object_id = value[9:-1]
                        input_data.filter[key] = ObjectId(object_id)

        result = (
            await db[input_data.collection]
            .find(
                filter=input_data.filter,
                projection=input_data.projection,
                limit=input_data.limit,
                skip=input_data.skip,
                sort=input_data.sort,
            )
            .to_list()
        )
        result_json_str = json_util.dumps(
            result, json_options=json_util.RELAXED_JSON_OPTIONS
        )
        result_json = json.loads(result_json_str)
    except Exception as e:
        print(str(e), e)
        raise
    return OutputDataSchema(result=result_json)
