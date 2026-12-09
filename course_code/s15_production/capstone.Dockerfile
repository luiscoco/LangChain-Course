# The capstone image. Build it from course_code, so the shop pages are in:
#   cd course_code
#   docker build -f s15_production/capstone.Dockerfile -t lumen-helpdesk .
#   docker run -p 8000:8000 -e ANTHROPIC_API_KEY
#     -e OLLAMA_HOST=http://host.docker.internal:11434 lumen-helpdesk

FROM python:3.12-slim

WORKDIR /app
COPY s15_production/requirements-capstone.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY data/lumen/*.txt data/lumen/
COPY s15_production/p244_requirements.py s15_production/p245_rag_tools.py \
     s15_production/p246_helpdesk_agent.py s15_production/p247_capstone_api.py \
     s15_production/

RUN useradd --create-home app
USER app
WORKDIR /app/s15_production

EXPOSE 8000
CMD ["uvicorn", "p247_capstone_api:app", "--host", "0.0.0.0", "--port", "8000"]
