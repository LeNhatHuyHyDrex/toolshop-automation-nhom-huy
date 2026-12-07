# Toolshop Automation - nhóm Huy

[![CI](https://github.com/LeNhatHuyHyDrex/toolshop-automation-nhom-huy/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/LeNhatHuyHyDrex/toolshop-automation-nhom-huy/actions/workflows/ci.yml)

Bộ kiểm thử tự động cho website bán dụng cụ **Toolshop** (practicesoftwaretesting.com), viết bằng **Python + Pytest + Playwright**. Bộ test gồm: Page Object Model, 19 test giao diện, 3 test chặn/giả lập mạng, 10 test API, 1 luồng BDD 2 kịch bản (tổng 39 lượt chạy khi tính `parametrize`), CI chạy 3 trình duyệt, và một job chạy nguyên bộ test trên bản **BUGGY** để bắt lỗi thật ([BUG_REPORT](docs/BUG_REPORT.md): 9 lỗi).

## 1. Phân công công việc

| Thành viên | MSV | GitHub | Phụ trách (khớp lịch sử commit và Pull Request) |
|---|---|---|---|
| Lê Nhật Huy (trưởng nhóm) | 23IT102 | `LeNhatHuyHyDrex` | Khung kiểm thử (`conftest.py`, `pages/`), test smoke Sprint 1, CI GitHub Actions (3 trình duyệt + job BUGGY), Page Object mới (bộ lọc, thanh trượt, phân trang, tab mới), 19 test giao diện trong `tests/ui/`, mẫu Pull Request |
| Trần Kim Thịnh | 23IT264 | `TranKimThinh` | Test hồi quy Sprint 1, test API (`tests/api/`), test chặn và giả lập mạng (`tests/ui/test_network.py`), luồng BDD mua hàng (`tests/bdd/`) |
| Nguyễn Thị Thùy Tiến | 23IT273 | `Tien-01012005` | README (Sprint 1 và bản hoàn chỉnh), chạy bộ test trên BUGGY, phân loại lỗi, `docs/BUG_REPORT.md` và ảnh bằng chứng, dọn repo |

Quy trình: mỗi người làm trên nhánh riêng, mở Pull Request, **một bạn khác review và Approve**, CI xanh cả 3 trình duyệt mới được merge vào `main`.

## 2. Cài đặt và chạy

Cần: Python 3.12, Git. Lệnh dưới chạy ở thư mục gốc repo.

**Windows (PowerShell)**

```powershell
git clone https://github.com/LeNhatHuyHyDrex/toolshop-automation-nhom-huy.git
cd toolshop-automation-nhom-huy
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
Copy-Item .env.example .env
```

**macOS / Linux**

```bash
git clone https://github.com/LeNhatHuyHyDrex/toolshop-automation-nhom-huy.git
cd toolshop-automation-nhom-huy
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
cp .env.example .env
```

**Chạy trên PROD** (mặc định, đọc URL từ `.env`):

```bash
pytest -n 4                 # cả bộ, 39 test
pytest -m smoke             # 7 test quan trọng nhất
pytest -m api               # chỉ test API
pytest tests/bdd -v         # luồng BDD, 2 kịch bản
pytest --browser firefox    # đổi trình duyệt
```

**Chạy trên BUGGY** (mở terminal riêng, chỉ đổi 3 biến, không sửa test):

```powershell
# Windows PowerShell
$env:BASE_URL="https://with-bugs.practicesoftwaretesting.com"
$env:API_URL="https://api-with-bugs.practicesoftwaretesting.com"
$env:ROUTE_PREFIX="/#"
pytest -n 4 --tracing retain-on-failure --screenshot only-on-failure --html=report-buggy.html --self-contained-html
```

```bash
# macOS / Linux
export BASE_URL=https://with-bugs.practicesoftwaretesting.com
export API_URL=https://api-with-bugs.practicesoftwaretesting.com
export ROUTE_PREFIX=/#
pytest -n 4 --tracing retain-on-failure --screenshot only-on-failure --html=report-buggy.html --self-contained-html
```

Lưu ý Windows: chạy BUGGY bằng **PowerShell**, không dùng Git Bash. Git Bash tự đổi `/#` thành đường dẫn thư mục Windows, mọi test giao diện sẽ đỏ vì timeout (xem mục 6).

**Chọn số tiến trình chạy song song**

| Ở đâu | Cấu hình | Vì sao |
|---|---|---|
| Máy cá nhân | `pytest -n 4` | Nhanh gần gấp đôi chạy tuần tự. Không dùng `-n auto`: máy nhiều nhân mở quá nhiều trình duyệt vào site công khai thì gặp `Page.goto: Timeout` |
| CI, job `test` | `-n 2 --reruns 1` | Máy GitHub có 2 nhân, Toolshop chạy trong cùng máy cũng cần CPU. Chạy lại 1 lần để vượt một lần mạng chập chờn; đỏ cả 2 lần là lỗi thật |
| CI, job `buggy` | `-n 2`, không rerun | Lỗi thật không biến mất khi chạy lại, rerun chỉ làm chậm |

## 3. Bảng test case

Quy tắc đặt tên: `test_<chức_năng>_<kịch_bản>_<kết_quả_mong_đợi>`. Mỗi test có docstring 3 ý: Goal, Precondition, Expected. Marker: `smoke` (mỗi chức năng 1 test quan trọng nhất), `regression`, `ui`, `api`, `bdd`.

| ID | Chức năng | Tên test | Các bước | Dữ liệu | Kết quả mong đợi |
|---|---|---|---|---|---|
| UI-01 | Tìm kiếm | `test_search_keyword_shows_only_matching_products` (smoke) | Mở trang chủ, gõ từ khoá, bấm Search | `pliers` | Có kết quả, mọi tên chứa "pliers" |
| UI-02 | Tìm kiếm | `test_search_unknown_keyword_shows_no_results_message` | Tìm một từ không có | `zzz-no-such-tool` | Đếm 0, hiện "There are no products found.", lưới trống |
| UI-03 | Sắp xếp | `test_sort_by_price_orders_products` (parametrize) | Chọn kiểu sắp xếp, chờ xong | `price,asc`, `price,desc` | Giá trang đầu đúng thứ tự |
| UI-04 | Phân trang | `test_catalogue_next_page_shows_other_products` | Hỏi API có hơn 1 trang, bấm trang sau | Trang 1, 2 | Sản phẩm đầu tiên khác trang 1 |
| UI-05 | Bộ lọc | `test_filter_category_hammer_shows_only_hammers` (smoke) | Tích ô danh mục | `Hammer` | Mọi tên chứa "hammer" |
| UI-06 | Bộ lọc (thanh trượt) | `test_price_slider_max_20_shows_only_products_up_to_20` | Nhấn PageDown 4 lần ở nút phải thanh giá | 100 → 20 | Thanh trượt = 20, mọi giá `<= 20` |
| UI-07 | Chi tiết sản phẩm | `test_product_add_quantity_three_updates_cart_badge` (smoke) | Mở sản phẩm, số lượng 3, Add to cart | Claw Hammer x3 | Biểu tượng giỏ hiện 3 |
| UI-08 | Chi tiết sản phẩm | `test_product_add_to_cart_shows_success_message` | Mở sản phẩm, Add to cart | Combination Pliers | Thông báo đúng "Product added to shopping cart." |
| UI-09 | Chi tiết sản phẩm | `test_product_detail_shows_name_and_positive_price` | Bấm sản phẩm ở trang chủ | Claw Hammer | Tiêu đề đúng tên, đơn giá > 0 |
| UI-10 | Giỏ hàng | `test_cart_line_price_equals_unit_price_times_quantity` (smoke) | Đọc đơn giá, thêm 2 cái, mở giỏ | Claw Hammer x2 | Tiền dòng = đơn giá x 2, tổng = tổng các dòng |
| UI-11 | Giỏ hàng | `test_cart_continue_shopping_returns_to_product_list` | Thêm 1 sản phẩm, mở giỏ, bấm Continue Shopping | Claw Hammer x1 | Lưới sản phẩm hiện lại |
| UI-12 | Xác thực | `test_login_unknown_email_shows_invalid_credentials` (smoke) | Đăng nhập bằng email không tồn tại | `nobody-here@example.com` | "Invalid email or password", vẫn ở `/auth/login` |
| UI-13 | Xác thực | `test_login_empty_form_shows_required_errors` | Bấm Login khi form trống | Rỗng | "Email is required", "Password is required" |
| UI-14 | Liên hệ | `test_contact_empty_form_shows_required_errors` (smoke) | Bấm Send khi form trống | Rỗng | "Subject is required", "Message is required" |
| UI-15 | Liên hệ | `test_contact_without_subject_shows_error` | Bấm Send, không chọn Subject | Form mới | Ô Subject báo đúng "Subject is required" |
| UI-16 | Liên hệ (tải tệp lên) | `test_contact_attachment_with_content_is_rejected` | Điền form hợp lệ, đính kèm tệp có chữ, Send | `note.txt` ("not empty"), Subject Webmaster | Đúng 1 lỗi "File should be empty." |
| UI-17 | Tài khoản | `test_account_logged_in_user_sees_own_name` | Mở trang tài khoản bằng phiên đăng nhập đã lưu (`storage_state`) | Tài khoản riêng của nhóm (fixture `test_user`) | Tiêu đề "My account", menu có "QA Bot" |
| UI-18 | Điều hướng | `test_header_labels_are_spelled_correctly` | Đọc chữ menu và nút tìm | - | "Contact" và "Search" |
| UI-19 | Điều hướng (tab mới) | `test_footer_github_link_opens_in_new_tab` | Bấm link GitHub ở chân trang | - | Tab mới mở trang GitHub của Toolshop, tab cũ vẫn là cửa hàng |
| NET-01 | Chặn tài nguyên | `test_home_without_images_still_lists_products` | `page.route` chặn mọi ảnh rồi mở trang chủ | Đuôi png, jpg, webp, svg | Vẫn có tên sản phẩm, có request ảnh bị chặn |
| NET-02 | Giả lập phản hồi | `test_home_with_empty_product_list_shows_no_results` | `route.fulfill` trả danh sách rỗng | `data: []` | "There are no products found.", 0 sản phẩm |
| NET-03 | Giả lập lỗi | `test_home_when_product_api_fails_page_stays_usable` | `route.fulfill` trả lỗi 500 | HTTP 500 | 0 sản phẩm, ô tìm kiếm vẫn nhập được |
| API-01 | Sức khoẻ API | `test_status_endpoint_returns_toolshop` (smoke) | `GET /status` | - | 200, `app_name` = "Toolshop" |
| API-02 | Cấu trúc JSON | `test_products_first_page_has_pagination_and_product_shape` | `GET /products?page=1` | Trang 1 | Đủ khoá phân trang, mỗi sản phẩm có id, name, price đúng kiểu |
| API-03 | Tìm kiếm (đọc file JSON) | `test_search_api_returns_only_matching_names` (parametrize) | `GET /products/search?q=...` | `data/search_keywords.json`: pliers, hammer, saw, wrench | 200, có kết quả, mọi tên chứa từ khoá |
| API-04 | Lỗi 4xx | `test_protected_or_missing_resource_returns_4xx` (parametrize) | Gọi không token / id không có | `/users/me`, `/products/does-not-exist` | 401 và 404 |
| API-05 | Đăng ký (POST, 4xx) | `test_register_empty_body_returns_422_with_field_errors` | `POST /users/register` body rỗng | `{}` | 422, có lỗi `email` và `password` |
| API-06 | Đăng ký | `test_register_leaked_password_is_rejected` | Đăng ký với mật khẩu từng bị lộ | `Welcome01!`, email ngẫu nhiên | 422, có lỗi `password` |
| API-07 | Đăng nhập (POST) | `test_login_with_own_account_returns_bearer_token` | `POST /users/login` | Tài khoản riêng (fixture `test_user`) | 200, `token_type` "bearer", có `access_token` |
| API-08 | Hồ sơ (có token) | `test_users_me_with_token_returns_own_profile` | `GET /users/me` kèm token | Header `Authorization: Bearer ...` | 200, email đúng tài khoản |
| API-09 | Bảo mật | `test_register_response_does_not_expose_password` | Đăng ký tài khoản mới, đọc phản hồi | Email ngẫu nhiên, mật khẩu mạnh | 201, không có khoá `password` |
| API-10 | Giỏ hàng (POST + GET) | `test_cart_add_product_quantity_two_is_stored` | Tạo giỏ (fixture `new_cart`), thêm sản phẩm, đọc lại | Sản phẩm đầu tiên x2 | Giỏ có đúng 1 dòng, số lượng 2 |
| BDD-01 | Luồng mua hàng | `tests/bdd/features/shopping.feature` (Scenario Outline, 2 dòng Examples) | Tìm → mở sản phẩm → thêm vào giỏ → mở giỏ → kiểm tiền | pliers / Combination Pliers / 2; hammer / Claw Hammer / 3 | Giỏ có đúng sản phẩm, tiền dòng = đơn giá x số lượng, tổng = tổng các dòng |

Đáp ứng đề: 19 test giao diện đủ 6 nhóm chức năng (danh sách và tìm kiếm, bộ lọc, chi tiết sản phẩm, giỏ hàng, xác thực, liên hệ và tài khoản), có thanh trượt (UI-06), tải tệp lên (UI-16), tab mới (UI-19). Data-driven: UI-03, API-03 (đọc file JSON), API-04. Fixture 2 scope: `api`, `test_user`, `auth_state` là `session`; `logged_in_page`, `new_cart` là `function`.

## 4. CI/CD

File `.github/workflows/ci.yml`:

- **3 trigger:** push vào `main`, Pull Request, chạy tay (`workflow_dispatch`).
- **Job `test`:** ma trận Chromium, Firefox, WebKit, `fail-fast: false`. Mỗi job tự dựng Toolshop bằng Docker (thư mục `toolshop/`), vì site công khai có Cloudflare chặn máy của GitHub.
- **Báo cáo:** `pytest-html` (`--self-contained-html`), trace và ảnh khi test đỏ (`--tracing retain-on-failure --screenshot only-on-failure`), artifact riêng từng trình duyệt `report-<trình duyệt>`, giữ 7 ngày, bước upload có `if: always()`.
- **Job `buggy`:** chạy nguyên bộ test trên Toolshop BUGGY (`SPRINT=sprint5-with-bugs`, `ROUTE_PREFIX=/#`), `continue-on-error: true` vì job này được kỳ vọng đỏ. Bằng chứng lưu trong artifact `report-buggy`.
- **Bảo vệ `main`:** bắt buộc Pull Request có 1 Approve, 3 status check `test (chromium)`, `test (firefox)`, `test (webkit)` phải xanh (không gồm job `buggy`).

Lượt CI xanh cả 3 trình duyệt:

![CI xanh](docs/screenshots/ci-green.png)

Trace Viewer (tải artifact, chạy `playwright show-trace <đường-dẫn>/trace.zip`):

![Trace Viewer](docs/screenshots/trace-viewer.png)

## 5. Regression trên BUGGY

Kết quả và 9 lỗi thật có bước tái hiện, ảnh, trace: **[docs/BUG_REPORT.md](docs/BUG_REPORT.md)**.

## 6. Sử dụng AI

Đề cho phép dùng AI nếu ghi rõ. Nhóm dùng **Codex** (Sprint 3) và **Claude Code** (hoàn thiện cuối kỳ) để: sắp xếp lại bộ test theo hướng dẫn đồ án (đổi tên test, chia file), viết nháp README và BUG_REPORT, viết script chụp ảnh bằng chứng. Nhóm đọc lại mọi diff trước khi merge, tự chạy lại test trên PROD và BUGGY, tự tái hiện bằng tay các lỗi trong BUG_REPORT.

| Test / việc | Công cụ | AI viết gì | Sai ở đâu | Nhóm sửa thành | Commit |
|---|---|---|---|---|---|
| `test_contact_without_subject_shows_error` | Codex | Mở Contact, bấm Send, kiểm lỗi **đầu tiên** hiện ra | Lỗi đầu tiên có thể là của ô khác: Subject không báo lỗi test vẫn xanh | Thêm locator `subject_error` vào `ContactPage`, kiểm đúng `to_have_text("Subject is required")` | [1436b1c](https://github.com/LeNhatHuyHyDrex/toolshop-automation-nhom-huy/commit/1436b1c) (AI draft), [02e3eb3](https://github.com/LeNhatHuyHyDrex/toolshop-automation-nhom-huy/commit/02e3eb3) (sửa) |
| Chạy bộ test trên BUGGY | Claude Code | Chạy BUGGY trong Git Bash với `ROUTE_PREFIX=/#` | Git Bash đổi `/#` thành `C:/Program Files/Git/#`: 27 test đỏ vì timeout, không phải lỗi thật | Đọc lỗi (`Timeout ... waiting for event "response"`), chạy lại bằng PowerShell: còn 16 test đỏ đúng. Ghi cảnh báo vào mục 2 | - |
| Ảnh bằng chứng BUG-001 | Claude Code | Chụp màn hình ngay khi thông báo vừa xuất hiện | Thông báo đang hiện dần (trong suốt), ảnh không thấy chữ | Chờ thông báo hiện hẳn rồi mới chụp | - |

## Quy tắc nhóm

- Locator chỉ nằm trong `pages/` (ưu tiên `data-test` → role → label → CSS, không XPath). Assertion chỉ nằm trong `tests/`.
- Không `time.sleep()`, không `wait_for_timeout()`: chờ bằng `expect()` hoặc `expect_response()`.
- Không viết URL trong code: URL chỉ ở `.env` / biến môi trường.
- Không dùng tài khoản dùng chung (`customer@...`, `admin@...`): test cần đăng nhập dùng tài khoản riêng tạo qua API. Không gửi form Contact thành công lên site công khai.
- Không commit `.env`, `.venv/`, `test-results/`, `__pycache__/`, `report*.html` (đã có trong `.gitignore`).
