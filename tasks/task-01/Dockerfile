FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1
RUN pip install --no-cache-dir pytest==9.2.0
WORKDIR /task
COPY prices.csv .
COPY instruction.md .