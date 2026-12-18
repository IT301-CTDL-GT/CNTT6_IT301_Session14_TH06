"""Chạy bộ kiểm tra pytest cho bài giỏ hàng."""

import sys
from pathlib import Path

import pytest


if __name__ == "__main__":
    test_file = Path(__file__).with_name("test_gio_hang.py")
    sys.exit(pytest.main(["-q", str(test_file)]))
