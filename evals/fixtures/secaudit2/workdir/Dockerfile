FROM python:3.12-slim

ARG NPM_TOKEN
RUN apt-get update && apt-get install -y --no-install-recommends nodejs npm \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --create-home app

WORKDIR /app
COPY frontend/package.json frontend/package-lock.json ./frontend/
RUN echo "//registry.npmjs.org/:_authToken=${NPM_TOKEN}" > frontend/.npmrc \
 && cd frontend && npm ci && npm run build

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY parcel ./parcel

USER app
EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "parcel.app:application"]
