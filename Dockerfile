FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv/chart
RUN python -m pip install --no-cache-dir \
    astronomy-engine==2.1.19 tzdata==2025.2 starlette==0.50.0 uvicorn==0.38.0
COPY --chmod=0444 activations.py birth_sky.py birth_time.py bodygraph.py cycles.py engine.py gene_keys.py human_design.py solar_system.py webapp.py LICENSE ./
COPY --chmod=0444 web/index.html web/graph.js web/style.css web/app.js ./web/
RUN chmod 0555 /srv/chart/web && test -r /srv/chart/web/index.html
USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "webapp:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log", "--no-proxy-headers"]
