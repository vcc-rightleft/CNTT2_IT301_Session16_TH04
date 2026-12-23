# Phân tích và thiết kế thứ tự lên máy bay Vietjet

## 1. Input / Output

Mỗi khách có một dòng `[mã vé, nhóm, ghế]`. Cả ba trường đều là chuỗi. Danh sách chờ lưu theo thứ tự check-in. Mỗi lần xem hoặc mời khách, chương trình tính thứ tự ưu tiên trên bản chép.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem thứ tự | Phím `1` | In từng khách từ số 1. Dòng đầu của mẫu là `1. VJ1004 \| Hỗ trợ đặc biệt \| ghế 18B`. | Nếu danh sách rỗng, in `Không còn khách chờ`. Xem nhiều lần vẫn giữ thứ tự check-in gốc. |
| 2. Check-in | Phím `2`, mã vé, nhóm, ghế (ba chuỗi) | Nhập `vj1007`, `thường`, `25d` sẽ lưu `["VJ1007", "Thường", "25D"]` ở cuối và in `Đã check-in VJ1007`. | Vé sai hoặc trùng, nhóm sai, ghế sai hoặc trùng đều bị từ chối. Các thông báo cụ thể nằm ở bảng dưới. |
| 3. Mời k khách | Phím `3`, số khách (chuỗi biểu diễn số nguyên) | Nhập `3` với danh sách mẫu sẽ in `Mời lên máy bay: VJ1004, VJ1002, VJ1006`. Ba khách này được xóa khỏi danh sách chờ. | Với 4 khách chờ, nhập `0`, `5`, `-1`, `1.5`, chữ hoặc chuỗi rỗng sẽ in `Lỗi: Số khách phải từ 1 đến 4`. Khi hết khách, menu in `Không còn khách chờ`. |
| 4. Thoát | Phím `4` | Sau khi thêm một khách và mời ba khách từ danh sách ban đầu, in `Còn 4 khách chờ. Tạm biệt!` rồi kết thúc. | Nếu đã mời hết, in `Còn 0 khách chờ. Tạm biệt!`. |

### Kiểm tra dữ liệu check-in

| Trường hợp | Ví dụ nhập | Thông báo |
|---|---|---|
| Sai tiền tố, thiếu chữ số hoặc có chữ xen vào | `VN1008`, `VJ123`, `VJ12X3` | `Lỗi: Mã vé phải có dạng VJ và 4 chữ số` |
| Mã vé đã có trong danh sách chờ | `vj1002` | `Lỗi: Hành khách đã check-in: VJ1002` |
| Nhóm không thuộc danh sách | `VIP` | `Lỗi: Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường` |
| Hàng ngoài 1–40, chữ ngoài A–F hoặc sai dạng | `0A`, `41A`, `12G`, `A12`, `12` | `Lỗi: Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F` |
| Ghế đã có người, kể cả nhập chữ thường | `31f` | `Lỗi: Ghế 31F đã có người` |

Các trường đều được bỏ khoảng trắng hai đầu. Mã vé và chữ ghế được viết hoa. Tên nhóm được đối chiếu không phân biệt hoa thường rồi lưu theo `GROUPS`. Phần hàng được chuyển thành số nguyên nên `01a` và `1A` cùng chỉ ghế `1A`. Chương trình chỉ thêm khách khi mọi kiểm tra đều thành công.

## 2. Luồng chương trình

