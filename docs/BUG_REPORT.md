# BUG_REPORT - Toolshop BUGGY

Một lỗi được tính khi: test **xanh trên PROD**, **đỏ trên BUGGY**, có bằng chứng (ảnh hoặc trace), và nhóm nói được mong đợi gì, thực tế ra sao. Nhiều test đỏ vì cùng một lỗi chỉ tính **1 lỗi**.

**Lượt chạy:** chạy nguyên bộ test, không sửa test, chỉ đổi 3 biến môi trường. Ngày 07/12/2026, Chromium, máy cá nhân.

```powershell
$env:BASE_URL="https://with-bugs.practicesoftwaretesting.com"
$env:API_URL="https://api-with-bugs.practicesoftwaretesting.com"
$env:ROUTE_PREFIX="/#"
pytest -n 4 --tracing retain-on-failure --screenshot only-on-failure --html=report-buggy.html --self-contained-html
```

| Môi trường | Kết quả |
|---|---|
| PROD (`https://www.practicesoftwaretesting.com`) | **39 passed** |
| BUGGY (`https://with-bugs.practicesoftwaretesting.com`) | **15 failed, 23 passed, 1 error** |

Trên CI, job `regression on BUGGY (expected to fail)` chạy cùng bộ test trên Toolshop BUGGY dựng bằng Docker và lưu báo cáo, ảnh, trace trong artifact **`report-buggy`** (tab Actions → lượt chạy → Artifacts).

16 test đỏ/lỗi được phân loại thành **9 lỗi thật** (bảng dưới) và 4 trường hợp **không tính** (cuối file).

| Mã | Chức năng | Tiêu đề | Mức độ | Test phát hiện |
|---|---|---|---|---|
| BUG-001 | Chi tiết sản phẩm | Thêm vào giỏ thành công nhưng thông báo "Oeps, something went wrong." | Trung bình | `test_product_add_to_cart_shows_success_message` |
| BUG-002 | Giỏ hàng | Tiền của dòng hàng hiện `$00.00` | Cao | `test_cart_line_price_equals_unit_price_times_quantity` |
| BUG-003 | Tìm kiếm | Không có kết quả nhưng thiếu câu "There are no products found." | Thấp | `test_search_unknown_keyword_shows_no_results_message` |
| BUG-004 | Đăng nhập | Form trống báo "Invalid email or password" thay vì lỗi bắt buộc từng ô | Trung bình | `test_login_empty_form_shows_required_errors` |
| BUG-005 | Điều hướng | Nhãn sai chính tả: "Contakt", "Serch" | Thấp | `test_header_labels_are_spelled_correctly` |
| BUG-006 | API tìm kiếm | Tìm `wrench` trả về cả cưa, tua vít | Trung bình | `test_search_api_returns_only_matching_names[wrench]` |
| BUG-007 | Bộ lọc giá | Kéo giá tối đa về 20 vẫn hiện sản phẩm $48.41 | Trung bình | `test_price_slider_max_20_shows_only_products_up_to_20` |
| BUG-008 | API đăng ký | Phản hồi đăng ký trả về trường `password` (mật khẩu đã băm) | Cao | `test_register_response_does_not_expose_password` |
| BUG-009 | Liên hệ | Đã chọn Subject vẫn báo "Subject is required", không gửi được form | Cao | `test_contact_attachment_with_content_is_rejected` |

---

## BUG-001 - Thêm vào giỏ thành công nhưng thông báo lỗi

- **Feature:** Chi tiết sản phẩm, nút "Add to cart"
- **Environment:** https://with-bugs.practicesoftwaretesting.com (xanh trên PROD)
- **Steps to reproduce:**
  1. Mở trang chủ, bấm sản phẩm **Combination Pliers**.
  2. Giữ số lượng 1, bấm **Add to cart**.
  3. Nhìn thông báo bật lên ở góc phải trên.
