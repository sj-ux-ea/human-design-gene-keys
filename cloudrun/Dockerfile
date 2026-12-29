# MCP server for Google Cloud Run. Build from the repository root:
#   docker build -f cloudrun/Dockerfile .
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv/app
COPY cloudrun/requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
# The app does not run as root, so it must own its files to be able to read them.
COPY --chown=10001:10001 serve.py chart_mcp.py activations.py birth_sky.py birth_time.py bodygraph.py cycles.py engine.py gene_keys.py human_design.py solar_system.py widget.html LICENSE ./
USER 10001:10001
CMD ["python", "serve.py"]
