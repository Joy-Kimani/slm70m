# TinyStories 70M API

A small FastAPI service that serves a 70M-parameter English language model, trained from scratch on TinyStories and run on CPU with llama.cpp (GGUF). It continues a short story prompt and is packaged as a single Docker image.

**Live demo:** https://slm70m.onrender.com/docs

Hosted on Render's free tier, which spins the service down after 15 minutes of inactivity. The first request after a quiet period can take around a minute while it wakes up and loads the model, and generation is slow on the free 0.1 CPU. Once the service is warm, requests are faster.

## Endpoints

| Method | Path        | Description                          |
| ------ | ----------- | ------------------------------------ |
| GET    | `/`         | Service info                         |
| GET    | `/health`   | Health check                         |
| POST   | `/generate` | Continue a story from a short prompt |

Interactive docs are served at `/docs`.

### Example

```
curl -X POST http://127.0.0.1:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Once upon a time, there was a little girl named Lily.", "max_tokens": 100}'
```

Response:

```
{"generated_text": "..."}
```

The response contains only the continuation, not the prompt.

### Limits

- `prompt`: 1 to 300 characters
- `max_tokens`: 1 to 150 (default 150)
- The model was trained with a 256-token context, so the prompt and the generated text share that window. A prompt that does not fit returns a 400.
- Requests are handled one at a time (the model is protected by a lock).

## Model

- Architecture: GPT-style, nanoGPT-derived, about 70M parameters
- Training data: TinyStories
- Training: 5000 steps on a Colab T4, final validation loss 1.3922
- Format: GGUF, exported with llama.cpp. The image ships the `q4_0` version.

### Quantization comparison

Perplexity measured with `llama-perplexity` on 1000 TinyStories validation stories (256-token chunks). Speed measured with `llama-bench` (4 threads, 512-token prompt processing, 128-token generation) in an x86_64 Debian VM under QEMU/KVM (2 GB RAM, 4 cores). These are VM results, not Raspberry Pi results.

| Version | File size | Perplexity | Prompt (tokens/s) | Generation (tokens/s) | Peak RAM |
| ------- | --------- | ---------- | ----------------- | --------------------- | -------- |
| f16     | 140.1 MB  | 3.5561     | 223.9             | 48.6                  | 193 MB   |
| q8_0    | 74.7 MB   | 3.5565     | 246.5             | 81.2                  | 132 MB   |
| q4_0    | 45.0 MB   | 3.5853     | 270.6             | 109.0                 | 136 MB   |

`q8_0` is essentially lossless against f16 at about half the size, so it is the default.[i later went with `q4_0` better for uploading to github]

## Run locally

With Docker:

```
docker build -t slm70m .
docker run --rm -p 8000:8000 slm70m
```

Then open http://127.0.0.1:8000/docs.

Without Docker, from the project root with a virtual environment active:

```
pip install -r requirements.txt
uvicorn app.main:app --port 8000
```

`llama-cpp-python` compiles from source on install, so the first install takes a few minutes and needs a C/C++ compiler and cmake.

## Configuration

| Variable     | Default                  | Meaning                                              |
| ------------ | ------------------------ | ---------------------------------------------------- |
| `MODEL_PATH` | `model/slm70m-q8_0.gguf` | Path to the GGUF file                                |
| `N_CTX`      | `256`                    | Context length (do not exceed the trained 256)       |
| `N_THREADS`  | `1`                      | CPU threads used for inference                       |
| `PORT`       | `8000`                   | Port the server listens on inside the container      |

## Project structure

```
.
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI routes and request validation
│   └── inference.py     # loads the GGUF once, exposes generate()
├── model/
│   └── slm70m-q8_0.gguf
├── requirements.txt
├── Dockerfile           # multi-stage build
├── .dockerignore
└── README.md
```

## Stack

FastAPI, Uvicorn, llama-cpp-python, Docker (multi-stage build).
