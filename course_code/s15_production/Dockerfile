# Prompt #239 - A Dockerfile for the agent API
# Build: docker build -t lumen-api course_code\s15_production
# Run:   docker run -p 8000:8000 -e ANTHROPIC_API_KEY lumen-api

FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY lumen_app.py p237_sse.py ./

RUN useradd --create-home app
USER app

EXPOSE 8000
CMD ["uvicorn", "p237_sse:app", "--host", "0.0.0.0", "--port", "8000"]
