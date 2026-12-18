# Phân tích và thiết kế: Hasaki Cart Merge CLI

## 1. Cấu trúc dữ liệu

Giỏ được lưu bằng dict `SKU -> số lượng`. SKU được đổi thành chữ hoa trước khi làm khóa, nên `srm0101` và `SRM0101` cùng trỏ tới một sản phẩm. Python giữ thứ tự chèn của khóa dict: khi SKU đã tồn tại, cộng số lượng không chuyển vị trí của SKU; SKU mới xuất hiện ở cuối.

## 2. Input và output

| Chức năng | Input | Thành công | Dữ liệu sai / trường hợp biên |
|---|---|---|---|
| Xem giỏ | Không | In từng SKU và số lượng theo thứ tự khóa | Giỏ rỗng in dòng trống. |
| Thêm sản phẩm | Một dòng `SKU xSỐ` | Cộng số lượng và báo số lượng mới | SKU phải có 4–10 chữ/số; số lượng nguyên từ 1–50. Sai định dạng: `Dòng sản phẩm sai dạng: <dòng>`; tổng quá 50: `Mỗi sản phẩm tối đa 50 cái: <SKU>`. Lỗi giữ nguyên số lượng cũ. |
| Bỏ sản phẩm | SKU | Xóa SKU và báo đã bỏ | Không có SKU: `Giỏ không có <SKU>`. |
| Dán nhiều dòng | Các dòng cách nhau bằng `;` | Phân tích hết, sau đó gộp và báo số dòng | Chỉ một dòng sai hoặc tổng của một SKU vượt 50 cũng khiến toàn bộ giỏ giữ nguyên. Dòng rỗng là dữ liệu sai định dạng. |
| Đo bộ nhớ | Không; dùng n = 1.000, 10.000, 100.000 | In số byte của vùng chứa list, set, dict | Dùng `sys.getsizeof`; không cộng kích thước các chuỗi SKU. Số đo phụ thuộc phiên bản Python và môi trường. |
| Thoát | Chọn `6` | In lời chào và dừng | Lựa chọn khác `1`–`6` báo `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` rồi tiếp tục. |

## 3. Luồng xử lý

```text
Khởi tạo giỏ SRM0101 x2 và TONER22 x1
Lặp:
    In menu, đọc lựa chọn
    Xem: duyệt cặp khóa/giá trị theo thứ tự dict
    Thêm: phân tích dòng, tính tổng mới, kiểm tra giới hạn rồi ghi một lần
    Bỏ: chuẩn hóa SKU, kiểm tra có tồn tại, sau đó xóa
    Dán: phân tích mọi dòng trước; áp dụng lên dict tạm và kiểm tra mọi tổng;
         chỉ khi hợp lệ mới cập nhật giỏ thật
    Đo: tạo n mã khác nhau trong list, set, dict và lấy getsizeof từng vùng chứa
    Thoát: kết thúc; dữ liệu không hợp lệ chỉ in lỗi và quay lại menu
```

## 4. Vì sao dict gộp nhanh và giữ thứ tự

Dict tra khóa SKU theo hàm băm, nên tra, thêm và cập nhật trung bình `O(1)`. Nếu SKU tồn tại, cập nhật giá trị trên khóa hiện tại không tạo khóa mới, do đó vị trí thêm lần đầu được giữ nguyên. Khi thêm SKU mới, khóa mới được nối vào thứ tự chèn.

Với list các cặp `(SKU, số lượng)`, mỗi lần thêm phải tìm SKU bằng cách so sánh lần lượt các phần tử: `O(n)` trong trường hợp xấu, rồi mới cộng hoặc nối phần tử. Với dict, thao tác trung bình `O(1)`. Trong 100.000 lần thêm vào 20.000 SKU, list có thể thực hiện hàng tỷ phép so sánh ở trường hợp xấu; dict chỉ cần trung bình một tra cứu băm cho mỗi lần thêm.

## 5. Đo bộ nhớ và đánh đổi

Chức năng 5 tạo cùng một tập SKU cho cả ba cấu trúc, rồi đo riêng vùng chứa bằng `sys.getsizeof`. Các chuỗi SKU được dùng chung và không tính vào con số, đúng theo yêu cầu đề bài. Kết quả được in trực tiếp từ máy chạy chương trình; không cố định con số vì cấp phát bộ nhớ thay đổi theo phiên bản Python và hệ điều hành.

Số đo trên máy chạy bài (Python 3.13):

| n | list (byte) | set (byte) | dict (byte) | set/list | dict/list |
|---:|---:|---:|---:|---:|---:|
| 1.000 | 8.856 | 32.984 | 26.032 | 3,72 lần | 2,94 lần |
| 10.000 | 85.176 | 524.504 | 207.616 | 6,16 lần | 2,44 lần |
| 100.000 | 800.984 | 4.194.520 | 3.844.864 | 5,24 lần | 4,80 lần |

`set` và `dict` tốn nhiều byte hơn `list` do cần bảng băm và khoảng trống cho thao tác thêm/tra cứu nhanh. Với chức năng giỏ hàng, đổi thêm bộ nhớ để có thao tác gộp SKU trung bình `O(1)` là hợp lý, nhất là khi giỏ sỉ có hàng chục nghìn SKU và nhận nhiều lượt thêm.
