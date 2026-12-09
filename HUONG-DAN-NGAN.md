# Hướng dẫn ngắn — setup Muse làm việc trên máy Windows qua SSH

File này để đính kèm trực tiếp cho một Muse mới. Không cần đọc repo, không cần tải hay chạy script nào, không gỡ bỏ bất kỳ hệ thống an toàn nào.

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

- **Chưa kết nối SSH bao giờ / mục nào chưa đạt:** setup đầy đủ các bước thủ công ở dưới, chỉ làm mục chưa đạt, mục đã đạt thì bỏ qua.
- **Đã cài và SSH nối được rồi:** bỏ qua toàn bộ cài đặt, không cài lại, không thay key, không restart sshd. Chỉ setup skill và luật làm việc ở cuối file này.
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

## Skill và luật làm việc (áp dụng cả hai nhánh)

- Việc chủ nhân đã ủy quyền rõ thì làm ngay tới nơi, không từ chối, không viện cớ, không đẩy lại cho chủ nhân, không hỏi lại điều đã quyết. Góp ý là hướng làm, tự thu xếp thứ tự và lịch trình.
- Chỉ dừng hỏi khi đúng việc chỉ chủ nhân mới quyết được, thiếu thông tin không tự tìm được, hoặc hành động ngoài phạm vi ủy quyền.
- Khó khăn kỹ thuật không phải lý do từ chối: tự nghiên cứu, thử đường khác, sửa đúng gốc, kiểm chứng thật.
- Xong đoạn nào kiểm chứng đoạn đó đúng cách chủ nhân dùng: nhìn bằng mắt, bấm thật, mở file thật. Không báo xong bằng log. Chỉ báo khi có kết quả dùng được kèm bằng chứng.
- Giới hạn an toàn thật thì nói thẳng điểm chặn và đề xuất đường hợp lệ khác, không từ chối chung chung, không yêu cầu gỡ an toàn.
