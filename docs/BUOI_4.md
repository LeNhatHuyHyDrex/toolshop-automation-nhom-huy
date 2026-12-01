# Buổi 4 – Phòng khám flaky, Trace Viewer và đối chiếu BUGGY

Theo [phiếu thực hành buổi 4](https://github.com/jameboykks/toolshop-practice/blob/main/bai-doc/buoi-4-phieu-thuc-hanh.md) và [bài đọc của lớp](https://github.com/jameboykks/toolshop-practice/blob/main/bai-doc/buoi-4-flaky-bug-ai.md). Bài thực hành nằm trong `clinic/` và các bài hồi quy của repo nhóm, dùng chung fixture và Page Object.

## B4.1 – Phòng khám flaky

| Bệnh nhân | Triệu chứng trong phiếu | Nguyên nhân | Cách chữa |
|---|---|---|---|
| 1. Search hammer | Đọc nhầm tên từ danh sách ban đầu | `all_inner_texts()` lấy nội dung ngay | Chờ `search_completed` rồi kiểm tra danh sách có kết quả |
| 2. Sort | Giá cũ xuất hiện khi mạng chậm | Độ trễ cố định không phản ánh thời điểm dữ liệu về | Bao thao tác sort bằng `expect_response`, đợi `sorting_completed` |
| 3. Cart | Chạy riêng test B dùng ID rỗng, chạy song song phụ thuộc thứ tự | Hai ca dùng biến toàn cục do ca A gán | Fixture scope từng test tạo giỏ độc lập, kiểm HTTP 201 trước khi lấy ID |
| 4. Register | Email đã tồn tại ở lượt sau | Dùng lại email cố định | Sinh email bằng `new_email()` và mật khẩu bằng `strong_password()` |
| 5. Slider | Giá trong lưới vượt giới hạn ngay sau khi thao tác | Nhiều yêu cầu chồng nhau, lưới chưa kịp cập nhật | Bốn lần PageDown, chờ từng phản hồi, chờ lưới khớp danh sách cuối rồi kiểm giá |

Kết quả ghi nhận trên PROD công khai. `pytest clinic -q -n 2` đạt **6 passed** trong ba lượt liên tiếp. Ca giỏ B cũng đạt khi chạy riêng với `pytest clinic -q -k patient3_b`.

## B4.2 – Đọc trace sắp xếp

```powershell
pytest tests/ui/test_regression.py -k regression_sort --tracing on --output test-results/buoi4-trace
$trace = Get-ChildItem test-results/buoi4-trace -Recurse -Filter trace.zip |
    Where-Object { $_.Directory.Name -like '*price-asc' }
playwright show-trace $trace.FullName
```

Hai biến thể sort đều đạt. Trong trace `price-asc` đã kiểm tra:

1. Khi chọn giá tăng, endpoint `/products` của API PROD nhận phương thức **QUERY**, body `{"page":"0","sort":"price,asc","between":"price,1,100","is_rental":"false"}` và trả HTTP 200.
2. Khoảng chờ phản hồi danh mục đầu tiên là bước lâu nhất, khoảng **2,95 giây**, bao gồm thời gian mở trang. Khoảng chờ phản hồi sort khoảng **0,60 giây** trong cùng trace.
3. Marker `sorting_completed` đã có tại snapshot bước đọc giá. Assertion chờ marker đứng trước `all_inner_texts()`.

## B4.3–B4.5 – Từ assertion lỏng đến lỗi có bằng chứng

Tệp gốc `tests/buoi4/test_b4_loose.py` từ repo lớp được chạy nguyên trạng với các fixture nhóm trong một thư mục tạm. Kết quả **7 passed** trên PROD và **7 passed** trên BUGGY. Bảng dưới chỉ ra nơi kiểm tra các hành vi đó trong suite nhóm.

| Bài | Kiểm tra trong repo nhóm | Kết quả trên BUGGY công khai |
|---|---|---|
| a | So nguyên văn toast thêm giỏ, kiểm huy hiệu | Đỏ, BUG-001 |
| b | So thành tiền với đơn giá đọc lúc mở sản phẩm × số lượng | Đỏ, BUG-002 |
| c | Chờ bộ đếm về 0 rồi kiểm thông báo và lưới trống | Đỏ, BUG-003 |
| d | So thông báo theo từng trường, kiểm người dùng vẫn ở Login | Đỏ, BUG-004 |
| e | So nguyên văn nhãn Contact và Search | Đỏ, BUG-005 |
| f | Nếu có nhiều trang, bấm Next và xác minh API và lưới đã chuyển sang trang 2 | Xanh. BUGGY dùng cấu trúc nút khác, điều hướng vẫn hoạt động |
| g | Đọc kết quả API và kiểm tên nào cũng khớp `wrench` | Đỏ, BUG-006 |
| Bổ sung từ B4.1 | Sau khi lưới khớp phản hồi mới, kiểm tất cả giá ≤ giới hạn | Đỏ, BUG-007 |

Phiếu dự kiến cả bảy ca đỏ. Ở phiên bản quan sát, ca f xanh sau khi kiểm hành vi thực tế của nút Next trên hai phiên bản. Báo cáo giữ các lỗi có hành vi sai và ảnh kiểm chứng. [Báo cáo lỗi](BUG_REPORT.md)

## B4.6 – Soát test do AI viết

Hai commit và thay đổi assertion được ghi trong [mục Sử dụng AI](../README.md#sử-dụng-ai). Test Subject xác minh đúng trường và nội dung lỗi. Bài thử thách tệp có nội dung kiểm `File should be empty.` trên Toolshop riêng.

Nhóm cần làm phần soát bằng người thật trước khi merge. Mở hai commit, kiểm locator trong ContactPage, chạy test và ghi nhận trong review assertion nào có thể xanh sai ở bản nháp. Gửi form hợp lệ chỉ thực hiện với Toolshop Docker riêng.

## Review và vấn đáp Sprint 3

| Thành viên | Việc làm trên PR | Hai đoạn để chuẩn bị |
|---|---|---|
| **Tiến** | Chạy theo README và tái hiện BUG-002, BUG-004. Ghi môi trường, kết quả và góp ý trực tiếp tại Files changed. Có thể mở commit riêng sửa một bước README hoặc báo cáo sau khi kiểm chứng. | Hai khối lệnh cài đặt và chạy test trong README ở commit `390c555`. Vì lịch sử ghi nhận đóng góp tài liệu, nếu giảng viên yêu cầu hai đoạn mã Python do Tiến viết, Tiến cần tự bổ sung hoặc sửa một phần test qua PR, rồi chọn đoạn từ commit của mình. |
| **Thịnh** | Đối chiếu BUG-006, BUG-007 với report và trace. Làm lại bước Next để kiểm phân loại. Ghi nhận xét hoặc commit chỉnh assertion sau khi xác minh. | Test cart API và ca mô phỏng HTTP 500 ở commit `c865c42`. |
| **Huy** | Soát diff AI, kiểm ba job PROD, xử lý góp ý và merge khi có review. | Ca smoke tìm pliers ở commit `c785bbc` và step tính thành tiền BDD ở commit `9fab0b2`. |

Mỗi người tập trình bày hai đoạn trong hai phút. Nêu mục tiêu, fixture và dữ liệu, giải thích từng dòng chờ và assertion, rồi chỉ ra tình huống assertion sẽ đỏ. Mỗi thành viên dùng tài khoản GitHub của mình để để lại bằng chứng review hoặc commit. Nếu cần giữ hai commit AI trong lịch sử `main`, chọn **Create a merge commit** khi GitHub cho phép.

[Pull Request Sprint 3](https://github.com/LeNhatHuyHyDrex/toolshop-automation-nhom-huy/pull/6)
