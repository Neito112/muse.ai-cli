# cua-driver — điều khiển giao diện máy tính ở nền

cua-driver (Cua Driver, mã nguồn mở của trycua) cho agent nhìn màn hình và thao tác ứng dụng desktop — bấm, gõ, cuộn, kéo — ở **nền**, không chiếm màn hình, không giành chuột/phím của người dùng. Nó chạy như một MCP server cục bộ (`cua-driver mcp`) hoặc CLI (`cua-driver call`), dùng UI Automation trên Windows và Accessibility trên macOS.

Nguồn: https://github.com/trycua/cua · tài liệu https://cua.ai/docs/cua-driver · kiểm chứng bản phát hành ngày 2026-12-08 (dòng 0.73.x, phát hành nhanh, chưa tới 1.0 — ghim một phiên bản đã kiểm chứng thay vì luôn lấy bản mới nhất).

## Kiểm tra trước — phần bắt buộc của onboard

cua-driver là phần bắt buộc cùng với SSH. Kiểm tra trước khi cài: phiên bản hiện có, telemetry đã tắt chưa, chạy nền được không và một thao tác thật an toàn trên cửa sổ đích có hiệu ứng không. Đã chạy tốt thì giữ nguyên, không cài lại. Thiếu hoặc kiểm chứng không đạt thì mới cài/cấu hình theo phần dưới rồi kiểm lại dùng thật.

## Cài đặt khi còn thiếu

Windows (PowerShell):

```powershell
irm https://cua.ai/driver/install.ps1 | iex
```

macOS / Linux:

```bash
/bin/bash -c "$(curl -fsSL https://cua.ai/driver/install.sh)"
```

Đọc script cài đặt trước khi chạy nếu chính sách của bạn yêu cầu; hoặc tải bản phát hành từ GitHub Releases của trycua/cua và kiểm tra checksum đi kèm.

## Cấu hình bắt buộc

1. **Tắt telemetry ngay sau khi cài.** cua-driver gửi telemetry sản phẩm ẩn danh theo mặc định. Tắt vĩnh viễn:

   ```bash
   cua-driver telemetry disable
   cua-driver telemetry status
   ```

   Hoặc đặt biến môi trường `CUA_DRIVER_RS_TELEMETRY_ENABLED=0` cho mọi lần gọi driver.
2. **Luôn chạy nền.** Hành động mặc định ở chế độ nền (`delivery_mode: background`): thao tác trên cửa sổ đích mà không đưa nó lên trước, không di chuyển con trỏ thật của người dùng. Chỉ dùng chuột thật ở tiền cảnh khi người dùng duyệt rõ ràng cho việc đó.
3. **Chỉ thao tác đúng cửa sổ đích.** Không lan ra toàn desktop. Tắt con trỏ agent vẽ trên màn hình nếu nó gây rối mắt người dùng.
4. **Khởi động cùng máy** nếu cần agent làm việc khi người dùng vắng mặt: dùng cơ chế autostart của cua-driver trên Windows, hoặc systemd trên Linux, và kiểm chứng sau khi khởi động lại.

## Kiểm chứng sau khi cài

- `cua-driver --version` in đúng phiên bản đã ghim.
- `cua-driver telemetry status` báo telemetry đã tắt.
- Liệt kê cửa sổ / chụp một cửa sổ đích ở nền thành công, trong khi người dùng vẫn dùng chuột bình thường, cửa sổ đích không nhảy lên trước.
- Một thao tác thử nhỏ (bấm một nút an toàn) cho kết quả xác nhận hiệu ứng thật, không chỉ "đã gửi lệnh".

Chưa qua đủ các kiểm chứng trên thì chưa tính là cài xong.

## Giới hạn cần biết

- **Không có API giữ phím.** cua-driver bấm phím và tổ hợp phím, nhưng không giữ một phím xuống trong thời gian tùy ý. Việc cần giữ phím (di chuyển nhân vật game, kéo giữ) cần một helper riêng dùng SendInput, chạy quyền cao nếu ứng dụng đích chạy quyền cao.
- Chưa tới 1.0, phát hành rất nhanh, phiên bản nhỏ có thể đổi hành vi. Ghim phiên bản, nâng cấp có kiểm chứng lại toàn bộ.
- Linux còn ở giai đoạn xem trước; Wayland gốc cần bật cờ riêng và có giới hạn theo compositor.
- Một số ứng dụng (game toàn màn hình, cửa sổ quyền cao) không nhận thao tác nền; khi đó phải xin phép người dùng dùng chuột thật ở tiền cảnh.
