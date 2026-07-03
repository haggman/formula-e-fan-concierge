FROM python:3.12-slim

WORKDIR /app

# Install Python deps first (better layer caching)
COPY frontend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Shared models + the agent packages. In local mode the commentator runs
# IN-PROCESS here (google-adk is installed), so both packages must resolve
# in-container. AGENT_PACKAGE=starter.commentator ships the student's own build.
COPY shared/ ./shared/
COPY solution/ ./solution/
COPY starter/ ./starter/

# The service itself (main.py, commentator_loop.py, agent_client.py, tts, static UI)
COPY frontend/ ./frontend/

ENV PYTHONUNBUFFERED=1 \
    PORT=8080

# Cloud Run sets PORT; uvicorn binds to it
CMD exec uvicorn frontend.main:app --host 0.0.0.0 --port ${PORT}
