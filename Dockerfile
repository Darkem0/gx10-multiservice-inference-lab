FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml ./
COPY gx10_lab ./gx10_lab
COPY fixtures ./fixtures
RUN pip install --no-cache-dir .
ENV PYTHONUNBUFFERED=1
EXPOSE 8080
CMD ["python", "-m", "gx10_lab", "service", "--kind", "orchestrator", "--port", "8080"]