- **Expected:** thông báo `Product added to shopping cart.`
- **Actual:** thông báo đỏ `Oeps, something went wrong.`, trong khi biểu tượng giỏ vẫn tăng lên 1 (hàng đã vào giỏ). Người mua tưởng thất bại và bấm thêm lần nữa.
- **Detected by:** `tests/ui/test_product.py::test_product_add_to_cart_shows_success_message`
- **Evidence:** `docs/screenshots/BUG-001.png`, trace trong artifact `report-buggy`
- **Notes:** test chỉ kiểm "có thông báo hiện ra" (`to_be_visible`) sẽ vẫn xanh vì thông báo lỗi cũng hiện ra. Phải kiểm đúng nội dung (`to_have_text`) mới bắt được.

![BUG-001](screenshots/BUG-001.png)

## BUG-002 - Tiền của dòng hàng hiện $00.00

- **Feature:** Giỏ hàng
- **Environment:** https://with-bugs.practicesoftwaretesting.com (xanh trên PROD)
- **Steps to reproduce:**
  1. Mở **Claw Hammer** (đơn giá `$11.48`).
  2. Đặt số lượng **2**, bấm **Add to cart**.
  3. Bấm biểu tượng giỏ hàng.
- **Expected:** cột Total của dòng là `$22.96` (11.48 x 2).
- **Actual:** dòng hiện `$00.00`, còn tổng giỏ ở dưới lại là `$22.96`. Output của test: `unit 11.48, lines [0.0]`.
- **Detected by:** `tests/ui/test_cart.py::test_cart_line_price_equals_unit_price_times_quantity`
- **Evidence:** `docs/screenshots/BUG-002.png`, trace trong artifact `report-buggy`
- **Notes:** 2 kịch bản BDD `tests/bdd/test_shopping_bdd.py` (Combination Pliers x2: `unit 14.15, lines [0.0]`; Claw Hammer x3: `unit 11.48, lines [0.0]`) đỏ cùng lý do. Tính 1 lỗi. Test chỉ kiểm tổng giỏ `> 0` sẽ bỏ sót lỗi này.

![BUG-002](screenshots/BUG-002.png)

## BUG-003 - Tìm không ra nhưng thiếu câu thông báo

- **Feature:** Tìm kiếm sản phẩm
- **Environment:** https://with-bugs.practicesoftwaretesting.com (xanh trên PROD)
- **Steps to reproduce:**
  1. Mở trang chủ.
  2. Gõ `zzz-no-such-tool` vào ô tìm kiếm, bấm nút tìm.
  3. Nhìn vùng danh sách sản phẩm.
- **Expected:** vùng danh sách hiện câu `There are no products found.`
- **Actual:** vùng danh sách trống trơn, không có câu thông báo nào (Playwright báo `element(s) not found` cho `data-test="no-results"`).
- **Detected by:** `tests/ui/test_search.py::test_search_unknown_keyword_shows_no_results_message`
- **Evidence:** `docs/screenshots/BUG-003.png`, trace trong artifact `report-buggy`
- **Notes:** `tests/ui/test_network.py::test_home_with_empty_product_list_shows_no_results` (giả lập API trả danh sách rỗng) đỏ cùng lý do. Tính 1 lỗi.

![BUG-003](screenshots/BUG-003.png)

## BUG-004 - Form đăng nhập trống báo sai lỗi

- **Feature:** Đăng nhập
- **Environment:** https://with-bugs.practicesoftwaretesting.com (xanh trên PROD)
- **Steps to reproduce:**
  1. Bấm **Sign in**.
  2. Để trống cả Email và Password.
  3. Bấm **Login**.
- **Expected:** dưới ô Email hiện `Email is required`, dưới ô Password hiện `Password is required`.
- **Actual:** chỉ hiện một khung lỗi chung `Invalid email or password`; hai ô không có thông báo bắt buộc.
- **Detected by:** `tests/ui/test_auth.py::test_login_empty_form_shows_required_errors`
- **Evidence:** `docs/screenshots/BUG-004.png`, trace trong artifact `report-buggy`
- **Notes:** không có test khác đỏ vì lỗi này.

