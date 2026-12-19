from eth_hash.backends.pycryptodome import (
    backend,
)


def test_cryptodome_preimage_copy_unaffected_by_bytearray_mutation():
    buf = bytearray(b"hello")
    preimage = backend.preimage(buf)
    expected = preimage.digest()

    # Mutating the caller-owned bytearray after hashing must not corrupt copy()
    buf[:] = b"world"
    assert preimage.copy().digest() == expected

    chunk = bytearray(b"12345")
    preimage.update(chunk)
    expected_after_update = preimage.digest()
    chunk[:] = b"99999"
    assert preimage.copy().digest() == expected_after_update
