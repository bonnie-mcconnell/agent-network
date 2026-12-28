"""The language model behind the lead agent. Optional: rules work without it.

Set AI_API_KEY to use it. Never write the key into a file.
"""

import json
import os
import urllib.request

from network.control import log

DEFAULT_URL = "https://api.groq.com/openai/v1"
DEFAULT_MODEL = "openai/gpt-oss-120b"


def model_name():
    if not os.environ.get("AI_API_KEY"):
        return None
    return os.environ.get("AI_MODEL", DEFAULT_MODEL)


def ask(prompt):
    """Return the model's JSON answer, or None so the caller uses its rules."""
    model = model_name()
    if model is None:
        return None
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}]}).encode()
    request = urllib.request.Request(
        os.environ.get("AI_BASE_URL", DEFAULT_URL) + "/chat/completions",
        body,
        {
            "Content-Type": "application/json",
            "User-Agent": "agent-network",
            "Authorization": f"Bearer {os.environ['AI_API_KEY']}",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as reply:
            text = json.load(reply)["choices"][0]["message"]["content"]
        return json.loads(text[text.index("{") : text.rindex("}") + 1])
    except (OSError, KeyError, ValueError, TypeError, IndexError) as error:
        log("fallback", "model", f"not used: {type(error).__name__} {error}"[:150])
        return None
