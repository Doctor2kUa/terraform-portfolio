from bson import ObjectId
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
    update: dict = {}
    (
        "You can specify values for SECOND-LEVEL keys in the following form:\n\n"
        "`ObjectId(xxxxxxxxxxxxxxxxxxxxxxxx)`\n\n"
        "to denote that they have the ObjectId type"
    )
    upsert: bool = False


class OutputDataSchema(BaseModel):
    matched_count: int


def replace_object_ids(d: dict):
    for key, value in d.items():
        if isinstance(value, str):
            value = value.strip()
            if value.startswith("ObjectId("):
                if value[-1] != ")":
                    raise ValueError(
                        f"""The value for field {key} starts with "ObjectId(": {value}.
Values like this are parsed and passed to MongoDB as ObjectId.
They must be in the following format:
ObjectId(xxxxxxxxxxxxxxxxxxxxxxxx)
The value you provided is missing the closing bracket ")" at the end"""
                    )
                else:
                    object_id = value[9:-1]
                    d[key] = ObjectId(object_id)
    return d


async def main_func(input_data: InputDataSchema) -> OutputDataSchema:
    try:
        replace_object_ids(input_data.filter)

        # For update we want to replace ObjectIds on the second level of the hierarchy
        # That's because the first level normally has update operators as keys and dicts as values
        for key, value in input_data.update.items():
            if isinstance(value, dict):
                replace_object_ids(value)

        client = AsyncMongoClient(input_data.connection_string)
        db = client[input_data.database]
        result = await db[input_data.collection].update_many(
            filter=input_data.filter, update=input_data.update, upsert=input_data.upsert
        )
    except Exception as e:
        print(str(e), e)
        raise
    return OutputDataSchema(matched_count=result.matched_count)
