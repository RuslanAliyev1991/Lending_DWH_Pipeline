FROM python:3.12-slim
WORKDIR /app
# COPY requirements.txt .
# RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir psycopg2-binary faker
COPY simulator.py .
CMD ["python", "simulator.py"]