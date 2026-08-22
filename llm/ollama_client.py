import requests
import json
from config import MODEL_NAME, OLLAMA_URL

def call_ollama(prompt: str, on_token=None) -> str:
    """
    Calls Ollama in streaming mode.
    on_token: optional callback, called with each token string as it arrives.
    Returns full response string when complete.
    """
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": True
    }

    full_response = ""

    with requests.post(OLLAMA_URL, json=payload, stream=True, timeout=60) as r:
        r.raise_for_status()
        for line in r.iter_lines():
            if line:
                chunk = json.loads(line)
                token = chunk.get("response", "")
                full_response += token
                if on_token:
                    on_token(token)  # extension renders this live
                if chunk.get("done", False):
                    break

    return full_response

def call_ollama_with_retry(prompt: str, on_token=None) -> str:
    strict_prompt = (
        prompt
        + "\n\nYour previous answer contained code. "
          "Answer again using prose only, per the hard rules."
    )
    return call_ollama(strict_prompt, on_token=on_token)

def prewarm():
    """
    Fire a throwaway 1-token generation at session start.
    Pays the 5-20s cold-start cost upfront, not during a student's first review.
    §3.3 — call this when student opens a project, not on review click.
    """
    try:
        call_ollama("hi", on_token=None)
    except Exception:
        pass  # silent failure — real queries still work