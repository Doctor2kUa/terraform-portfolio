from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Make JSON GET Request and Validate JSON Response",
        description="Perform an HTTP GET request to a sample API and receive a dictionary response as JSON.",
        args_data={
            "url": "https://jsonplaceholder.typicode.com/todos/1",
            "method": "get",
            "expected_response_type": "json",
        },
        returns_data={
            "response": {
                "userId": 1,
                "id": 1,
                "title": "delectus aut autem",
                "completed": False,
            }
        },
    ),
    FunctionTestCasesDataSchema(
        title="Make GET Request and Validate Raw Text Response",
        description="Request an API endpoint and check that the raw text response matches the correct JSON string.",
        args_data={
            "url": "https://jsonplaceholder.typicode.com/todos/1",
            "method": "get",
            "expected_response_type": "text",
        },
        returns_data={},
    ),
    FunctionTestCasesDataSchema(
        title="Make GET Request and Check Status Code",
        description="Perform a GET request and ensure the returned HTTP status code is 200.",
        args_data={
            "url": "https://jsonplaceholder.typicode.com/todos/1",
            "method": "get",
            "expected_response_type": "status_code",
        },
        returns_data={"response": 200},
    ),
    FunctionTestCasesDataSchema(
        title="GET Request Returns Headers Including Content-Type",
        description="Request the endpoint and verify that the response headers include 'Content-Type: application/json; charset=utf-8'.",
        args_data={
            "url": "https://jsonplaceholder.typicode.com/todos/1",
            "method": "get",
            "expected_response_type": "headers",
        },
        returns_data={},
    ),
    FunctionTestCasesDataSchema(
        title="GET Request Returns Response Content as Bytes",
        description="Request the endpoint, receive raw content in bytes and decode/verify the correct JSON is returned.",
        args_data={
            "url": "https://jsonplaceholder.typicode.com/todos/1",
            "method": "get",
            "expected_response_type": "content",
        },
        returns_data={},
    ),
]
