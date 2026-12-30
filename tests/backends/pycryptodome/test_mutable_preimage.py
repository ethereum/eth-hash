import pytest

from eth_hash import (
    Keccak256,
)
from eth_hash.backends import (
    pycryptodome,
)


@pytest.mark.parametrize("readonly", [False, True])
@pytest.mark.parametrize("initial", [False, True])
def test_copy_after_memoryview_mutation(readonly, initial):
    buffer = bytearray(b"arst" if initial else b"tsra")
    view = memoryview(buffer)
    if readonly:
        view = view.toreadonly()

    keccak = Keccak256(pycryptodome)
    preimage = (
        pycryptodome.CryptodomePreimage(view) if initial else keccak.new(b"arst")
    )
    preimage.update(b"tsra" if initial else view)
    expected = keccak(b"arsttsra")
    buffer[:] = b"xxxx"
    assert preimage.digest() == expected
    assert preimage.copy().digest() == expected

    view.release()
    assert preimage.copy().digest() == expected


@pytest.mark.parametrize("invalid", [3, [1, 2, 3]])
def test_update_rejects_non_buffer_inputs(invalid):
    preimage = pycryptodome.CryptodomePreimage(b"arst")
    with pytest.raises(TypeError):
        preimage.update(invalid)
    assert preimage.copy().digest() == pycryptodome.keccak256(b"arst")


def test_update_rejects_noncontiguous_view():
    preimage = pycryptodome.CryptodomePreimage(b"arst")
    with pytest.raises(BufferError):
        preimage.update(memoryview(b"1234")[::2])
    assert preimage.copy().digest() == pycryptodome.keccak256(b"arst")
