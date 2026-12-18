import subprocess
import sys
import os
from pathlib import Path

import pytest

from gio_hang import add_item, memory_report, merge_lines, parse_line, remove_item


def test_parse_add_casefold_and_limit():
    assert parse_line(" srm0101 x3 ") == ("SRM0101", 3)
    for invalid in ("SRM0101", "SRM x2", "SRM0101 x0", "SRM0101 x51", "SRM-01 x1", "SRM0101 x2.5", ""):
        with pytest.raises(ValueError, match="Dòng sản phẩm sai dạng"):
            parse_line(invalid)
    cart = {"SRM0101": 2}
    assert add_item(cart, "TONER22 x1") == ("TONER22", 1)
    assert add_item(cart, "srm0101 x3") == ("SRM0101", 5)
    assert list(cart) == ["SRM0101", "TONER22"]
    with pytest.raises(ValueError, match="Mỗi sản phẩm tối đa 50 cái: SRM0101"):
        add_item(cart, "SRM0101 x46")
    assert cart["SRM0101"] == 5


def test_remove_and_atomic_merge_with_repeated_skus():
    cart = {"SRM0101": 2, "TONER22": 1}
    assert remove_item(cart, " toner22 ") == 1
    with pytest.raises(ValueError, match="Giỏ không có TONER22"):
        remove_item(cart, "TONER22")
    assert merge_lines(cart, "KEM001 x2; srm0101 x1;KEM001 x3") == 3
    assert cart == {"SRM0101": 3, "KEM001": 5}
    before = dict(cart)
    with pytest.raises(ValueError):
        merge_lines(cart, "MASK01 x1; x")
    assert cart == before
    with pytest.raises(ValueError, match="Mỗi sản phẩm tối đa 50 cái: SRM0101"):
        merge_lines(cart, "SRM0101 x48; TONER22 x1")
    assert cart == before


def test_memory_report_measures_containers():
    rows = memory_report((10, 1000))
    assert [row[0] for row in rows] == [10, 1000]
    assert all(list_bytes > 0 and set_bytes > list_bytes and dict_bytes > list_bytes
               for _, list_bytes, set_bytes, dict_bytes in rows)


def test_many_cart_updates_are_constant_time_by_sku():
    cart = {}
    for index in range(100000):
        add_item(cart, "HS%06d x1" % (index % 20000))
    assert len(cart) == 20000
    assert cart["HS000007"] == 5


def test_cli_rejects_bad_paste_without_mutating_cart():
    keys = "\n".join(
        ["1", "2", "srm0101 x3", "2", "SRM0101 x46", "2", "KEM x2",
         "4", "KEM001 x2; TONER22 x0; x", "4",
         "KEM001 x2;kem001 x3; MASK01 x1", "1", "4", "MAS x1",
         "3", "toner22", "3", "TONER22", "5", "0", "6"]
    ) + "\n"
    result = subprocess.run(
        [sys.executable, "main.py"], input=keys, text=True, encoding="utf-8", capture_output=True,
        cwd=Path(__file__).parent, timeout=30,
        env=dict(os.environ, PYTHONIOENCODING="utf-8"),
    )
    assert result.returncode == 0, result.stderr
    for message in (
        "SRM0101 x2, TONER22 x1", "Giỏ có SRM0101 x5.",
        "Lỗi: Mỗi sản phẩm tối đa 50 cái: SRM0101",
        "Lỗi: Dòng sản phẩm sai dạng: KEM x2",
        "Lỗi: Dòng sản phẩm sai dạng: TONER22 x0",
        "Đã gộp 3 dòng. Giỏ có 4 sản phẩm.",
        "SRM0101 x5, TONER22 x1, KEM001 x5, MASK01 x1",
        "Lỗi: Dòng sản phẩm sai dạng: MAS x1",
        "Đã bỏ 1 sản phẩm.", "Lỗi: Giỏ không có TONER22",
        "n | list (byte) | set (byte) | dict (byte)", "100000 |",
        "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.",
        "Đã lưu giỏ hàng. Tạm biệt!",
    ):
        assert message in result.stdout
