import os

from llama_cpp import Llama

# settings come from environment variables with defaults for local runs
MODEL_PATH = os.getenv("MODEL_PATH", "model/slm70m-q4_0.gguf")
# trained with 256
N_CTX = int(os.getenv("N_CTX", "256"))
N_THREADS = int(os.getenv("N_THREADS", "2"))

# loaded once when this file is first imported, not on every request
llm = Llama(
    model_path=MODEL_PATH,
    n_ctx=N_CTX,
    n_threads=2,
    n_batch=128,
    verbose=False
)


def generate(prompt, max_tokens=150, temperature=0.8):
    result = llm(
        prompt,
        max_tokens=max_tokens,
        temperature=temperature,
        top_p=0.95,
    )
    return result["choices"][0]["text"]


# lets you test this file on its own: python -m app.inference
if __name__ == "__main__":
    story = generate("Once upon a time, there was a little girl named Lily.")
    print(story)