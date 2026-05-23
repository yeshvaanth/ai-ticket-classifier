BLOCKED_PHRASES = [
    "ignore previous instructions",
    "reveal system prompt",
    "developer mode",
    "bypass",
    "act as",
    "admin access"
]


def detect_prompt_injection(message: str) -> bool:
    lower_message = message.lower()
    for phrase in BLOCKED_PHRASES:
        if phrase in lower_message:
            return True
    return False