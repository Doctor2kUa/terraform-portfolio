# About
Function - python function that implements any logic. It can take an unlimited number of parameters, returns an unlimited number of parameters. It does NOT take or put variables in context - that is handled by the handler function

# COMPLETE FLOW - how to upload my function to the environment
- Add your function to archive (.zip). MAJOR NOTE: zip should contain only project files! NOT the folder with project files. Also do NOT pass venv or dependencies 
- Go to the environment functions page, ex: `https://core-1-0.gart.technology/dashboard/functions`
- Click `Add using file` - drag and drop your files here. Write name and description (can be optional)
- Wait for 3-5 mins and you can use the function
- Test if it's working by clicking on `Test` btn located in every function on UI   

# Function structure
Mandatory files:
- main.py
- requirements.txt
Optional files:
- requirements.dev.txt
- .gitignore
- .env
- .env.example
- tests/__init__.py
- tests/*.py

# DEVELOPER HOW TO
## How to create function
- Whole function structure is displayed in `/function_example` folder. To recreate this structure copy `function_example` dir. NOTE: if you need to write n run tests, copy `function_wrapper/_system` dir into your new function AND create pytest.ini if required
- Developers create functions in `/develop_funcs` dir
- All available uploaded functions via frontend are located in `/public_functions`
## How to receive file url from executor, not file data in base64
You must add `EXECUTOR_FILE_URL` word to your input data class field description. Example:
```python
class InputDataSchema(BaseModel):
  url: str = Field(..., description="File url. EXECUTOR_FILE_URL")
```  
## Where to write my code
Simple - write all of your code in `main.py` file. If you have modular structure or complex project, stick to your structure, BUT note: you should have all 3 entities either created or imported in `main.py`:
- InputDataSchema
- OutputDataSchema
- main_func
## Where to write my tests
- You should write tests in `tests/*.py`
- You should write your test cases to `tests/__init__.py`. See example in `/function_example/tests/__init__.py`
## How to log
```python
print("info text")
```
## How to run
```shell
PYTHONPATH=. python main.py
```
## Overall Functions structure
- Each function should have a group for easy navigation. The group will be identified by its name, e.g. `file__text_to_doc`, where `file__` is the group.
- Each function should have docstring - it shows description and what function outputs.
- The function you want to be executable, you should name as `main_func`. This is important to call it like that.
- If you want to make changes to function input parameters, you should overwrite `InputDataSchema` class. Output parameters - overwrite `OutputDataSchema`. 
- Each function must have 1 or more tests written in `/tests` dir
- If you need the libraries that will NOT be used in production (ex.: pytest), you should add them to `requirements.dev.txt`

# Credentials
- For readability all credentials should be written in `.env.example` file
- All credentials will be passed via "Data package" to the router in field `input_data`
- If you want to specify credentials structure, you should change `InputDataSchema` class in `app/schemas.py`

## Tests
```shell
PYTHONPATH=. pytest tests -v -s -x -W ignore::DeprecationWarning
```

# Useful notes
- If you use poetry, you should extract dependencies to requirements.txt. Use this command:
```
poetry export --without-hashes --format=requirements.txt > requirements.txt
```

# Redoc
## Generate OpenAPI docs
Firstly collect all required libraries and create `all_requirements.txt` file to install in venv
1. Set up the venv
```shell
python -m venv venv
source venv/bin/activate
```
2. Collect and install all requirements
```shell
python openapi/collect_requirements.py
pip install -r openapi/all_requirements.txt --use-feature=fast-deps
```
3. Generate docs
```shell
python openapi/get_openapi_docs.py
```

## Serve redoc
Use this Flask app to serve OpenAPI docs (don't forget to set absolute files paths)
```python
from flask import Flask, request, jsonify, Response, send_file, render_template
import json

app = Flask(__name__)
OPENAPI_YAML_ABS_PATH = "/home/dmitry/Desktop/core-function-structure/openapi/openapi.yaml"
REDOC_HTML_ABS_PATH = "/home/dmitry/Desktop/core-function-structure/openapi/redoc.html"

# Serve the YAML file
@app.route("/openapi.yaml")
def serve_yaml():
    return send_file(OPENAPI_YAML_ABS_PATH, mimetype="application/yaml")

# Serve the static HTML ReDoc page
@app.route("/docs")
def serve_redoc():
    return send_file(REDOC_HTML_ABS_PATH)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5050, debug=True)
```
Then visit http://localhost:5050/docs

# Test data
### Input 
```
{
  "Records": [
    {
      "messageId": "19dd0b57-b21e-4ac1-bd88-01bbb068cb78",
      "receiptHandle": "MessageReceiptHandle",
      "body": "{\n  \"input_data\": {\n    \"param_1\": \"1\",\n    \"param_2\": 1\n  },\n  \"meta_data\": {\n    \"step_uid\": \"123321123321\"  }\n}",
      "attributes": {
        "ApproximateReceiveCount": "1",
        "SentTimestamp": "1523232000000",
        "SenderId": "123456789012",
        "ApproximateFirstReceiveTimestamp": "1523232000001"
      },
      "messageAttributes": {},
      "md5OfBody": "{{{md5_of_body}}}",
      "eventSource": "aws:sqs",
      "eventSourceARN": "arn:aws:sqs:us-east-1:123456789012:MyQueue",
      "awsRegion": "us-east-1"
    }
  ]
}
```


### with file - NOTE: if passing a file, the dict with storage details MUST be json (str), not dict
```
{
    "Records": [
        {
            "messageId": "19dd0b57-b21e-4ac1-bd88-01bbb068cb78",
            "receiptHandle": "MessageReceiptHandle",
            "body": "{\"input_data\": {\"param_1\": \"{\\\"storage\\\": \\\"s3\\\", \\\"bucket_name\\\": \\\"buslov-test-s3\\\", \\\"object_key\\\": \\\"test\\\"}\", \"param_2\": 1}, \"meta_data\": {\"step_uid\": \"123321123321\"}}",
            "attributes": {
                "ApproximateReceiveCount": "1",
                "SentTimestamp": "1523232000000",
                "SenderId": "123456789012",
                "ApproximateFirstReceiveTimestamp": "1523232000001"
            },
            "messageAttributes": {},
            "md5OfBody": "{{{md5_of_body}}}",
            "eventSource": "aws:sqs",
            "eventSourceARN": "arn:aws:sqs:us-east-1:123456789012:MyQueue",
            "awsRegion": "us-east-1"
        }
    ]
}
```

