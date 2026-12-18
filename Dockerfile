FROM python:3.13-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN useradd --system --no-create-home api
COPY alembic.ini .
COPY migrations migrations
COPY workout workout
COPY scripts scripts
USER api
CMD ["uvicorn", "workout.main:app", "--host", "0.0.0.0", "--port", "8000"]