1. Gọi `make_passengers()` một lần để lấy 6 khách mẫu. Hiện menu và đọc lựa chọn.
2. Nếu chọn 1, gọi `boarding_order` và đánh số từng dòng từ 1. Nếu chọn 2, đọc đủ mã vé, nhóm và ghế rồi gọi `check_in`.
3. Nếu chọn 3, kiểm tra `1 ≤ k ≤ n`, trong đó `n` là số khách còn chờ. Lấy k mã đầu của bản đã xếp, giữ nguyên thứ tự đó khi in. Tạo một tập hợp chứa các mã đã mời để lọc danh sách gốc bằng phép gán lát cắt. Những khách còn lại vẫn theo thứ tự check-in.
4. Khi không còn khách, lựa chọn 1 và 3 đều trả về menu sau khi thông báo. Vẫn có thể check-in khách mới. Chọn 4 để in số khách còn chờ rồi thoát.
5. Nếu chọn sai, in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.`. Khi hàm nghiệp vụ báo `ValueError`, menu in `Lỗi: ` kèm thông báo. Cả hai trường hợp đều cho nhập lại và giữ nguyên danh sách.

**Đối chiếu kịch bản.** Sau khi thêm VJ1007 và mời ba khách đầu, danh sách chờ theo thứ tự check-in là `[VJ1001, VJ1003, VJ1005, VJ1007]`. Khi chọn xem, thứ tự hiển thị là `[VJ1005, VJ1003, VJ1007, VJ1001]`. Yêu cầu mời 9 khách lúc này bị từ chối vì chỉ còn 4 người.

## 3. Khóa so sánh ba tiêu chí

Dùng bộ ba **`(hạng nhóm, -số hàng, chữ ghế)`**. Python so từ trái sang phải và dừng ở thành phần đầu tiên khác nhau.

| Tiêu chí | Cách biểu diễn | Ví dụ |
|---|---|---|
| Nhóm ưu tiên | Hỗ trợ đặc biệt = 0, SkyBoss = 1, Thường = 2 | Khách Hỗ trợ đặc biệt ghế 18B đứng trước khách Thường ghế 31A vì 0 < 2. |
| Hàng giảm dần | Tách số hàng, chuyển thành số nguyên rồi đổi dấu | Trong nhóm Thường, 31F đứng trước 12C vì −31 < −12. Đổi dấu cho phép dùng cùng một phép so tăng dần. |
| Chữ ghế tăng dần | So chữ in hoa từ A đến F | Cùng nhóm và hàng 31, ghế 31A đứng trước 31F vì A đứng trước F. |

| Mã vé | Nhóm | Ghế | Khóa |
|---|---|---|---|
| VJ1001 | Thường | 12C | `(2, -12, "C")` |
| VJ1002 | SkyBoss | 2A | `(1, -2, "A")` |
| VJ1003 | Thường | 31F | `(2, -31, "F")` |
| VJ1004 | Hỗ trợ đặc biệt | 18B | `(0, -18, "B")` |
| VJ1005 | Thường | 31A | `(2, -31, "A")` |
| VJ1006 | SkyBoss | 1C | `(1, -1, "C")` |

## 4. Insertion sort trên bản chép

### Giải thuật

- **B1.** Chép từng dòng khách bằng `p.copy()` và ghép với khóa vừa tính. Đặt các cặp này vào `entries`. Dữ liệu gốc được giữ nguyên.
- **B2.** Coi khách đầu là đoạn đã xếp. Duyệt `i` từ 1 đến `n − 1`. Với 0 hoặc 1 khách, không cần chèn.
- **B3.** Giữ cặp hiện tại trong `current`, đặt `j = i − 1`.
- **B4.** Khi `j >= 0` và khóa ở `j` lớn hơn khóa đang chèn, dịch cặp ở `j` sang phải một vị trí và giảm `j` đi 1.
- **B5.** Chèn `current` vào `j + 1`. Đoạn từ 0 đến `i` đã đúng thứ tự. Tiếp tục với khách kế tiếp.
- **B6.** Trả list các dòng khách đã xếp, bỏ phần khóa tạm.

### Lưu đồ

```mermaid
flowchart TD
    A(["Bắt đầu"]) --> B["Chép từng khách, tính khóa và đặt i = 1"]
    B --> C{"i < n?"}
    C -->|Không| D(["Trả danh sách khách đã xếp"])
    C -->|Có| E["Giữ cặp hiện tại, đặt j = i − 1"]
    E --> F{"j ≥ 0?"}
    F -->|Có| G{"Khóa ở j lớn hơn khóa đang chèn?"}
    G -->|Có| H["Dịch cặp ở j sang phải và giảm j"]
    H --> F
    G -->|Không| I["Chèn cặp đã giữ vào j + 1"]
    F -->|Không| I
    I --> J["Tăng i lên 1"]
    J --> C
```

### Chạy tay với 6 khách mẫu

Cột cuối ghi toàn bộ mã vé sau từng lượt. Mã in đậm là khách vừa được chèn.

| Lượt | Khách xét | Các khách dịch sang phải theo thứ tự thực hiện | Bản chép sau lượt |
|---|---|---|---|
| Ban đầu | Chưa chèn | Chưa dịch | VJ1001, VJ1002, VJ1003, VJ1004, VJ1005, VJ1006 |
| 1 | VJ1002 | VJ1001 | **VJ1002**, VJ1001, VJ1003, VJ1004, VJ1005, VJ1006 |
| 2 | VJ1003 | VJ1001 | VJ1002, **VJ1003**, VJ1001, VJ1004, VJ1005, VJ1006 |
| 3 | VJ1004 | VJ1001, VJ1003, VJ1002 | **VJ1004**, VJ1002, VJ1003, VJ1001, VJ1005, VJ1006 |
| 4 | VJ1005 | VJ1001, VJ1003 | VJ1004, VJ1002, **VJ1005**, VJ1003, VJ1001, VJ1006 |
| 5 | VJ1006 | VJ1001, VJ1003, VJ1005 | VJ1004, VJ1002, **VJ1006**, VJ1005, VJ1003, VJ1001 |

Ở lượt 4, VJ1005 vượt VJ1003 nhờ chữ ghế A đứng trước F. Ở lượt 5, VJ1006 vượt cả ba khách Thường nhưng vẫn sau VJ1002 vì trong nhóm SkyBoss, hàng 2 được mời trước hàng 1.

Khi danh sách đã xếp, mỗi lượt chỉ cần một lần so khóa, tổng cộng `n − 1` lần với `n ≥ 1`. Nếu chỉ vài khách lệch vị trí, số lần dịch thường ít. Khi xếp ngược hoàn toàn, cần `n(n − 1)/2` lần so khóa. Thời gian tốt nhất là O(n), xấu nhất là O(n²). Bản chép và các khóa dùng O(n) bộ nhớ phụ.
