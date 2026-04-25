import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_addition():
    res = await main_func(InputDataSchema(msg_text="hello", msg_type="human"))
    assert res.model_dump()["chat_history"] == [
        {"message_type": "human", "content": "hello"}
    ]
