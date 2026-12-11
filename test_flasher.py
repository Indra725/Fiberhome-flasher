import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from flasher import inspect_firmware
import pytest

def test_reject_small(tmp_path):
    p = tmp_path / "fw.bin"; p.write_bytes(b"x" * 10)
    with pytest.raises(ValueError):
        inspect_firmware(str(p))

def test_accept_and_hash(tmp_path):
    p = tmp_path / "fw.bin"; p.write_bytes(b"\x00" * 200_000)
    info = inspect_firmware(str(p))
    assert info.size == 200_000 and len(info.sha256) == 64
