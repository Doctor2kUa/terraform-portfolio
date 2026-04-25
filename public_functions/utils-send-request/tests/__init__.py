from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Send request",
        description="Send request to any url",
        args_data={
            "url": "https://jsonplaceholder.typicode.com/users",
            "method": "GET",
            # "headers": {},
            # "params": {},
            # "payload": {},
        },
        returns_data={"was_sent": True},
    )
]
