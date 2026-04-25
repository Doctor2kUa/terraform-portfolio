Command to compile dependencies for the layer:
```
docker run --rm \
  -v $(pwd):/var/task \
  --entrypoint sh \
  public.ecr.aws/lambda/python:3.11 \
  -c "pip install --upgrade pip && pip install -r /var/task/requirements.txt -t /var/task/python/ --no-cache-dir --only-binary :all:"
```
