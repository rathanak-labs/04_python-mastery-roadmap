from typing import cast
from urllib.request import Request, urlopen


def fetch_text(url: str, timeout: float = 5.0) -> str:
    request = Request(url, headers={"User-Agent": "python-learning-example/1.0"})
    with urlopen(request, timeout=timeout) as response:
        if response.status != 200:
            raise RuntimeError(f"unexpected status: {response.status}")
        payload = cast(bytes, response.read(100_000))
        return payload.decode("utf-8")


# Run manually with a trusted URL; network access is intentionally not performed in tests.
