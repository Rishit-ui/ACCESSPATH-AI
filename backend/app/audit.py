SENSITIVE_KEYS = {"password", "password_hash", "token", "access_token", "authorization", "jwt", "secret"}


def redact_metadata(metadata: dict | None) -> dict:
    return {key: "[REDACTED]" if key.lower() in SENSITIVE_KEYS else value for key, value in (metadata or {}).items()}
