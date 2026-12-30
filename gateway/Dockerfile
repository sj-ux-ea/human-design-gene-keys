FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=10001:10001 app.py .
USER 10001:10001
CMD ["sh","-c","exec uvicorn app:create_app --factory --host 0.0.0.0 --port ${PORT:-8080} --no-access-log --no-proxy-headers"]
