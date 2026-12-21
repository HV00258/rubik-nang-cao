# Ứng dụng Công thức Rubik nâng cao

Đây là một ứng dụng web cài đặt được (PWA). Chỉ một bộ file này cài được trên Android, iPhone/iPad, Windows và macOS. Sau khi cài, ứng dụng có biểu tượng riêng, mở trong cửa sổ riêng, và **chạy được khi không có mạng**.

## Bước 1: Đưa thư mục lên mạng (làm một lần)

Ứng dụng cần một địa chỉ web https để điện thoại và máy tính cài được. Chọn một trong hai cách miễn phí:

**Cách A: Netlify Drop (dễ nhất, không cần biết lập trình)**
1. Giải nén file zip, bạn có thư mục `rubik-app`.
2. Mở https://app.netlify.com/drop và đăng nhập (tạo tài khoản miễn phí nếu chưa có).
3. Kéo cả thư mục `rubik-app` thả vào trang đó.
4. Netlify trả về một địa chỉ dạng `https://ten-ngau-nhien.netlify.app`. Có thể đổi tên trong Site settings.

**Cách B: GitHub Pages**
1. Tạo một repository mới trên GitHub, tải toàn bộ file **bên trong** thư mục `rubik-app` lên.
2. Vào Settings → Pages → Source: chọn nhánh `main`, thư mục `/ (root)` → Save.
3. Sau khoảng 1 phút, ứng dụng có ở `https://<tên-tài-khoản>.github.io/<tên-repo>/`.

## Bước 2: Cài lên từng thiết bị

| Thiết bị | Cách cài |
|---|---|
| **Android** | Mở địa chỉ bằng Chrome → menu ⋮ → **Cài đặt ứng dụng** (hoặc "Thêm vào màn hình chính"). |
| **iPhone / iPad** | Mở địa chỉ bằng **Safari** → nút Chia sẻ → **Thêm vào MH chính**. (Trên iOS phải dùng Safari.) |
| **Windows** | Mở bằng Chrome hoặc Edge → biểu tượng cài đặt ở cuối thanh địa chỉ → **Cài đặt**. Ứng dụng có mặt trong menu Start. |
| **macOS** | Chrome/Edge: biểu tượng cài đặt ở thanh địa chỉ. Safari (macOS 14 trở lên): menu Tệp → **Thêm vào Dock**. |

Các ca đã đánh dấu "Đã thuộc" được lưu riêng trên từng thiết bị.

## Cập nhật tính năng

Ứng dụng tự kiểm tra bản mới mỗi khi được mở và mỗi giờ một lần khi đang mở. Muốn kiểm tra ngay thì bấm nút **Kiểm tra cập nhật** ở cuối trang.

Quy trình ra bản mới:
1. Sửa nội dung, rồi tăng số phiên bản (`VERSION` trong `ma-nguon/build_pwa.py`) và build lại. Hoặc nhờ Claude làm việc này và gửi bạn thư mục mới.
2. Tải thư mục mới lên đúng chỗ cũ: Netlify → site của bạn → Deploys → kéo thả thư mục mới; GitHub → thay file trong repository.
3. Trên mọi thiết bị đã cài, lần mở sau sẽ hiện thông báo **"Đã có bản cập nhật mới"**. Bấm **Cập nhật** là xong, không cần cài lại.

## Muốn đưa lên cửa hàng ứng dụng (tùy chọn)

Khi đã có địa chỉ https, có thể dán địa chỉ đó vào https://www.pwabuilder.com để tạo gói cho Google Play, Microsoft Store và dự án Xcode cho App Store. Mỗi cửa hàng cần tài khoản nhà phát triển riêng: Google Play thu phí một lần, Apple thu phí hằng năm, Microsoft Store đăng ký miễn phí cho cá nhân. Bản đưa lên cửa hàng vẫn dùng chung nội dung web nên vẫn cập nhật theo cách ở trên.

## Trong gói có gì

- `index.html`: toàn bộ ứng dụng (sơ đồ, công thức, tìm kiếm, đánh dấu đã thuộc).
- `manifest.webmanifest`: tên, biểu tượng, màu, phím tắt 3x3/4x4/5x5.
- `sw.js`: giúp ứng dụng chạy khi không có mạng và nhận bản cập nhật.
- `vendor/`: thư viện 3D three.js và bộ giải cubejs (cả hai giấy phép MIT), gói kèm để mô phỏng và giải từ ảnh chạy được khi không có mạng.
- `icons/`, `fonts/`: biểu tượng và phông Be Vietnam Pro (giấy phép SIL OFL, xem `fonts/OFL-LICENSE.txt`), đi kèm sẵn để chạy được khi không có mạng.
- `ma-nguon/`: mã dựng ứng dụng (mô phỏng khối rubik, danh sách công thức, script build) để sửa và ra bản mới sau này. Thư mục này không cần cho việc chạy ứng dụng.
