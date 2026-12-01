# Toolshop Automation - nhóm Huy

[![CI main](https://github.com/LeNhatHuyHyDrex/toolshop-automation-nhom-huy/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/LeNhatHuyHyDrex/toolshop-automation-nhom-huy/actions/workflows/ci.yml)

Bộ kiểm thử Toolshop bằng Python, pytest và Playwright. Suite dùng Page Object Model, kiểm thử giao diện, API, mô phỏng lỗi mạng và BDD cho giỏ hàng.

## Thành viên và phân công

| Họ và tên | MSV | GitHub | Phần đã làm trước Sprint 3 | Việc review được đề xuất |
|---|---|---|---|---|
| Lê Nhật Huy (trưởng nhóm) | 23IT102 | `LeNhatHuyHyDrex` | Framework, smoke, BDD giỏ hàng, CI và trace | Điều phối Sprint 3, đối chiếu kết quả, soát diff AI và merge |
| Nguyễn Thị Thùy Tiến | 23IT273 | `Tien-01012005` | README, hướng dẫn cài và quy tắc nhóm | Soát README, tái hiện giỏ hàng và đăng nhập bằng tay |
| Trần Kim Thịnh | 23IT264 | `TranKimThinh` | Regression UI, API và kiểm thử mạng | Kiểm tra assertion, đối chiếu artifact và tái hiện tìm kiếm |

Phần đã làm dựa trên lịch sử commit và PR. Review Sprint 3 sẽ được ghi nhận qua nhận xét, commit và trạng thái review trên PR.

## Cài đặt trên Windows PowerShell

```powershell
git clone https://github.com/LeNhatHuyHyDrex/toolshop-automation-nhom-huy.git
cd toolshop-automation-nhom-huy
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m playwright install chromium
Copy-Item .env.example .env
```

Nếu Python 3.12 được cài qua uv, có thể thay các lệnh tạo môi trường ảo và kích hoạt bằng `uv venv --python 3.12` rồi chạy `\.venv\Scripts\Activate.ps1`. Cấu hình trong terminal ưu tiên hơn `.env`.

## Chạy PROD và BUGGY

**PROD** trong terminal thứ nhất.

```powershell
$env:BASE_URL = 'https://www.practicesoftwaretesting.com'
$env:API_URL = 'https://api.practicesoftwaretesting.com'
$env:ROUTE_PREFIX = ''
pytest --browser chromium -n 2 --tracing retain-on-failure --screenshot only-on-failure --output test-results/prod --html=report-prod.html --self-contained-html
```

**BUGGY** trong terminal thứ hai, sau khi kích hoạt cùng môi trường ảo.

```powershell
$env:BASE_URL = 'https://with-bugs.practicesoftwaretesting.com'
$env:API_URL = 'https://api-with-bugs.practicesoftwaretesting.com'
$env:ROUTE_PREFIX = '/#'
pytest --browser chromium -n 2 --tracing retain-on-failure --screenshot only-on-failure --output test-results/buggy --html=report-buggy.html --self-contained-html
```

Chờ một lượt hoàn tất trước khi bắt đầu lượt kế tiếp. Test gửi form liên hệ thật chỉ chạy trên Toolshop riêng qua địa chỉ loopback. Để chạy đầy đủ bằng Docker như CI, dùng `bash toolshop/start.sh` với `SPRINT=sprint5` hoặc `SPRINT=sprint5-with-bugs`, rồi đặt `BASE_URL=http://localhost:4200`, `API_URL=http://localhost:8091` và `ROUTE_PREFIX` tương ứng.

```powershell
pytest -m smoke
pytest -m regression
pytest tests/api -v
pytest tests/bdd -v
pytest clinic -q -n 2
```

## Bảng test case

| ID | Chức năng | Mô tả và bước kiểm thử | Dữ liệu | Kết quả mong đợi |
|---|---|---|---|---|
| SM-01 | Tìm kiếm | Mở trang chủ, nhập từ khóa, bấm Search | `pliers` | Có kết quả, tên đều chứa từ khóa |
| SM-02 | Thêm giỏ | Mở sản phẩm, nhập số lượng, bấm Add to cart | Claw Hammer ×3 | Toast báo thêm thành công, huy hiệu giỏ là 3 |
| SM-03 | Đăng nhập sai | Điền thông tin của email chưa đăng ký và bấm Login | Email sinh riêng cho lượt test | Hiện lỗi thông tin đăng nhập sai, vẫn ở Login |
| SM-04 | Liên hệ trống | Mở Contact, gửi form trống | Form rỗng | Hiện lỗi thiếu Subject và Message |
| UI-01 | Phân trang | Đọc metadata, mở danh mục, bấm Next khi có nhiều trang | Trang 1 và 2 | API trả trang 2, lưới hiện đúng danh sách trang đó |
| UI-02 | Nhãn điều khiển | Mở trang chủ, đọc link liên hệ và nút tìm kiếm | Tiếng Anh mặc định | Nhãn lần lượt là Contact và Search |
| UI-03 | Sắp xếp giá | Chọn giá tăng rồi giảm trong hai lượt test | `price,asc`, `price,desc` | Danh sách giá trên trang đầu theo hướng đã chọn |
| UI-04 | Không có kết quả | Tìm từ khóa không khớp, đọc thông báo và lưới | `zzz-no-such-tool` | Có 0 kết quả, thông báo trống đúng và lưới không có sản phẩm |
| UI-05 | Lọc danh mục | Chọn checkbox danh mục, đọc tên sản phẩm | Hammer | Có kết quả, tên các sản phẩm đều chứa hammer |
| UI-06 | Lọc giá | Hạ giới hạn bằng 4 lần PageDown, chờ từng phản hồi | Giới hạn mới đọc từ slider | Lưới khớp phản hồi và mọi giá nằm trong giới hạn |
| UI-07 | Chi tiết | Chọn sản phẩm từ trang chủ và đọc tiêu đề, giá | Claw Hammer | Tên đúng, đơn giá dương |
| UI-08 | Thành tiền | Đọc đơn giá, thêm hai món, mở giỏ | Claw Hammer ×2 | Đúng số lượng, thành tiền và tổng bằng đơn giá ×2 |
| UI-09 | Tiếp tục mua | Thêm sản phẩm, mở giỏ, bấm Continue Shopping | Claw Hammer ×1 | Lưới trang chủ hiển thị |
| UI-10 | Login trống | Mở Login, để trống rồi gửi | Email và mật khẩu rỗng | Giữ trang Login, mỗi trường báo lỗi bắt buộc riêng |
| UI-11 | Tài khoản | Đăng nhập bằng fixture, dùng storage state mở Account | QA Bot | Tiêu đề My account và menu tên QA Bot |
| UI-12 | Tệp đính kèm | Điền Contact, đính kèm tệp rỗng và gửi trên Toolshop riêng | Tệp .txt 0 byte | Hiện thông báo gửi thành công |
| UI-13 | Footer | Bấm liên kết GitHub | Trang chủ | GitHub mở trong tab mới |
| UI-14 | Subject trống | Mở Contact, gửi form với Subject trống | Form mới | Đúng trường Subject hiện `Subject is required` |
| UI-15 | Tệp có nội dung | Điền form hợp lệ trên Toolshop riêng, chọn tệp có nội dung và bấm gửi | Tệp .txt có nội dung | Trường đính kèm hiện `File should be empty.` |
| NET-01 | Chặn ảnh | Chặn yêu cầu tải ảnh, mở danh mục | Các đuôi ảnh phổ biến | Ảnh bị chặn và danh mục vẫn có tên sản phẩm |
| NET-02 | Danh mục rỗng | Giả lập API danh mục trả trang rỗng rồi mở Home | HTTP 200, `data: []` | Có thông báo không tìm thấy, lưới rỗng |
| NET-03 | Lỗi máy chủ | Giả lập API lỗi và mở Home | HTTP 500 | Không có card, ô tìm kiếm vẫn nhập được |
| API-01 | Health | Gọi GET /status | Không có | HTTP 200, `app_name` là Toolshop |
| API-02 | Danh mục | Gọi GET /products và đọc metadata, dữ liệu | Trang 1 | Phân trang hợp lệ, sản phẩm có ID, tên và giá dương |
| API-03 | Tìm sản phẩm | Gọi GET /products/search theo từng từ khóa | pliers, hammer, saw, wrench | HTTP 200, có kết quả và tên đều khớp từ khóa |
| API-04 | Tài nguyên 4xx | Gọi /users/me khi chưa xác thực và /products với ID không tồn tại | Không có token, ID giả | HTTP 401 và 404 tương ứng |
| API-05 | Đăng ký trống | Gửi POST /users/register body rỗng | `{}` | HTTP 422, có lỗi email và mật khẩu |
| API-06 | Mật khẩu yếu | Gửi POST /users/register với mật khẩu đã biết là yếu | Email test riêng | HTTP 422 và thông tin lỗi trường mật khẩu |
| API-07 | Hồ sơ của mình | Gọi GET /users/me sau đăng nhập | Tài khoản sinh qua API | HTTP 200, email khớp tài khoản |
| API-08 | Phản hồi đăng ký | Đăng ký tài khoản test và kiểm tra các trường trả về | Tài khoản sinh qua fixture | HTTP 201, phản hồi không có trường mật khẩu |
| API-09 | Giỏ qua API | Tạo giỏ, thêm sản phẩm, đọc lại giỏ | Sản phẩm đầu tiên ×2 | Giỏ có đúng sản phẩm với số lượng 2 |
| BDD-01 | Giá giỏ hàng | Mở sản phẩm, thêm số lượng, mở giỏ, so sánh đơn giá với thành tiền và tổng | Combination Pliers ×1, Claw Hammer ×3 | Giỏ có đúng sản phẩm, thành tiền và tổng tính đúng |

Vị trí theo nhóm. [Smoke](tests/ui/test_smoke.py) · [Regression](tests/ui/test_regression.py) · [Contact AI](tests/ui/test_contact_ai.py) · [Mạng](tests/ui/test_network.py) · [API](tests/api) · [BDD](tests/bdd/features/cart.feature)

## Kết quả CI và Trace Viewer

GitHub Actions chạy toàn bộ suite trên PROD với Chromium, Firefox và WebKit. Job BUGGY dùng Chromium, `SPRINT=sprint5-with-bugs`, `ROUTE_PREFIX=/#` và `continue-on-error: true`. Ba job PROD là các check bắt buộc của `main`. Job BUGGY dự kiến đỏ và lưu ảnh, trace và HTML trong artifact `report-buggy`.

![CI PROD xanh từ Sprint 2b](docs/screenshots/ci-green.png)

Tải artifact `report-<trình duyệt>` hoặc `report-buggy` trong Actions, giải nén và dùng `playwright show-trace <đường-dẫn-trace.zip>`. Ảnh dưới minh họa Trace Viewer trong lần dò locator footer ở Sprint 2b.

![Trace Viewer](docs/screenshots/trace-viewer.png)

[Báo cáo lỗi BUGGY](docs/BUG_REPORT.md) · [Thực hành buổi 4 và review nhóm](docs/BUOI_4.md)

## Sử dụng AI

| Test | Công cụ | AI viết gì | Vấn đề khi soát | Bản sửa | Commit |
|---|---|---|---|---|---|
| `test_contact_without_subject_shows_error` | Codex | Mở Contact qua Page Object, gửi form và kiểm tra lỗi đầu tiên hiện ra | Lỗi đầu tiên có thể thuộc trường khác. Test có thể xanh ngay cả khi Subject không có lỗi | Thêm locator `subject-error` vào ContactPage và kiểm đúng `Subject is required` với `to_have_text` | [AI draft](https://github.com/LeNhatHuyHyDrex/toolshop-automation-nhom-huy/commit/1436b1c) · [Bản sửa](https://github.com/LeNhatHuyHyDrex/toolshop-automation-nhom-huy/commit/02e3eb3) |

Codex thực hiện bản sửa dựa trên diff và kết quả chạy test. Huy và người review cần tự mở hai commit, kiểm lại locator và giải thích assertion trước khi merge.

## Quy tắc nhóm

- Locator nằm trong `pages/`. Assertion nằm trong test. Chờ bằng Playwright và tín hiệu ứng dụng.
- Mỗi test độc lập. Dùng tài khoản QA riêng cho các test cần đăng ký hoặc đăng nhập sai.
- Dùng Pull Request với review của thành viên khác. Giữ lịch sử hai commit AI khi merge.
- Giữ `.env`, token, HTML report, trace và `test-results/` ở máy hoặc trong artifact CI. Chỉ đưa các ảnh minh chứng đã chọn vào `docs/screenshots/`.
