FROM python:3.11-slim

WORKDIR /app

COPY . /app

RUN pip install langgraph asyncpg sqlalchemy aegra

EXPOSE 8000

CMD ["aegra", "dev", "--host", "0.0.0.0", "--no-db-check"]
