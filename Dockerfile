# build wheels (llama-cpp-python compiles from source)
FROM python:3.12-slim AS builder

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential cmake \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build
# COPY requirements.txt .
# RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt
COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt \
    --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu

# slim runtime image, no compilers
FROM python:3.12-slim

# llama.cpp needs the OpenMP runtime
# RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 \
#     && rm -rf /var/lib/apt/lists/*

# run as a non-root user
RUN useradd --create-home appuser
WORKDIR /code

COPY --from=builder /wheels /wheels
COPY requirements.txt .
RUN pip install --no-cache-dir --no-index --find-links=/wheels -r requirements.txt

COPY app ./app
COPY model ./model

ENV MODEL_PATH=model/slm70m-q4_0.gguf

USER appuser
EXPOSE 8000

# 0.0.0.0 so the app is reachable from outside the container
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
