from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse


def parse_host(url: str) -> str:
    return urlparse(url).hostname or ""


urls = ["https://python.org", "https://example.com"]
with ThreadPoolExecutor(max_workers=2) as pool:
    hosts = list(pool.map(parse_host, urls))
assert hosts == ["python.org", "example.com"]
# Demonstrates task submission; CPU-bound Python work may not speed up with threads.
