FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/ HTTP_PROXY= HTTPS_PROXY= http_proxy= https_proxy= NO_PROXY= no_proxy=
WORKDIR /tests
COPY tests/e2e/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY tests/e2e/test_skeleton.py .
CMD ["pytest", "-q"]
