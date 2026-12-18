"""Menu dòng lệnh giỏ hàng Hasaki."""

from gio_hang import add_item, memory_report, merge_lines, remove_item


SIZES = (1000, 10000, 100000)


def show_menu():
    """In menu chính."""
    print()
    print("===== HASAKI - GIỎ HÀNG =====")
    print("1. Xem giỏ")
    print("2. Thêm sản phẩm")
    print("3. Bỏ sản phẩm")
    print("4. Dán nhiều dòng từ bảng tính")
    print("5. Đo bộ nhớ list, set, dict")
    print("6. Thoát")


def main():
    """Chạy menu cho đến khi người dùng chọn thoát."""
    cart = {"SRM0101": 2, "TONER22": 1}
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()
        if choice == "1":
            print(", ".join(sku + " x" + str(quantity) for sku, quantity in cart.items()))
        elif choice == "2":
            text = input("Sản phẩm: ")
            try:
                sku, quantity = add_item(cart, text)
                print("Giỏ có " + sku + " x" + str(quantity) + ".")
            except ValueError as error:
                print("Lỗi: " + str(error))
        elif choice == "3":
            sku = input("SKU: ")
            try:
                remove_item(cart, sku)
                print("Đã bỏ 1 sản phẩm.")
            except ValueError as error:
                print("Lỗi: " + str(error))
        elif choice == "4":
            pasted = input("Các dòng sản phẩm (dùng dấu ;): ")
            try:
                count = merge_lines(cart, pasted)
                print("Đã gộp " + str(count) + " dòng. Giỏ có " + str(len(cart)) + " sản phẩm.")
            except ValueError as error:
                print("Lỗi: " + str(error))
        elif choice == "5":
            print("n | list (byte) | set (byte) | dict (byte)")
            for size, list_bytes, set_bytes, dict_bytes in memory_report(SIZES):
                print(f"{size} | {list_bytes} | {set_bytes} | {dict_bytes}")
        elif choice == "6":
            print("Đã lưu giỏ hàng. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
