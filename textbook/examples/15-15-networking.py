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


# Local-only transport demonstrations. These functions do not run on import.
import asyncio
import socket
import struct
import threading


def recv_exactly(sock: socket.socket, size: int) -> bytes:
    """Read exactly size bytes from a TCP stream or raise EOFError."""
    if size < 0:
        raise ValueError("size must be non-negative")
    data = bytearray()
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            raise EOFError("peer closed before the frame was complete")
        data.extend(chunk)
    return bytes(data)


def send_frame(sock: socket.socket, payload: bytes) -> None:
    """Send a four-byte network-order length followed by payload bytes."""
    if len(payload) > 1_000_000:
        raise ValueError("frame is too large")
    sock.sendall(struct.pack("!I", len(payload)) + payload)


def receive_frame(sock: socket.socket, max_size: int = 1_000_000) -> bytes:
    """Receive and validate one length-prefixed frame."""
    (size,) = struct.unpack("!I", recv_exactly(sock, 4))
    if size > max_size:
        raise ValueError("frame is too large")
    return recv_exactly(sock, size)


def local_tcp_round_trip(message: bytes = b"hello") -> bytes:
    """Exercise TCP framing against a loopback-only ephemeral server."""
    received: list[bytes] = []
    errors: list[BaseException] = []

    def serve(listener: socket.socket) -> None:
        try:
            connection, _address = listener.accept()
            with connection:
                connection.settimeout(2.0)
                received.append(receive_frame(connection))
                send_frame(connection, received[-1].upper())
        except BaseException as exc:
            errors.append(exc)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        listener.settimeout(2.0)
        worker = threading.Thread(target=serve, args=(listener,), daemon=True)
        worker.start()

        with socket.create_connection(listener.getsockname(), timeout=2.0) as client:
            client.settimeout(2.0)
            send_frame(client, message)
            response = receive_frame(client)

        worker.join(timeout=2.0)
        if worker.is_alive():
            raise TimeoutError("local server did not finish")
        if errors:
            raise RuntimeError("local server failed") from errors[0]
        if not received:
            raise RuntimeError("local server received no frame")
        return response


async def local_async_round_trip(message: bytes = b"hello") -> bytes:
    """Exercise asyncio streams using a loopback-only ephemeral server."""

    async def handle(
        reader: asyncio.StreamReader,
        writer: asyncio.StreamWriter,
    ) -> None:
        try:
            header = await reader.readexactly(4)
            (size,) = struct.unpack("!I", header)
            if size > 1_000_000:
                raise ValueError("frame is too large")
            payload = await reader.readexactly(size)
            writer.write(struct.pack("!I", len(payload)) + payload.upper())
            await writer.drain()
        finally:
            writer.close()
            await writer.wait_closed()

    server = await asyncio.start_server(handle, "127.0.0.1", 0)
    try:
        address = server.sockets[0].getsockname()
        reader, writer = await asyncio.open_connection(*address)
        try:
            writer.write(struct.pack("!I", len(message)) + message)
            await writer.drain()
            (response_size,) = struct.unpack("!I", await reader.readexactly(4))
            if response_size > 1_000_000:
                raise ValueError("response frame is too large")
            return await reader.readexactly(response_size)
        finally:
            writer.close()
            await writer.wait_closed()
    finally:
        server.close()
        await server.wait_closed()


if __name__ == "__main__":
    print(local_tcp_round_trip())
    print(asyncio.run(local_async_round_trip()))
