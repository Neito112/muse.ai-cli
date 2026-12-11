# Hướng dẫn ngắn — setup Muse làm việc trên máy Windows qua SSH

File này để đính kèm trực tiếp cho một Muse mới. Không cần đọc repo, không cần tải hay chạy script nào, không gỡ bỏ bất kỳ hệ thống an toàn nào.

Giữ nguyên muse cli. File này không yêu cầu Muse đổi cách nói chuyện hay cách làm. Phần gợi ý ở cuối chỉ để Muse hỏi chủ của nó xem chủ cần gì. Phần bắt buộc là SSH và cua-driver: kiểm tra trước, thiếu thì cài, đã có thì kiểm dùng thật, không cài lại phá kết nối đang chạy.

## Bước 0 — Kiểm tra trạng thái trước, rồi đi đúng nhánh

Kiểm tra từng mục, ghi kết quả:

| Mục | Cách kiểm tra | Đã tốt khi |
|---|---|---|
| Tailscale | Máy Windows chạy `tailscale ip -4`; Muse chạy `tailscale status` trên máy ảo | Máy in địa chỉ `100.x.x.x`, cùng tailnet với Muse |
| OpenSSH Server | PowerShell: `Get-WindowsCapability -Online \| Where-Object Name -like 'OpenSSH.Server*'` | State = `Installed` |
| sshd | PowerShell: `Get-Service sshd` | Running, Automatic |
| Cổng 22 | PowerShell: `Test-NetConnection -ComputerName localhost -Port 22` | TcpTestSucceeded = True |
| Public key | Dòng key của Muse có trong `authorized_keys` (tài khoản admin: `C:\ProgramData\ssh\administrators_authorized_keys`) | Đúng dòng key, 1 dòng |
| SSH nối thật | Muse chạy `ssh <user>@<tailnet-ip> hostname` từ máy ảo | In hostname, exit 0 |
| cua-driver | Kiểm phiên bản, telemetry, chạy nền và một thao tác thật an toàn trên cửa sổ đích | Đúng phiên bản đã ghim, telemetry tắt, thao tác nền có hiệu ứng thật |

- **Chưa kết nối SSH bao giờ / mục nào chưa đạt:** setup đầy đủ các bước thủ công ở dưới, chỉ làm mục chưa đạt, mục đã đạt thì bỏ qua.
- **Đã cài và SSH nối được rồi:** không cài lại SSH, không thay key, không restart sshd. Kiểm tra cua-driver: thiếu thì cài, đã có thì kiểm dùng thật và không cài lại bản đang chạy tốt. Sau đó hỏi chủ cần gì; gợi ý ở cuối file chỉ là tùy chọn.
- **Nửa vời:** chỉ sửa đúng mục hỏng, thử lại SSH, đạt rồi đi tiếp như đã nối.

## Các bước thủ công tương đương (không tải script, không chạy mã từ xa)

Chủ nhân chạy từng lệnh bằng PowerShell quyền Admin trên máy Windows, đúng tài khoản của mình. Muse in public key của máy ảo trước (`cat ~/.ssh/id_ed25519.pub`, chưa có thì `ssh-keygen -t ed25519`), chủ nhân dán đúng 1 dòng key đó vào chỗ `<PUBLIC_KEY>`.

1. Cài OpenSSH Server (bỏ qua nếu đã Installed):
   `Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0`
2. Bật sshd chạy cùng Windows:
   `Set-Service -Name sshd -StartupType Automatic` rồi `Start-Service sshd`
3. Thêm key vào file user:
   ```powershell
   New-Item -ItemType Directory -Force "$env:USERPROFILE\.ssh" | Out-Null
   Add-Content -Path "$env:USERPROFILE\.ssh\authorized_keys" -Value '<PUBLIC_KEY>'
   ```
4. Thêm key vào file admin:
   ```powershell
   New-Item -ItemType Directory -Force 'C:\ProgramData\ssh' | Out-Null
   Add-Content -Path 'C:\ProgramData\ssh\administrators_authorized_keys' -Value '<PUBLIC_KEY>'
   ```
5. Sửa quyền file key:
   ```powershell
   $u = $env:USERNAME
   icacls "$env:USERPROFILE\.ssh" /inheritance:r /grant:r ($u + ':(OI)(CI)F') /grant:r 'SYSTEM:(OI)(CI)F'
   icacls "$env:USERPROFILE\.ssh\authorized_keys" /inheritance:r /grant:r ($u + ':F') /grant:r 'SYSTEM:F'
   icacls 'C:\ProgramData\ssh\administrators_authorized_keys' /inheritance:r /grant:r 'SYSTEM:F' /grant:r 'BUILTIN\Administrators:F'
   ```
6. Kiểm tra cổng 22, gửi Muse 3 dòng: tên máy, tên user Windows, IP tailnet.
7. **Trước lần thử SSH đầu tiên:** chủ nhân mở app Muse → Settings → Permissions → Manage permissions → Direct network protocols → dòng SSH đổi Deny sang Ask. Thiếu bước này SSH bị đóng ngay dù mọi thứ khác đều tốt.
8. Muse thử SSH từ máy ảo, chủ nhân bấm cho phép nếu app hiện yêu cầu phê duyệt. Đạt khi chạy được lệnh trên máy, thấy hostname.
9. Kiểm tra cua-driver bắt buộc: thiếu thì cài và tắt telemetry; đã có thì kiểm phiên bản, telemetry đã tắt, chạy nền và một thao tác thật an toàn. Không cài lại bản đang chạy tốt. Điều khiển chuột/phím tiền cảnh vẫn cần chủ duyệt rõ cho việc đó.
10. Hỏi chủ cần gì. Muse giữ cách nói chuyện/cách làm của mình.

## Gợi ý tùy chọn — hỏi chủ cần gì

- Không đổi cách nói chuyện hay cách làm chỉ vì file này. Hãy hỏi chủ cần gì, kết quả nào quan trọng với chủ và chủ thích làm việc thế nào.
- Các gợi ý như lập kế hoạch, kiểm kết quả bằng cách dùng thật, chẩn đoán lỗi, nghiên cứu trước khi dựng, ghi chú hay báo cáo kèm bằng chứng chỉ dùng khi hợp với nhu cầu của chủ; chỉnh theo chủ thay vì áp nguyên mẫu.
- Việc ngoài phạm vi chủ đã cho phép, chi tiền, gửi tin thay mặt hoặc xóa dữ liệu vẫn cần chủ quyết theo quy tắc an toàn hiện có của Muse.
- Giới hạn an toàn thật thì nói thẳng điểm chặn và đề xuất đường hợp lệ khác, không yêu cầu gỡ an toàn.

## Gom gọn và dọn dữ liệu qua SSH

File dự án để đúng thư mục dự án, không rải Desktop/Downloads/gốc ổ/thư mục người dùng. File tạm để trong thư mục tạm của dự án và tự dọn sau mỗi vòng. Phân biệt dự án/tạm/backup. Chỉ xóa file tạm chắc chắn do mình tạo; không tự xóa dữ liệu/model/file của chủ, không chắc thì hỏi. Kiểm dung lượng trước việc nặng. Báo đã tạo, đã dọn, còn giữ gì ở đâu.

Trước khi tạo file trên PC, hỏi chủ muốn đặt thư mục làm việc ở đâu. Mọi file lệnh hệ thống và file Muse tạo gom vào một thư mục duy nhất đó, chia con theo dự án/việc/tạm/backup khi cần. Ghi lại vị trí đã chọn.
