import asyncio

from schemas import InputDataSchema
from services import zapier__respond


async def main():
    j = {"a": {"b": [1, 2, 3]}, "n": 102}
    s = InputDataSchema(
        integration_url="http://localhost:8000",
        # request_id="a6da9483-5cd0-43a7-8703-4753c295075d",
        request_id="a6da9483-5cd0-43a7-8703-4wddsf753c295075d",
        response_headers={
            "head1": "val1",
            "head2": ["val2", "val3"],
            "Content-Type": "as",
        },
        data=j,
        # file = File(file="SUlPTw==", filename="ccc.pdf", media_type="application/pdf")
    )

    r = await zapier__respond(s)
    print(r)


asyncio.run(main())
