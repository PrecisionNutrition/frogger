import pytest
from pathlib import Path
from glassfrog.client import GlassFrogClient


@pytest.fixture
def real_client():
    """Client using real API key for integration tests."""
    key_path = Path.home() / ".config" / "glassfrog" / "api_key.txt"
    if not key_path.exists():
        env_path = Path(__file__).parent.parent / ".env"
        if env_path.exists():
            for line in env_path.read_text().splitlines():
                if line.startswith("GLASSFROG_API_KEY="):
                    key = line.split("=", 1)[1].strip()
                    return GlassFrogClient(api_key=key)
        pytest.skip("No API key available")
    return GlassFrogClient.from_key_file(key_path)
