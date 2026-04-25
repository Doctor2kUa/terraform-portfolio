import os
import sys

# Add the parent directory to sys.path
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(parent_dir)

import asyncio

from schemas import InputDataSchema
from services import zapier__request


async def main():
    s = InputDataSchema(
        # url = "https://mmax.app.zapier.cloud/webhook-test/path",
        url="http://localhost:8000/webhook/path",
        method="post",
        query_params={"a": "a", "b": ["u", "sa"]},
        data={"var1": "value1", "var2": "value2"},
        headers={"head1": "val1", "head2": ["b", "n"]},
        # files=[File(file="c2FkYXNkYXM=", filename="myfile.txt", media_type="application/pasadf")]
        # files=[File(base64_content="c2FkYXNkYXM=", filename="myfile.txt", media_type="application/pasadf")]
    )

    r = await zapier__request(s)
    print(r.model_dump_json(indent=2))


asyncio.run(main())