![BUG-004](screenshots/BUG-004.png)

## BUG-005 - Nhãn menu và nút tìm kiếm sai chính tả

- **Feature:** Điều hướng (thanh menu, nút tìm kiếm)
- **Environment:** https://with-bugs.practicesoftwaretesting.com (xanh trên PROD)
- **Steps to reproduce:**
  1. Mở trang chủ (tiếng Anh, mặc định).
  2. Đọc chữ của link liên hệ trên menu và chữ trên nút tìm kiếm.
- **Expected:** `Contact` và `Search`.
- **Actual:** `Contakt` và `Serch`. Output của test: `Actual value: Contakt`.
- **Detected by:** `tests/ui/test_navigation.py::test_header_labels_are_spelled_correctly`
- **Evidence:** `docs/screenshots/BUG-005.png`, trace trong artifact `report-buggy`
- **Notes:** hai nhãn sai trong cùng một test, tính 1 lỗi.

![BUG-005](screenshots/BUG-005.png)

## BUG-006 - API tìm kiếm trả sản phẩm không khớp từ khoá

- **Feature:** API `GET /products/search`
- **Environment:** https://api-with-bugs.practicesoftwaretesting.com (xanh trên PROD)
- **Steps to reproduce:**
  1. Mở https://api-with-bugs.practicesoftwaretesting.com/products/search?q=wrench
  2. Đọc trường `name` của từng phần tử trong `data`.
