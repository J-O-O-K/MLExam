import requests

from config import MISTRAL_API_KEY, MISTRAL_MODEL, validate_config


MISTRAL_CHAT_URL = "https://api.mistral.ai/v1/chat/completions"


def call_mistral(messages: list[dict[str, str]], temperature: float = 0.1) -> str:
    """
    Sends chat messages to Mistral and returns the assistant text.
    """
    validate_config()

    headers = {
        "Authorization": f"Bearer {MISTRAL_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": MISTRAL_MODEL,
        "messages": messages,
        "temperature": temperature,
    }

    response = requests.post(
        MISTRAL_CHAT_URL,
        headers=headers,
        json=payload,
        timeout=60,
    )

    response.raise_for_status()
    data = response.json()

    return data["choices"][0]["message"]["content"]


if __name__ == "__main__":
    answer = call_mistral(
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant. Answer briefly.",
            },
            {
                "role": "user",
                "content": "Say hello in Danish.",
            },
        ]
    )

    print(answer)