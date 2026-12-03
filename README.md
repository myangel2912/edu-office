# EDU/OFFICE v0.2 — Cloud-ready MVP

**Triển khai GitHub + Railway:** xem [DEPLOY.md](DEPLOY.md). Phần hướng dẫn phía dưới mô tả chế độ cục bộ v0.1 và các giới hạn chức năng vẫn còn. v0.2 bổ sung Docker, xác thực một quản trị viên ở cloud, CI, kiểm thử kết nối API và cấu hình volume; không dùng hướng dẫn bind loopback cho cloud.

# EDU / OFFICE — AI Education Company, Grade 12

MVP chạy cục bộ, quản lý sản xuất học liệu THPT lớp 12. Đây là phần mềm thử nghiệm, chưa phải hệ thống thương mại hoặc kho giáo án chính thức đã được thẩm định. Giao diện tiếng Việt; SQLite lưu dữ liệu và lịch sử sau khi khởi động lại.

## 1. Chạy trên Mac, Windows hoặc Linux

Yêu cầu Python 3.11 trở lên, kết nối mạng để cài thư viện. Giải nén ZIP, mở Terminal tại thư mục `ai_education_company`.

macOS/Linux:
```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
```
Windows PowerShell:
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run.py
```
Mở http://127.0.0.1:8000 trong trình duyệt. Không cần API key để xem giao diện, quản lý kế hoạch, tạo bộ mẫu hoặc báo cáo. Nếu cổng 8000 bị chiếm, đổi trong run.py.

## 2. Chạy quy trình AI thật

Cần tài khoản API riêng, có quyền sử dụng model và ngân sách. ChatGPT Plus không đồng nghĩa với có hạn mức API. Chọn tên model hỗ trợ Chat Completions JSON mode trong tài khoản API. Không lưu key vào mã nguồn.

macOS/Linux (trong Terminal đã kích hoạt venv):
```sh
export OPENAI_API_KEY='YOUR_KEY'
export EDU_MODEL='YOUR_AVAILABLE_MODEL'
python run.py
```
Windows PowerShell:
```powershell
$env:OPENAI_API_KEY='YOUR_KEY'
$env:EDU_MODEL='YOUR_AVAILABLE_MODEL'
python run.py
```
Có thể thiết lập EDU_API_BASE cho nhà cung cấp API tương thích. Khởi động lại sau khi đổi biến môi trường. Chỉ gửi tài liệu nguồn được phép sử dụng đến nhà cung cấp mô hình; không nhập thông tin cá nhân học sinh.

## 3. Quy trình làm việc

- Cấu hình năm học, số tuần, tên trường, lịch báo cáo.
- Tạo nhiệm vụ tại ma trận môn × tuần. Nhập tên bài theo phân phối chương trình thực tế, bộ sách, số tiết, mục tiêu, tên tài liệu và trích đoạn nguồn có quyền sử dụng. Xác nhận đã kiểm tra nguồn. Không mặc định lịch dạy của một bộ SGK.
- Mở nhiệm vụ, chọn Chạy quy trình Agent. Nghiên cứu → biên soạn → thiết kế → khảo thí → 3 phiên phản biện độc lập → CQO → CEO. Ba reviewer nhận cùng gói nội dung nhưng không nhận nhận xét của nhau; dùng cùng model theo cấu hình hiện tại. Điểm thấp nhất >=90, không có lỗi major/critical và CEO đồng ý mới được chuyển duyệt. Tối đa 3 vòng. Các phiên bản được lưu. Nếu thiếu nguồn hoặc lỗi, hệ thống dừng, không giả lập kết quả.
- Chủ tịch xem trực tiếp giáo án, slide, đáp án, phản biện. Phê duyệt hoặc yêu cầu sửa/từ chối. Phê duyệt sẽ sinh tệp DOCX, PPTX, PDF (nếu có font Unicode), JSON và ZIP. Kiểm tra bản in và trình chiếu trước khi sử dụng thực tế. AI phản biện không bảo đảm kiến thức đúng tuyệt đối.
- Bộ mẫu Toán 12 là dữ liệu kiểm thử tự xây dựng, không phải giáo án đã đối chiếu chương trình; không chạy AI và không được phê duyệt chính thức. Không được tính vào báo cáo.

## 4. Báo cáo định kỳ

Báo cáo hiện là ảnh chụp tiến độ toàn năm học tại thời điểm tạo, có danh sách nhiệm vụ và tổng hợp theo tổ; chưa có thống kê chênh lệch riêng từng tuần. Có nút tạo ngay, xem lịch sử, tải CSV tương thích Excel. Có bộ lập lịch thứ Sáu theo giờ Việt Nam, mặc định tắt; bật tại Cấu hình. Máy chủ cần chạy liên tục, một process, không có khả năng chạy bù ngày bị bỏ lỡ. Email tùy chọn: thiết lập SMTP_HOST, SMTP_PORT (mặc định 587), SMTP_FROM, SMTP_USER, SMTP_PASSWORD rồi nhập địa chỉ nhận ở Cấu hình. Email có TLS, nội dung tóm tắt và tệp JSON. Nếu gửi lỗi được lưu trạng thái; chưa có retry email. Không có SMTP thì vẫn lưu báo cáo trong hệ thống. Chưa kiểm thử gửi qua tài khoản thật.

## 5. PDF

Linux: mặc định dùng `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf`. Trên macOS/Windows, đặt biến `EDU_PDF_FONT` thành đường dẫn tới một font TTF Unicode hỗ trợ tiếng Việt đã được cài hợp pháp (ví dụ Arial). Không kèm tệp font. Nếu thiếu font, hệ thống chỉ xuất DOCX/PPTX/JSON/ZIP, không giả lập PDF.

## 6. Dữ liệu và phạm vi MVP

`data/education.sqlite3` lưu nhiệm vụ, phiên bản, nhật ký, thiết lập, báo cáo. `data/files/` lưu học liệu. Sao lưu cả thư mục `data` khi server dừng. `EDU_DATA_DIR` cho phép đổi thư mục. Chạy một process, chỉ bind loopback 127.0.0.1. Chế độ cục bộ không yêu cầu đăng nhập; cloud có Basic Auth và kiểm tra origin/JSON. Chưa có phân quyền đa người dùng, MFA, kiểm toán bảo mật, giới hạn ngân sách cứng, hàng đợi bền vững, RAG tự động, nhập PDF/SGK/PPCT hàng loạt, lịch tự sản xuất, báo cáo PDF/XLSX, xuất PowerPoint sang PDF, quản lý thu hồi/phát hành lại, đối chiếu phiên bản tự động hoặc phòng họp Agent. 17 tổ và 8 vai trò/tổ là mô hình tổ chức; engine hiện dùng vai trò nghiên cứu, soạn, thiết kế, khảo thí, 3 reviewer và CEO, CQO là cổng kiểm tra bằng code. Không có 136 Agent độc lập chạy đồng thời. Kết nối AI thật chưa được kiểm chứng vì không có API key; kiểm thử offline sử dụng phản hồi giả lập có kiểm soát. Không triển khai public trước khi bổ sung bảo mật và kiểm định thực tế.

## 7. Kiểm thử

`python -m unittest discover -s tests -v` (môi trường có đủ requirements). Xem `TEST_REPORT.md` để biết kết quả thực tế. 
