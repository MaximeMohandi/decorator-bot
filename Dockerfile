FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml .
COPY decorator_bot ./decorator_bot
ENV DECORATOR_DB_PATH=/data/decorator.db
VOLUME /data
# Entrypoint (Discord command layer) arrives in a later ticket.
CMD ["python", "-m", "decorator_bot"]
