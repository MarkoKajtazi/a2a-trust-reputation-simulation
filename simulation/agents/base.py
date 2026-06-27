import hashlib
import secrets
from dataclasses import dataclass, field


def generate_did() -> str:
    key = secrets.token_hex(16)
    digest = hashlib.sha256(key.encode()).hexdigest()[:24]
    return f"did:sim:{digest}"


@dataclass
class AgentCard:
    did: str
    capabilities: list[str]
    public_key: str = field(default_factory=lambda: secrets.token_hex(32))
    stake: float = 0.0
    registered_at: int = 0