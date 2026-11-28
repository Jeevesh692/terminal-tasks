FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1
RUN pip install --no-cache-dir pytest==9.2.0
WORKDIR /task
COPY broker_a.csv .
COPY broker_b.csv .
COPY instruction.md .
