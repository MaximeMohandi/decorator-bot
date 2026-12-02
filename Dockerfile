FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml .
COPY decorator_bot ./decorator_bot
RUN pip install --no-cache-dir .
ENV DECORATOR_DB_PATH=/data/decorator.db
VOLUME /data
CMD ["python", "-m", "decorator_bot"]
