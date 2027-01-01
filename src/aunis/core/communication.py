"""Nanonis communication."""
from __future__ import annotations
import socket
import nanonis_spm
from .exceptions import ConnectionError

class NanonisConnection:
    """Own the socket and ``nanonis_spm.Nanonis`` instance."""
    def __init__(self, host: str = "127.0.0.1", port: int = 6501):
        self.host = host
        self.port = int(port)
        self._socket = None
        self._nanonis = None

    @property
    def connected(self) -> bool:
        return self._nanonis is not None

    @property
    def device(self):
        if self._nanonis is None:
            raise ConnectionError("Aunis is not connected to Nanonis")
        return self._nanonis

    def connect(self, host: str | None = None, port: int | None = None) -> None:
        if host is not None: self.host = host
        if port is not None: self.port = int(port)
        self.disconnect()
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((self.host, self.port))
            self._socket = sock
            self._nanonis = nanonis_spm.Nanonis(sock)
        except Exception as exc:
            try: sock.close()
            except Exception: pass
            raise ConnectionError(f"Could not connect to {self.host}:{self.port}") from exc

    def disconnect(self) -> None:
        if self._nanonis is not None:
            try: self._nanonis.close()
            finally:
                self._nanonis = None
                self._socket = None


__all__ = ['NanonisConnection']
