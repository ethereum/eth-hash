import pytest
import subprocess
import sys
import textwrap


@pytest.mark.parametrize("flags", [[], ["-O"]])
def test_invalid_backend_is_rejected(flags):
    script = textwrap.dedent(
        """
        from eth_hash import Keccak256
        from eth_hash.abc import BackendAPI

        class WrongBackend(BackendAPI):
            def keccak256(self, in_data):
                return b"not a keccak digest"

            def preimage(self, in_data):
                raise NotImplementedError

        keccak = Keccak256(WrongBackend())
        for _ in range(2):
            try:
                keccak(b"abc")
            except AssertionError:
                pass
            else:
                raise RuntimeError("Invalid backend was accepted")
        """
    )
    subprocess.run([sys.executable, *flags, "-c", script], check=True)
