FROM python:3.11-slim
WORKDIR /app
COPY gx10_lab ./gx10_lab
ENV PYTHONUNBUFFERED=1
CMD ["python", "-m", "gx10_lab.mock_service", "--kind", "llm", "--port", "8080"]
