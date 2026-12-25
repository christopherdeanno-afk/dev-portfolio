FROM python:3.11-slim
WORKDIR /workspace/OPS_MANAGER_AGENT
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV OPS_MANAGER_ROOT=/workspace/OPS_MANAGER_AGENT
EXPOSE 8011
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8011"]
