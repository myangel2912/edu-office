# Triển khai EDU/OFFICE v0.2 lên GitHub + Railway

## Trạng thái
Gói này chứa mã nguồn web, Dockerfile, cấu hình Railway, CI GitHub và cơ chế gọi OpenAI API. Đã kiểm thử offline; chưa push GitHub, chưa deploy Railway và chưa gọi API thật. Đây là MVP dùng riêng cho một quản trị viên, không phải ứng dụng multi-tenant thương mại.

## 1. GitHub
Tạo repository riêng tư `edu-office` trong tài khoản của bạn (hoặc chọn repository được phép cập nhật). Giải nén gói, mở Terminal tại thư mục chứa `app.py`, `Dockerfile`, `railway.toml` và `.github/`. Nếu repo mới trống:

```sh
git init -b main
git add .
git commit -m "EDU Office v0.2 cloud deployment"
git remote add origin https://github.com/YOUR_USERNAME/edu-office.git
git push -u origin main
```

Thay URL bằng URL repo thật. Nếu repo đã có mã nguồn, clone repo rồi copy các tệp cần thiết vào nhánh mới; không ghi đè lịch sử hoặc force push. `.gitignore` loại trừ `.env`, cơ sở dữ liệu và tài liệu đã sản xuất. Kiểm tra staged files trước commit. CI chạy kiểm thử Python khi push hoặc pull request. Không đưa key, mật khẩu, SGK hoặc dữ liệu cá nhân lên GitHub.

## 2. Railway
1. Đăng nhập https://railway.com/ và tạo project; chọn Deploy from GitHub repo; cho phép truy cập repo đã chọn. Có thể phát sinh phí hosting.
2. Chọn nhánh main, thư mục gốc chứa Dockerfile. Cấu hình một replica duy nhất, không bật chế độ ngủ/serverless nếu cần lịch báo cáo tự chạy.
3. Gắn persistent volume vào `/data`. Không dùng ổ đĩa tạm cho SQLite và file học liệu. Bật backup theo khả năng gói dịch vụ.
4. Trong Variables thiết lập:
   - `EDU_CLOUD=1`
   - `EDU_DATA_DIR=/data`
   - `EDU_ADMIN_USER=chairman`
   - `EDU_ADMIN_PASSWORD`: mật khẩu ngẫu nhiên dài, riêng biệt (ít nhất 16 ký tự; khuyến nghị >=32). Có thể sinh bằng `python -c 'import secrets; print(secrets.token_urlsafe(32))'`.
   - `OPENAI_API_KEY`: khóa API từ project OpenAI của bạn; nhập trực tiếp trong Railway Variables.
   - `EDU_MODEL=gpt-5-mini` và `EDU_REVIEW_MODEL=gpt-5-mini` (đổi model tương thích nếu cần; quyền truy cập tùy tài khoản).
   - `EDU_MAX_OUTPUT_TOKENS=12000`: giới hạn mỗi lượt gọi; không phải giới hạn tổng chi phí.
5. Railway cung cấp `PORT`; ứng dụng lắng nghe `0.0.0.0:$PORT`, một worker. `/healthz` là endpoint kiểm tra không chứa dữ liệu nghiệp vụ.
6. Trong Networking/Domain, tạo public domain có HTTPS; đặt `EDU_PUBLIC_ORIGIN` bằng URL HTTPS chính xác (không có dấu / cuối) nếu sử dụng tên miền tùy chỉnh. Dùng HTTPS, không mở truy cập HTTP trực tiếp.
7. Mở domain Railway, đăng nhập qua hộp thoại HTTP Basic Auth của trình duyệt. Chỉ quản trị viên được xem giao diện, API, tệp học liệu. Không chia sẻ mật khẩu.
8. Vào Cấu hình → Kiểm tra kết nối API. Kiểm thử này gọi API thật và có thể phát sinh phí nhỏ. Sau khi thành công, nhập nguồn đã được xác minh rồi thử một bài. Không cấp quyền phê duyệt thay người dùng.

## 3. OpenAI API
Tạo project/key tại https://platform.openai.com/api-keys, cấu hình billing và giới hạn phù hợp. ChatGPT Plus không bao gồm chi phí API. Model mặc định được chọn vì hỗ trợ Chat Completions và đầu ra JSON; Reviewer có thể dùng model khác có hỗ trợ tương tự. Chỉ truy cập khóa từ backend. Mỗi quy trình có nhiều lượt gọi (tối đa 3 vòng phản biện), nên thử một nhiệm vụ trước. Giới hạn output và đồng thời tối đa 2 lượt gọi API không phải hard cap chi phí; theo dõi usage/budget và hạn mức tại OpenAI.

## 4. Lịch báo cáo
Đặt `EDU_REPORT_SCHEDULE=1` để mặc định bật lịch thứ Sáu 17:00 giờ Việt Nam khi khởi tạo. Thiết lập đã lưu trong Cấu hình của website được ưu tiên hơn biến mặc định này. Scheduler chỉ chạy khi máy chủ hoạt động; báo cáo được lưu vào /data. Nếu muốn gửi email, thiết lập SMTP_HOST/PORT/FROM/USER/PASSWORD nếu nhà cung cấp hosting hỗ trợ SMTP outbound; nếu không, cần tích hợp email HTTP API riêng (chưa có). Không ghi nhận email đã gửi nếu gửi lỗi. Lịch sản xuất giáo án tự động chưa được xây dựng; hiện chạy theo lệnh giao nhiệm vụ/tuần. Chưa có chạy bù khi downtime.

## 5. Phạm vi bảo mật và vận hành
Cloud bắt buộc mật khẩu riêng và bảo vệ toàn bộ tài nguyên trừ health check; chặn yêu cầu sửa dữ liệu từ origin khác và form không phải JSON. Không cung cấp chức năng quản lý nhiều tài khoản, rate limiting đăng nhập, MFA, RBAC, kiểm toán bảo mật hoặc hàng đợi bền vững. Chỉ sử dụng nội bộ thử nghiệm với mật khẩu mạnh, giới hạn truy cập nếu có thể và không lưu dữ liệu nhạy cảm. Không dùng cho nhiều người hoặc production quan trọng trước khi bổ sung các cơ chế này. Không tự mở rộng replica vì SQLite, volume và scheduler hiện dùng một process.

## 6. Kiểm thử
`python -m unittest discover -s tests -v` — 12/12 đã chạy thành công trong môi trường kiểm thử offline. JavaScript kiểm tra cú pháp bằng Node. Chưa build Docker trên Railway, chưa xác thực hosting/SSL, API thật hoặc email thật. Kiểm tra /healthz, đăng nhập, kết nối API, tạo giáo án, tải tệp, restart và kiểm tra dữ liệu còn tồn tại sau deploy. Các test dùng key và phản hồi giả lập, không gọi OpenAI thật.
