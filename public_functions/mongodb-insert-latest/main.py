from bson import ObjectId
from pydantic import BaseModel
from pymongo import AsyncMongoClient


class InputDataSchema(BaseModel):
    connection_string: str
    database: str
    collection: str
    document: dict
    (
        "You can specify values for first-level keys in the following form:\n\n"
        "`ObjectId(xxxxxxxxxxxxxxxxxxxxxxxx)`\n\n"
        "to denote that they have the ObjectId type"
    )


class OutputDataSchema(BaseModel):
    inserted_id: str


async def main_func(input_data: InputDataSchema) -> OutputDataSchema:
    try:
        for key, value in input_data.document.items():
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
                        input_data.document[key] = ObjectId(object_id)

        client = AsyncMongoClient(input_data.connection_string)
        db = client[input_data.database]
        result = await db[input_data.collection].insert_one(
            document=input_data.document
        )
    except Exception as e:
        print(str(e), e)
        raise
    return OutputDataSchema(inserted_id=str(result.inserted_id))
