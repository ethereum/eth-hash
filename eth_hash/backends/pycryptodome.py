from typing import (
    cast,
)

from Crypto.Hash import (
    keccak,
)

from eth_hash.abc import (
    BackendAPI,
    PreImageAPI,
)


def _snapshot(prehash: bytes | bytearray | memoryview) -> bytes:
    # A read-only view may still refer to a mutable underlying buffer.
    if isinstance(prehash, memoryview) and not prehash.c_contiguous:
        raise BufferError("memoryview: underlying buffer is not C-contiguous")
    return bytes(prehash) if isinstance(prehash, (bytearray, memoryview)) else prehash


class CryptodomePreimage(PreImageAPI):
    def __init__(self, prehash: bytes | bytearray | memoryview) -> None:
        data = _snapshot(prehash)
        self._hash = keccak.new(data=data, digest_bits=256, update_after_digest=True)
        # pycryptodome doesn't expose a `copy` mechanism for it's hash objects
        # so we keep a record of all of the parts for when/if we need to copy
        # them.
        self._parts = [data]

    def update(self, prehash: bytes | bytearray | memoryview) -> None:
        data = _snapshot(prehash)
        self._hash.update(data)
        self._parts.append(data)

    def digest(self) -> bytes:
        return cast(bytes, self._hash.digest())

    def copy(self) -> "CryptodomePreimage":
        return CryptodomePreimage(b"".join(self._parts))


class CryptodomeBackend(BackendAPI):
    def keccak256(self, prehash: bytearray | bytes) -> bytes:
        hasher = keccak.new(data=prehash, digest_bits=256)
        return cast(bytes, hasher.digest())

    def preimage(self, prehash: bytearray | bytes) -> PreImageAPI:
        return CryptodomePreimage(prehash)


backend = CryptodomeBackend()
keccak256 = backend.keccak256
preimage = backend.preimage
