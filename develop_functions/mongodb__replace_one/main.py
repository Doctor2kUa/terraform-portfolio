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
    replacement: dict = {}
    (
        "You can specify values for first-level keys in the following form:\n\n"
        "`ObjectId(xxxxxxxxxxxxxxxxxxxxxxxx)`\n\n"
        "to denote that they have the ObjectId type"
    )
    upsert: bool = False


class OutputDataSchema(BaseModel):
    modified_count: int
    upserted_id: str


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
        replace_object_ids(input_data.replacement)

        client = AsyncMongoClient(input_data.connection_string)
        db = client[input_data.database]
        result = await db[input_data.collection].replace_one(
            filter=input_data.filter,
            replacement=input_data.replacement,
            upsert=input_data.upsert,
        )
    except Exception as e:
        print(str(e), e)
        raise
    return OutputDataSchema(
        modified_count=result.modified_count, upserted_id=str(result.upserted_id)
    )
