# Báo cáo lỗi Toolshop BUGGY

Đối chiếu Chromium trên PROD và BUGGY ngày 01/12/2026 (giờ Việt Nam). Các bước dưới đây dùng [BUGGY công khai](https://with-bugs.practicesoftwaretesting.com/#/), giao diện tiếng Anh và phiên trình duyệt mới. Các lệnh chạy lại nằm trong [README](../README.md#chạy-prod-và-buggy).

GitHub Actions lưu báo cáo và trace trong artifact `report-buggy`. [Lượt CI dùng để lấy bằng chứng API](https://github.com/LeNhatHuyHyDrex/toolshop-automation-nhom-huy/actions/runs/46686270356). Ảnh UI chụp trên bản BUGGY công khai. Artifact được giữ 7 ngày.

Lượt chạy công khai liên quan đến commit `df3dae9`. PROD có **36 passed, 2 skipped**. BUGGY có **21 passed, 14 failed, 2 skipped, 1 error**. Hai ca đính kèm được dành cho Docker riêng. Bảng dưới tính theo lỗi độc lập.

| Mã | Chức năng | Hiện tượng | Mức độ |
|---|---|---|---|
| BUG-001 | Thêm giỏ | Thêm thành công nhưng toast báo lỗi | Trung bình |
| BUG-002 | Giá trong giỏ | Thành tiền của dòng hàng bằng $0.00 | Cao |
| BUG-003 | Tìm kiếm trống | Thiếu thông báo trạng thái rỗng trong lưới | Thấp |
| BUG-004 | Đăng nhập | Gửi form trống hiện lỗi thông tin đăng nhập thay cho lỗi bắt buộc | Trung bình |
| BUG-005 | Nhãn giao diện | Nhãn Contact và Search sai chính tả | Thấp |
| BUG-006 | API tìm kiếm | Tìm `wrench` trả về cả cưa và tua vít | Trung bình |
| BUG-007 | Bộ lọc giá | Chọn tối đa $20 vẫn thấy sản phẩm $48.41 | Trung bình |

## BUG-001 – Thêm vào giỏ thành công nhưng toast báo lỗi

1. Mở **Claw Hammer** từ trang chủ với giỏ trống.
2. Nhập số lượng **3**, bấm **Add to cart** và quan sát thông báo ngay sau khi bấm.
3. Kiểm tra huy hiệu giỏ.

- **Mong đợi:** `Product added to shopping cart.` và huy hiệu **3**.
- **Thực tế:** `Oeps, something went wrong.` dù huy hiệu lên **3**. Người mua có thể bấm thêm lần nữa vì tưởng thao tác thất bại.
- **Test:** `tests/ui/test_smoke.py::test_smoke_add_claw_hammer_quantity_three_updates_cart_badge`.
- **Bằng chứng:** [Ảnh BUG-001](screenshots/BUG-001.png). Xem trace của test smoke trong `report-buggy`.

## BUG-002 – Thành tiền dòng hàng hiển thị $0.00

1. Mở **Claw Hammer**, ghi đơn giá **$11.48** trên BUGGY.
2. Thêm **2** chiếc rồi mở giỏ hàng.
3. So sánh cột **Total** của dòng hàng với đơn giá × số lượng.

- **Mong đợi:** Dòng có số lượng **2** và thành tiền **$22.96**. Tổng giỏ một dòng cũng là **$22.96**.
- **Thực tế:** Dòng có số lượng **2**, đơn giá **$11.48**, thành tiền **$0.00**, trong khi tổng cuối bảng là **$22.96**.
- **Test:** `tests/ui/test_regression.py::test_cart_line_price_equals_unit_price_times_quantity`.
- **Bằng chứng:** [Ảnh BUG-002](screenshots/BUG-002.png). Hai dữ liệu BDD trong `tests/bdd/test_cart_bdd.py` cùng phát hiện sai thành tiền và được tính chung.

## BUG-003 – Lưới trống thiếu thông báo khi không tìm thấy sản phẩm

1. Trên trang chủ, nhập `zzz-no-such-tool` vào ô tìm kiếm.
2. Bấm nút tìm kiếm và đợi bộ đếm hiện **0**.
3. Quan sát vùng hiển thị danh sách.

- **Mong đợi:** Bộ đếm báo 0, vùng danh sách hiện `There are no products found.` như trên PROD.
- **Thực tế:** Dòng `0 products found for 'zzz-no-such-tool'` có xuất hiện, vùng danh sách để trống và thiếu thông báo trên. Đây là tiêu chí trạng thái rỗng B4.4c.
- **Test:** `tests/ui/test_regression.py::test_search_unknown_keyword_shows_no_results_message`.
- **Bằng chứng:** [Ảnh BUG-003](screenshots/BUG-003.png). `tests/ui/test_network.py::test_home_with_empty_product_list_shows_no_results` cũng phát hiện trạng thái rỗng bị thiếu với dữ liệu giả lập. Hai ca tính chung.

## BUG-004 – Form đăng nhập trống hiện sai thông báo

1. Bấm **Sign in** để mở trang Login.
2. Giữ cả email và mật khẩu trống.
3. Bấm **Login** và đọc lỗi dưới form.

- **Mong đợi:** Ở lại Login, hiện `Email is required` và `Password is required` cạnh trường tương ứng.
- **Thực tế:** Ở lại Login, hiện một lỗi chung `Invalid email or password`. Hai trường thiếu thông báo bắt buộc.
- **Test:** `tests/ui/test_regression.py::test_login_empty_form_shows_required_errors`.
- **Bằng chứng:** [Ảnh BUG-004](screenshots/BUG-004.png). Xem trace của test tương ứng trong `report-buggy`.

## BUG-005 – Nhãn Contact và Search sai chính tả

1. Mở trang chủ, giữ ngôn ngữ mặc định tiếng Anh.
2. Đọc tên liên kết liên hệ trên thanh điều hướng và nhãn nút cạnh ô tìm kiếm.

- **Mong đợi:** `Contact` và `Search`.
- **Thực tế:** `Contakt` và `Serch`. Test dừng ở nhãn Contact. Ảnh hiển thị cả hai nhãn.
- **Test:** `tests/ui/test_regression.py::test_home_has_contact_and_search_labels`.
- **Bằng chứng:** [Ảnh BUG-005](screenshots/BUG-005.png). Hai nhãn được tính chung theo bài B4.4e.

## BUG-006 – API trả sản phẩm không khớp tên tìm kiếm

1. Mở phản hồi API của BUGGY với từ khóa `wrench`.
2. Trong JSON, xem trường `name` của từng phần tử `data`.
3. So với phản hồi PROD cho cùng từ khóa.

- **Mong đợi:** HTTP 200 và có sản phẩm với tên chứa `wrench` theo hợp đồng kiểm thử B4.4g.
- **Thực tế:** HTTP 200, trả `Adjustable Wrench`, `Angled Spanner`, `Phillips Screwdriver`, `Circular Saw`. Ba tên sau không chứa `wrench`.
- **Test:** `tests/api/test_products_api.py::test_search_api_returns_only_matching_names[wrench]`.
- **Bằng chứng:** [Ảnh trích dòng assertion từ report-buggy.html](screenshots/BUG-006.png). Ca API chạy qua APIRequestContext nên không có ảnh giao diện từ pytest-playwright.
- **Đối chiếu trực tiếp:** [Phản hồi BUGGY](https://api-with-bugs.practicesoftwaretesting.com/products/search?q=wrench) · [Phản hồi PROD](https://api.practicesoftwaretesting.com/products/search?q=wrench)

## BUG-007 – Lọc tối đa $20 vẫn hiện sản phẩm đắt hơn

1. Mở trang chủ. Tập trung vào đầu kéo bên phải của **Price Range**.
2. Bấm **Page Down** bốn lần để hạ giới hạn từ **100** xuống **20**. Đợi danh sách cập nhật sau từng lần.
3. Đọc giá **Bolt Cutters** trong danh sách.

- **Mong đợi:** Tất cả giá được hiển thị không vượt quá **$20**.
- **Thực tế:** Đầu kéo hiển thị **20** và phản hồi danh mục đã cập nhật, nhưng **Bolt Cutters** vẫn xuất hiện với giá **$48.41**.
- **Test:** `tests/ui/test_regression.py::test_filter_by_price_slider_adjusts_range`.
- **Bằng chứng:** [Ảnh BUG-007](screenshots/BUG-007.png). Trace cho thấy Playwright chờ từng phản hồi và chờ lưới khớp danh sách trả về trước khi so giá.

## Không tính vào bảy mục trên

| Ca kiểm thử hoặc chênh lệch | Quan sát và phân loại |
|---|---|
| `test_catalog_has_next_page_when_more_products_exist` | Bản BUGGY dùng một liên kết Next khác cấu trúc DOM. Sau khi thêm locator tương thích, bản công khai tải được trang 2. Không tính lỗi chỉ vì thiếu `data-test`. |
| `test_cart_add_product_quantity_two_is_stored` | API BUGGY trả 404 với POST /carts. Tài liệu lớp xếp khác biệt endpoint này vào nhóm khác phiên bản. |
| `test_account_page_logged_in_shows_user_profile` | Bản BUGGY về màn hình Login khi mở Account với storage state dùng lại. Cần đánh giá cách lưu phiên của bản cũ trước khi quy lỗi. |
| `test_regression_cart_continue_shopping_returns_to_home` | Chưa xác minh hành vi và locator tương đương giữa hai phiên bản. Mới quan sát thấy locator timeout. |
| `test_contact_attachment_empty_file_submits_successfully` | Job Docker BUGGY dừng ở lỗi Subject, chưa đi đến bước xác minh tệp. Ca gửi form chỉ thực hiện trên Toolshop riêng. |
| `test_register_leaked_password_is_rejected`, `test_register_response_does_not_expose_password` | Hai kiểm tra hợp đồng API hiện có đỏ trên BUGGY. Báo cáo này chỉ tính các ca đã chọn có bước tái hiện nghiệp vụ và ảnh đi kèm. |
| Số sản phẩm, ID, giá seed, hash routes và dạng dữ liệu địa chỉ | Hai bản có khác biệt dữ liệu và cấu trúc. Các phép kiểm tra nghiệp vụ lấy giá hoặc metadata từ chính môi trường đang chạy. |