- **Expected:** mọi tên đều chứa `wrench` (như PROD: https://api.practicesoftwaretesting.com/products/search?q=wrench).
- **Actual:** trả về `['Adjustable Wrench', 'Angled Spanner', 'Phillips Screwdriver', 'Circular Saw']`: 3 trong 4 sản phẩm không phải cờ lê.
- **Detected by:** `tests/api/test_products_api.py::test_search_api_returns_only_matching_names[wrench]`
- **Evidence:** `docs/screenshots/BUG-006.png` (đoạn lỗi trong `report-buggy.html`; test API không có ảnh trang)
- **Notes:** 3 từ khoá khác trong `data/search_keywords.json` (pliers, hammer, saw) vẫn xanh.

![BUG-006](screenshots/BUG-006.png)

## BUG-007 - Lọc giá tối đa 20 vẫn hiện sản phẩm $48.41

- **Feature:** Bộ lọc giá (thanh trượt Price Range)
- **Environment:** https://with-bugs.practicesoftwaretesting.com (xanh trên PROD)
- **Steps to reproduce:**
  1. Mở trang chủ.
  2. Bấm vào nút tròn bên phải của thanh **Price Range**, nhấn phím **Page Down** 4 lần (100 → 20). Chờ danh sách tải lại.
  3. Đọc giá các sản phẩm.
- **Expected:** mọi giá đều `<= $20`.
- **Actual:** thanh trượt ghi `1 - 20` nhưng danh sách vẫn có **Bolt Cutters $48.41**. Output: `[14.15, 12.01, 48.41, 14.24, 9.17, 13.41, ...]`.
- **Detected by:** `tests/ui/test_filter.py::test_price_slider_max_20_shows_only_products_up_to_20`
- **Evidence:** `docs/screenshots/BUG-007.png`, trace trong artifact `report-buggy`
- **Notes:** test chờ danh sách khớp đúng phản hồi API cuối cùng rồi mới so giá, nên không phải đọc nhầm danh sách cũ.

![BUG-007](screenshots/BUG-007.png)

## BUG-008 - API đăng ký trả về mật khẩu đã băm

- **Feature:** API `POST /users/register` (bảo mật)
- **Environment:** https://api-with-bugs.practicesoftwaretesting.com (xanh trên PROD)
- **Steps to reproduce:**
  1. Gửi `POST /users/register` với một email mới và mật khẩu mạnh (đủ các trường bắt buộc).
  2. Đọc JSON phản hồi (mã 201).
- **Expected:** phản hồi **không** có khoá `password` (PROD không trả).
- **Actual:** phản hồi có `"password": "d0d1da9f85cc...b7f"` (chuỗi băm). Lộ dữ liệu nhạy cảm cho bất kỳ ai đọc phản hồi.
- **Detected by:** `tests/api/test_users_api.py::test_register_response_does_not_expose_password`
- **Evidence:** `docs/screenshots/BUG-008.png` (đoạn lỗi trong `report-buggy.html`)
- **Notes:** không có test khác đỏ vì lỗi này.

![BUG-008](screenshots/BUG-008.png)

## BUG-009 - Đã chọn Subject vẫn báo "Subject is required"

- **Feature:** Form liên hệ (Contact)
- **Environment:** https://with-bugs.practicesoftwaretesting.com (xanh trên PROD)
- **Steps to reproduce:**
  1. Bấm **Contakt** trên menu.
  2. Điền First name `QA`, Last name `Bot`, Email `qa@example.com`, chọn Subject **Webmaster**, Message dài hơn 50 ký tự.
  3. Bấm **Send**.
- **Expected:** form không báo lỗi ở ô Subject (PROD chấp nhận Subject đã chọn).
- **Actual:** ô Subject vẫn hiển thị **Webmaster** nhưng bên dưới báo `Subject is required`; không gửi được form. Thử thêm "Customer service" và "Return": cùng kết quả. Output của test: `Actual value: ['Subject is required']`.
- **Detected by:** `tests/ui/test_contact_account.py::test_contact_attachment_with_content_is_rejected`
- **Evidence:** `docs/screenshots/BUG-009.png`, trace trong artifact `report-buggy`
- **Notes:** test này đính kèm tệp có nội dung và mong đợi **đúng một** lỗi `File should be empty.`. Vì kiểm "đúng danh sách lỗi" (`to_have_text([...])`) chứ không chỉ "có chứa", nên bắt được lỗi Subject. Ảnh BUG-009 chụp lại bằng tay, không đính kèm tệp, để chứng minh lỗi Subject không phụ thuộc tệp.

![BUG-009](screenshots/BUG-009.png)

---

## Không tính (đã phân loại)

| Test đỏ | Cột | Vì sao không tính |
|---|---|---|
| `tests/api/test_carts_api.py::test_cart_add_product_quantity_two_is_stored` (ERROR, 404 ở fixture `new_cart`) | Khác môi trường | BUGGY không có API `POST /carts` (`{"message":"Resource not found"}`). Đề mục 2 đã nêu |
| `tests/ui/test_contact_account.py::test_account_logged_in_user_sees_own_name` | Khác môi trường | BUGGY lưu token ở sessionStorage; `storage_state` chỉ lưu cookie và localStorage, nên mở trang tài khoản thì bị đưa về Login |
| `tests/ui/test_cart.py::test_cart_continue_shopping_returns_to_product_list` | Khác phiên bản | Giỏ hàng BUGGY không có nút "Continue Shopping" (chỉ có "Proceed to checkout"). Đây là khác giao diện giữa hai phiên bản, không phải hệ thống làm sai |
| `tests/api/test_users_api.py::test_register_leaked_password_is_rejected` (201 thay vì 422) | Khác phiên bản | Bản BUGGY dùng API đăng ký cũ (địa chỉ dạng phẳng); quy tắc chặn mật khẩu từng bị lộ có thể chưa có ở bản này. Nhóm không chắc đây là lỗi hay chưa có tính năng, nên không tính |
| Bất kỳ test nào đỏ với `Page.goto: Timeout` | Site chậm | Chạy lại thì xanh. Lượt chạy ngày 07/12 không gặp |

Test giữ xanh trên BUGGY dù có kiểm kỹ, ví dụ `test_catalogue_next_page_shows_other_products`: phân trang BUGGY vẫn chạy đúng, chỉ nút "Next" thiếu `data-test`. Page object dùng `get_by_test_id(...).or_(CSS)` nên test không đỏ oan.
