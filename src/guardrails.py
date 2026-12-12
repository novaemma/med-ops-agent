import re


class SecurityGuardrailError(Exception):
    """Raised when input violates safety or prompt-injection policies."""
    pass


BLOCKED_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"system\s+prompt",
    r"bypass\s+safety",
    r"vergiss\s+alle\s+vorherigen\s+anweisungen",
]


def validate_and_sanitize_input(raw_text: str) -> str:
    """
    1. Blocks basic prompt injection attempts.
    2. Masks patient surnames (DSGVO / GDPR PII protection) before LLM processing.
    """
    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, raw_text, re.IGNORECASE):
            raise SecurityGuardrailError(
                f"Blocked potential prompt injection matching pattern: {pattern}"
            )

    # Mask "Patient <Name>" or "Fr./Hr. <Name>" with [REDACTED_NAME]
    sanitized = re.sub(
        r"\b(Patient|Patientin|Herr|Hr\.|Frau|Fr\.)\s+[A-ZÄÖÜ][a-zäöüß]+",
        r"\1 [REDACTED_NAME]",
        raw_text,
    )
    return sanitized
