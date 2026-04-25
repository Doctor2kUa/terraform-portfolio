import json

import pytest
from main import InputDataSchema, OutputDataSchema, main_func


@pytest.mark.asyncio
async def test_web_request_json():
    input_data = InputDataSchema(
        url="https://jsonplaceholder.typicode.com/todos/1",
        method="get",
        expected_response_type="json",
    )

    result = await main_func(input_data)
    assert isinstance(result, OutputDataSchema)
    assert result.response == {
        "userId": 1,
        "id": 1,
        "title": "delectus aut autem",
        "completed": False,
    }


@pytest.mark.asyncio
async def test_web_request_text():
    input_data = InputDataSchema(
        url="https://jsonplaceholder.typicode.com/todos/1",
        method="get",
        expected_response_type="text",
    )
    result = await main_func(input_data)
    assert json.loads(result.response) == {
        "userId": 1,
        "id": 1,
        "title": "delectus aut autem",
        "completed": False,
    }


@pytest.mark.asyncio
async def test_web_request_status_code():
    input_data = InputDataSchema(
        url="https://jsonplaceholder.typicode.com/todos/1",
        method="get",
        expected_response_type="status_code",
    )
    result = await main_func(input_data)
    assert result.response == 200


@pytest.mark.asyncio
async def test_web_request_headers():
    input_data = InputDataSchema(
        url="https://jsonplaceholder.typicode.com/todos/1",
        method="get",
        expected_response_type="headers",
    )
    result = await main_func(input_data)
    assert "Content-Type" in result.response
    assert result.response["Content-Type"] == "application/json; charset=utf-8"


@pytest.mark.asyncio
async def test_web_request_content():
    input_data = InputDataSchema(
        url="https://jsonplaceholder.typicode.com/todos/1",
        method="get",
        expected_response_type="content",
    )
    result = await main_func(input_data)
    assert json.loads(result.response.decode(encoding="utf-8")) == {
        "userId": 1,
        "id": 1,
        "title": "delectus aut autem",
        "completed": False,
    }
