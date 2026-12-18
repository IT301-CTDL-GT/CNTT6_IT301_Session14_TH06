"""Gộp sản phẩm trùng trong giỏ Hasaki và đo kích thước các vùng chứa."""

import re
import sys


_LINE_PATTERN = re.compile(r"([A-Za-z0-9]{4,10})\s+[xX]\s*([0-9]+)")


def parse_line(text):
    """Phân tích một dòng thành (SKU viết hoa, số lượng)."""
    line = text.strip()
    match = _LINE_PATTERN.fullmatch(line)
    if match is None:
        raise ValueError("Dòng sản phẩm sai dạng: " + line)
    quantity = int(match.group(2))
    if not 1 <= quantity <= 50:
        raise ValueError("Dòng sản phẩm sai dạng: " + line)
    return match.group(1).upper(), quantity


def add_item(cart, text):
    """Thêm số lượng; nếu SKU đã có thì cộng mà không đổi thứ tự khóa."""
    sku, quantity = parse_line(text)
    new_quantity = cart.get(sku, 0) + quantity
    if new_quantity > 50:
        raise ValueError("Mỗi sản phẩm tối đa 50 cái: " + sku)
    cart[sku] = new_quantity
    return sku, new_quantity


def remove_item(cart, sku_text):
    """Xóa SKU khỏi giỏ và trả số lượng vừa bỏ."""
    sku = sku_text.strip().upper()
    if sku not in cart:
        raise ValueError("Giỏ không có " + sku)
    return cart.pop(sku)


def merge_lines(cart, pasted):
    """Kiểm tra toàn bộ dữ liệu trước khi cập nhật giỏ."""
    lines = pasted.split(";")
    parsed = [parse_line(line) for line in lines]
    staged = dict(cart)
    for sku, quantity in parsed:
        new_quantity = staged.get(sku, 0) + quantity
        if new_quantity > 50:
            raise ValueError("Mỗi sản phẩm tối đa 50 cái: " + sku)
        staged[sku] = new_quantity
    cart.update(staged)
    return len(parsed)


def memory_report(sizes):
    """Trả kích thước byte của list, set và dict chứa cùng n mã SKU."""
    rows = []
    for size in sizes:
        skus = ["SKU%07d" % index for index in range(size)]
        sku_set = set(skus)
        sku_dict = dict.fromkeys(skus, 1)
        rows.append((size, sys.getsizeof(skus), sys.getsizeof(sku_set), sys.getsizeof(sku_dict)))
    return rows
