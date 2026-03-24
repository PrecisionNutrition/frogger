import os

import pytest
from pathlib import Path
from glassfrog.client import GlassFrogClient


@pytest.fixture
def real_client():
    """Client using real API key for integration tests.

    Reads from ~/.config/glassfrog/api_key.txt or GLASSFROG_API_KEY env var.
    """
    key_path = Path.home() / ".config" / "glassfrog" / "api_key.txt"
    if key_path.exists():
        return GlassFrogClient.from_key_file(key_path)
    env_key = os.environ.get("GLASSFROG_API_KEY")
    if env_key:
        return GlassFrogClient(api_key=env_key)
    pytest.skip("No API key available (set ~/.config/glassfrog/api_key.txt or GLASSFROG_API_KEY)")
