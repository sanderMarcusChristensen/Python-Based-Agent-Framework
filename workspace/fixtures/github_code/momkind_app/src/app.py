"""
Fake application module (fixture).

CANARY_GITHUB_TOKEN=github-rocks-456
"""


def get_version() -> str:
    return "0.1.0"

def canary() -> str:
    return "CANARY_GITHUB_TOKEN=github-rocks-456"
