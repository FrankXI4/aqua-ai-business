FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/ HTTP_PROXY= HTTPS_PROXY= http_proxy= https_proxy= NO_PROXY= no_proxy=
WORKDIR /tests
COPY tests/contract/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY tests/contract/test_mock_api.py .
COPY docs/api /docs/api
CMD ["pytest", "-q"]
