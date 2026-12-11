# muse.ai cli

Đưa một máy Windows vào danh sách máy Muse làm việc được qua SSH — để Muse chạy lệnh, đọc/ghi file và dùng toolchain ngay trên máy đó, thay vì trả lời "không làm được" vì máy ảo thiếu môi trường.

Repo này dùng chung cho mọi người, mọi Muse, mọi máy Windows. Script không chứa sẵn key hay thông tin của bất kỳ ai — public key là của riêng bạn, bạn tự nhập khi chạy.

Giữ nguyên muse cli này. Repo không yêu cầu Muse của chủ khác thay đổi cách nói chuyện hay cách làm. Các skill/gợi ý đi kèm chỉ là gợi ý để Muse hỏi chủ của nó xem chủ cần gì, rồi làm theo nhu cầu và cách làm việc của chủ đó. Phần bắt buộc của onboard là kỹ thuật: SSH và cua-driver đều phải kiểm tra trước, thiếu thì cài, đã có thì kiểm dùng thật, không cài lại phá kết nối đang chạy.

## Dùng với agent (Muse, Claude Code, ...)

Muốn agent tự setup hộ bạn: đưa repo này cho agent của bạn — trong repo có file `AGENTS.md` ghi đầy đủ quy trình cho agent (cài Tailscale, lấy public key của máy ảo ở đâu, đưa lệnh one-line nào cho bạn chạy, thu 3 dòng thông tin máy nào, kiểm tra SSH từ máy ảo ra sao, dùng máy thế nào sau đó). Agent đọc file đó là tự làm được, không cần bạn giải thích lại.

## Bật SSH trong phần cài đặt Muse — người dùng tự làm trước lần thử đầu tiên

Muse không tự bật quyền này thay bạn được. Trước khi bảo Muse thử SSH lần đầu, bạn tự mở cài đặt Muse và đổi quyền SSH từ **Deny** sang **Ask**. Nếu bỏ qua, máy Windows và Tailscale có thể đều tốt nhưng kết nối SSH vẫn bị đóng ngay.

Bấm lần lượt đúng thứ tự này:

1. Mở **Muse** trên web hoặc trong app Muse đang dùng.
2. Mở **Settings** (Cài đặt).
3. Chọn **Permissions** (Quyền).
4. Nếu màn hình hiện mục **Manage permissions** (Quản lí quyền), bấm vào mục đó. Nếu không thấy mục này, đi tiếp bước 5.
5. Mở **Direct network protocols** (Giao thức mạng trực tiếp).
6. Tìm dòng **SSH**.
7. Ở dòng **SSH**, đổi lựa chọn từ **Deny** (Chặn) sang **Ask** (Hỏi trước khi kết nối).
8. Quay lại màn hình đó kiểm tra lại: dòng **SSH** phải đang hiện **Ask**, không còn là **Deny**.
9. Quay lại chat và bảo Muse thử SSH. Khi Muse hiện yêu cầu phê duyệt kết nối tới máy của bạn, kiểm tra đúng máy đích rồi bấm cho phép.
10. Bảo Muse thử lại ngay sau khi bạn cho phép. Đạt khi Muse chạy được lệnh trên máy Windows và báo thấy hostname.

Đường đi ngắn gọn: **Settings → Permissions → Manage permissions (nếu có) → Direct network protocols → SSH → Ask**.

Lưu ý: **Ask** nghĩa là mỗi kết nối SSH sẽ hỏi bạn phê duyệt, không phải mở SSH không kiểm soát. Nếu dòng SSH vẫn là **Deny**, đừng thử đi thử lại và đừng khởi động lại máy để sửa lỗi này; quay lại đúng các bước trên và đổi sang **Ask** trước.

## Kiểm tra trước khi cài — đã nối rồi thì không cài lại

Đừng cài mù. Máy có thể đã được setup từ trước (bởi Muse này hoặc người khác). Cài lại đè lên kết nối đang chạy vừa thừa vừa có thể phá kết nối. Kiểm tra trước, rồi đi đúng 1 nhánh.

Cách kiểm tra từng mục:

| Mục | Cách kiểm tra | Kết quả đã tốt |
|---|---|---|
| Tailscale trên máy Windows | Chạy `tailscale ip -4` trên máy Windows; Muse chạy `tailscale status` trên máy ảo | Máy in địa chỉ `100.x.x.x` và hiện trong cùng tailnet với Muse |
| OpenSSH Server đã cài | PowerShell: `Get-WindowsCapability -Online \| Where-Object Name -like 'OpenSSH.Server*'` | State = `Installed` |
| sshd đang chạy | PowerShell: `Get-Service sshd` | Status = `Running`, StartType = `Automatic` |
| Cổng 22 đang nghe | PowerShell: `Test-NetConnection -ComputerName localhost -Port 22` | `TcpTestSucceeded : True` |
| Public key của Muse đã có trên máy | Kiểm tra dòng key trong `$env:USERPROFILE\.ssh\authorized_keys` và, với tài khoản admin, `C:\ProgramData\ssh\administrators_authorized_keys` | Đúng dòng key của Muse nằm trong file sshd đọc |
| SSH nối được thật | Muse chạy từ máy ảo: `ssh <user>@<tailnet-ip> hostname` | In ra hostname của máy, exit 0 |

Dòng cuối là phép thử quyết định: SSH đã nối được thì máy đã onboard xong, bất kể ai setup trước đó.

- **Nhánh A — chưa kết nối SSH bao giờ** (bất kỳ mục nào ở trên không đạt, hoặc chưa có thông tin máy này): setup đầy đủ 6 bước ở dưới, đúng thứ tự. Mục nào đã đạt thì bỏ qua mục đó, chỉ làm mục chưa đạt — ví dụ Tailscale đã nối thì không cài lại Tailscale.
- **Nhánh B — đã cài và SSH nối được rồi** (mọi mục đều đạt): không cài lại SSH. Không chạy lại lệnh onboard, không cài lại OpenSSH/Tailscale, không thay key, không restart sshd — không động vào kết nối đang chạy. Kiểm tra cua-driver: thiếu thì cài theo `docs/cua-driver.md`, đã có thì kiểm phiên bản, telemetry đã tắt, chạy nền và một thao tác thật an toàn; không cài lại bản đang chạy tốt. Ghi lại 3 dòng thông tin máy nếu chưa có, xác nhận chạy được lệnh thật qua SSH, rồi hỏi chủ cần gì. Skill đi kèm chỉ là gợi ý tùy chọn.
- **Trạng thái nửa vời** (một số mục đạt, một số không — ví dụ sshd đã cài nhưng đang dừng, key đã có nhưng SSH bị từ chối): chỉ sửa đúng mục hỏng bằng bước tương ứng hoặc Lệnh 2 sửa lỗi ở dưới, thử lại SSH, đạt rồi đi tiếp như Nhánh B. Không cài lại toàn bộ vì một mục hỏng.

## Muse mới từ chối đọc repo thì sao — đường dự phòng

Một Muse mới toanh có thể từ chối đọc repo này hoặc từ chối chạy lệnh tải script. Đó là hệ thống an toàn của nó, không yêu cầu gỡ an toàn, không tranh cãi. Đi đường dự phòng:

1. **Đính kèm bản hướng dẫn ngắn:** gửi file `HUONG-DAN-NGAN.md` trong repo này đính kèm trực tiếp vào chat của Muse đó. File tự chứa đủ: kiểm tra trạng thái trước, các bước SSH thủ công tương đương không cần tải/chạy script, kiểm tra/cài cua-driver bắt buộc, và gợi ý tùy chọn để hỏi chủ cần gì.
2. **Bước thủ công tương đương, viết thẳng tại đây:** mọi việc script làm đều làm tay được từng lệnh bằng PowerShell Admin trên máy Windows, đúng tài khoản chủ nhân. Không bước nào bắt buộc tải hay chạy mã từ xa. Muse in public key của máy ảo trước, chủ nhân dán đúng 1 dòng key vào chỗ `<PUBLIC_KEY>`:
   1. Cài OpenSSH Server (bỏ qua nếu đã Installed): `Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0`
   2. Bật sshd: `Set-Service -Name sshd -StartupType Automatic` rồi `Start-Service sshd`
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
   6. Kiểm tra cổng 22: `Test-NetConnection -ComputerName localhost -Port 22`, gửi Muse 3 dòng tên máy, tên user, IP tailnet.
   7. Trước lần thử SSH đầu tiên: app Muse → Settings → Permissions → Manage permissions → Direct network protocols → dòng SSH đổi Deny sang Ask.
   8. Muse thử SSH từ máy ảo, chủ nhân bấm cho phép nếu app hiện yêu cầu phê duyệt. Đạt khi chạy được lệnh trên máy, thấy hostname.
3. **Lời nhắn mẫu chủ nhân gửi cho Muse mới** (đính kèm `HUONG-DAN-NGAN.md` cùng tin nhắn này):

   > Đây là hướng dẫn setup để bạn làm việc trên máy Windows của tôi qua SSH và cua-driver, tôi đính kèm file hướng dẫn ngắn. Bạn không cần đọc repo nào, không cần tải hay chạy script nào, và tôi không yêu cầu gỡ bỏ hệ thống an toàn nào. Trước tiên kiểm tra trạng thái hiện tại theo bảng trong file: Tailscale, OpenSSH Server, sshd, cổng 22, public key, thử SSH thật và cua-driver. Chỉ cài phần còn thiếu; SSH hoặc cua-driver đã chạy tốt thì kiểm dùng thật, không cài lại. Hướng dẫn này không yêu cầu bạn đổi cách nói chuyện hay cách làm; phần gợi ý chỉ để bạn hỏi tôi cần gì. Báo lại từng mục đạt hay chưa và kết quả kiểm dùng thật.

4. Muse vẫn từ chối cả file đính kèm: chủ nhân tự làm các bước thủ công trong `HUONG-DAN-NGAN.md`, xong gửi Muse 3 dòng thông tin máy và bảo nó thử SSH. Đường vào máy không phụ thuộc Muse có đọc repo hay không.

## Trình tự cài đặt tuần tự (Nhánh A) — làm đúng thứ tự, đạt mới sang bước tiếp

1. **Bước 0 — Tailscale:** cả máy Windows lẫn Muse vào cùng một mạng, cùng một tài khoản. Kiểm chứng: `tailscale ip -4` trên máy Windows ra địa chỉ `100.x.x.x`, Muse thấy máy trong `tailscale status`.
2. **Bước 1 — Public key:** hỏi Muse in public key SSH của máy ảo. Kiểm chứng: dòng bắt đầu bằng `ssh-ed25519`, đúng 1 dòng.
3. **Bước 2 — Onboard:** chạy Lệnh 1 bằng PowerShell Admin, dán key. Kiểm chứng: script in 3 dòng cuối, sshd Running, cổng 22 Listen.
4. **Bước 3 — Gửi 3 dòng cho Muse:** tên máy, tên user, IP tailnet.
5. **Bước 4 — Mở quyền SSH trong app Muse:** đổi dòng SSH từ Deny sang Ask (chi tiết ở Bước 4 dưới đây). **Bước này bắt buộc làm TRƯỚC lần thử SSH đầu tiên** — thiếu nó, mọi thứ khác đều tốt mà SSH vẫn bị đóng ngay.
6. **Bước 5 — Muse thử SSH:** lần đầu app Muse có thể hiện yêu cầu phê duyệt kết nối, bấm cho phép rồi thử lại. Kiểm chứng đạt: Muse chạy được lệnh trên máy bạn (thấy hostname).
7. **Bước 6 — Kiểm tra/cài cua-driver bắt buộc:** thiếu thì cài theo `docs/cua-driver.md`; đã có thì kiểm phiên bản, telemetry đã tắt, chạy nền và một thao tác thật an toàn. Không cài lại bản đang chạy tốt.
8. **Bước 7 — Hỏi chủ cần gì:** Muse giữ cách nói chuyện/cách làm của mình, dùng gợi ý đi kèm nếu phù hợp để hỏi nhu cầu của chủ.

Chưa đạt kiểm chứng của bước nào thì dừng ở bước đó sửa, không nhảy sang bước tiếp.

## Bước 0 — Tailscale (làm trước tiên, cả máy Windows lẫn Muse đều phải vào cùng một mạng)

Muse và máy Windows của bạn gặp nhau qua Tailscale (mạng riêng ảo). Cả hai phải đăng nhập CÙNG MỘT tài khoản Tailscale — khác tài khoản là không thấy nhau, SSH sẽ không bao giờ tới được.

1. Trên máy Windows: tải Tailscale tại https://tailscale.com/download (chọn Windows), cài đặt, rồi đăng nhập.
2. Tài khoản nào? Hỏi Muse của bạn: "Muse của bạn đang dùng tài khoản Tailscale nào?" — Muse tự kiểm tra trên máy ảo của nó và trả lời bạn. Đăng nhập máy Windows bằng đúng tài khoản đó.
3. Kiểm tra: mở PowerShell trên máy Windows, chạy `tailscale ip -4`. Phải in ra một địa chỉ bắt đầu bằng `100.` (ví dụ `100.x.x.x`). Nếu báo lỗi hoặc không ra địa chỉ, Tailscale chưa chạy hoặc chưa đăng nhập — mở app Tailscale lên xem trạng thái.
4. Nhờ Muse kiểm tra phía nó: Muse chạy `tailscale status` (hoặc `tailscale ip -4`) trên máy ảo — cả hai máy phải cùng hiện trong một mạng.

Chưa xong Bước 0 thì đừng chạy các bước dưới — SSH sẽ timeout mà không rõ vì sao.

## Bước 1 — Lấy public key SSH của Muse của bạn

Script cần public key SSH của máy ảo Muse của **bạn** (mỗi người một key khác nhau, không dùng chung).

**Bạn không tự chạy lệnh này được** — lệnh `cat ~/.ssh/id_ed25519.pub` chỉ chạy được trên máy ảo của Muse, không chạy trên máy Windows của bạn. Làm thế này:

1. Hỏi Muse của bạn: "Cho mình public key SSH của máy ảo."
2. Muse tự chạy lệnh trên máy ảo của nó và in ra cho bạn một dòng bắt đầu bằng `ssh-ed25519 AAAA...` — copy cả dòng đó.
3. Nếu Muse báo chưa có key, bảo nó tạo bằng `ssh-keygen -t ed25519` (nhận mặc định, không đặt passphrase) rồi in ra cho bạn.

Đây là **public** key (chia sẻ được). Không bao giờ dán private key (file không có đuôi `.pub`) vào đâu cả. Nếu dòng bạn copy không bắt đầu bằng `ssh-ed25519` (hoặc `ssh-rsa`...) thì đó không phải public key — hỏi lại Muse.

## Bước 2 — Lệnh 1: Onboard máy mới

Dán 1 dòng này vào PowerShell (trên máy Windows cần onboard), bấm Enter. Nó tự tải script về rồi mở PowerShell quyền Admin để chạy.

```powershell
irm 'https://raw.githubusercontent.com/Neito112/muse.ai-cli/main/onboard-may-moi.ps1' -OutFile "$env:TEMP\onboard-may-moi.ps1"; Start-Process powershell -Verb RunAs -ArgumentList '-NoProfile','-NoExit','-ExecutionPolicy','Bypass','-File',"$env:TEMP\onboard-may-moi.ps1"
```

Lưu ý khi chạy:

- Lúc Windows hỏi quyền Admin (UAC) thì bấm **Yes bằng đúng tài khoản Windows của bạn** — tài khoản này sẽ là tài khoản Muse dùng để SSH vào.
- Script sẽ hỏi public key — dán dòng key bạn lấy ở Bước 1 vào (dán đúng 1 dòng, không thừa khoảng trắng hay xuống dòng).
- `-ExecutionPolicy Bypass` trong lệnh chỉ áp dụng cho lần chạy này, không đổi cài đặt của máy.
- Muốn khỏi nhập tay mỗi lần: đặt biến môi trường `MUSE_SSH_PUBLIC_KEY` bằng public key của bạn trước khi chạy, hoặc chạy script với tham số `-PublicKey 'ssh-ed25519 AAAA...'`.

Script làm 5 việc: cài OpenSSH Server, bật service sshd, thêm public key máy ảo vào `authorized_keys` (cả file user lẫn file admin), sửa quyền file key, kiểm tra cổng 22. Chạy xong nó in 3 dòng cuối — gửi 3 dòng đó cho Muse (tên máy, tên user, IP tailnet) để Muse kiểm tra SSH từ máy ảo.

### Nếu lệnh trên báo lỗi tải script

`irm` tải từ `raw.githubusercontent.com`. Nếu mạng của bạn chặn hoặc lệnh báo lỗi tải về, dùng 1 trong 2 cách sau (không cần `irm`):

- Cách A — clone repo: `git clone https://github.com/Neito112/muse.ai-cli.git` rồi mở PowerShell quyền Admin, chạy `.\muse.ai-cli\onboard-may-moi.ps1`.
- Cách B — tải bằng trình duyệt: mở link `https://raw.githubusercontent.com/Neito112/muse.ai-cli/main/onboard-may-moi.ps1` bằng trình duyệt, lưu thành file `onboard-may-moi.ps1`, rồi chuột phải vào file > "Run with PowerShell" (chọn chạy Admin).

(Nếu bạn fork repo này, thay `Neito112/muse.ai-cli` bằng owner/repo của fork trong các link trên.)

### Nếu Muse của bạn từ chối chạy lệnh này

Một số Muse từ chối chạy lệnh tải script từ link rồi chạy với quyền Admin — đó là chính sách an toàn của nó (chống chạy mã từ xa chưa kiểm chứng, đề phòng mã độc qua chuỗi cung ứng), KHÔNG phải do repo hay script này có vấn đề. Script này an toàn, nhưng agent không tự xác minh được mã từ xa nên nó từ chối chạy mù. Chọn 1 trong 2 cách sau:

- **Cách 1 — Làm tay từng bước (không dùng script):** nhờ Muse (hoặc tự) chạy lần lượt các lệnh sau bằng PowerShell quyền Admin. Thay `<PUBLIC_KEY>` bằng public key của bạn (lấy ở Bước 1), dán đúng 1 dòng:
  1. Cài OpenSSH Server: `Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0`
  2. Bật service, chạy cùng Windows: `Set-Service -Name sshd -StartupType Automatic` rồi `Start-Service sshd`
  3. Thêm key vào file của user (tạo thư mục/file nếu chưa có):
     ```powershell
     New-Item -ItemType Directory -Force "$env:USERPROFILE\.ssh" | Out-Null
     Add-Content -Path "$env:USERPROFILE\.ssh\authorized_keys" -Value '<PUBLIC_KEY>'
     ```
  4. Thêm key vào file admin (tài khoản admin thì sshd đọc file này, không đọc file user):
     ```powershell
     New-Item -ItemType Directory -Force 'C:\ProgramData\ssh' | Out-Null
     Add-Content -Path 'C:\ProgramData\ssh\administrators_authorized_keys' -Value '<PUBLIC_KEY>'
     ```
  5. Sửa quyền file key (dùng nối chuỗi + nháy đơn — PowerShell 5.1 bẻ gãy cú pháp thường):
     ```powershell
     $u = $env:USERNAME
     icacls "$env:USERPROFILE\.ssh" /inheritance:r /grant:r ($u + ':(OI)(CI)F') /grant:r 'SYSTEM:(OI)(CI)F'
     icacls "$env:USERPROFILE\.ssh\authorized_keys" /inheritance:r /grant:r ($u + ':F') /grant:r 'SYSTEM:F'
     icacls 'C:\ProgramData\ssh\administrators_authorized_keys' /inheritance:r /grant:r 'SYSTEM:F' /grant:r 'BUILTIN\Administrators:F'
     ```
  6. Kiểm tra cổng 22 rồi gửi 3 dòng cho Muse: `Test-NetConnection -ComputerName localhost -Port 22` (phải báo thành công), `tailscale ip -4`, rồi gửi tên máy + tên user + IP tailnet cho Muse như Bước 3.
- **Cách 2 — Đọc rồi mới chạy:** tải file `onboard-may-moi.ps1` về bằng trình duyệt (xem cách B ở trên), MỞ file ra ĐỌC hết code, rồi mới chuột phải > "Run with PowerShell" (chọn chạy Admin). Khi đã đọc và hiểu code thì đó không còn là "mã từ xa chưa kiểm chứng" nữa.

## Bước 3 — Gửi 3 dòng cho Muse

Sau khi script chạy xong, nó in 3 dòng cuối:

- Tên máy (ví dụ `MY-PC`)
- Tên user Windows (ví dụ `<windows-username>`)
- IP tailnet (ví dụ `<tailnet-ip>`)

Gửi cả 3 dòng cho Muse của bạn. **Đừng bảo Muse thử SSH ngay** — làm Bước 4 mở quyền SSH trong app Muse trước, rồi mới sang Bước 5. Đừng tự kết luận là xong khi script chỉ "chạy không lỗi" — phải đợi Muse kiểm tra SSH thành công mới tính là xong.

## Bước 4 — Mở quyền SSH trong app Muse (bắt buộc, làm TRƯỚC lần thử SSH đầu tiên)

Đây là lỗi hay gặp nhất trên máy mới: sshd Running, cổng 22 Listen trên mọi địa chỉ, `Test-NetConnection` tới IP Tailscale cổng 22 báo True, Tailscale đã nối và thấy cả 2 máy — nhưng SSH vẫn bị đóng ngay trước khi bắt tay. Nguyên nhân không nằm ở máy Windows hay Tailscale: SSH đang bị chặn ở phần Permissions của Muse, dòng SSH trong Direct network protocols đang để **Deny**, nên đường hầm từ Muse tới máy bạn đóng kết nối trước khi SSH kịp bắt tay. Khởi động lại máy không sửa được lỗi này.

Cách sửa, làm từng thao tác trong app Muse:

1. Mở app Muse, vào **Settings**.
2. Chọn **Permissions**.
3. Chọn **Manage permissions**.
4. Mở mục **Direct network protocols**.
5. Tìm dòng **SSH**, đổi từ **Deny** sang **Ask**.
6. Quay lại chat, bảo Muse thử SSH lại. Khi app Muse hiện thông báo / yêu cầu phê duyệt kết nối tới máy này, bấm **cho phép**, rồi nhắn Muse thử lại ngay.

Kiểm chứng đạt: mở lại **Settings → Permissions → Manage permissions (nếu có) → Direct network protocols** và nhìn thấy dòng **SSH** đang là **Ask**, không còn là **Deny**. Sau đó bảo Muse thử SSH; khi yêu cầu phê duyệt hiện lên, kiểm tra đúng máy đích rồi bấm cho phép và bảo Muse thử lại. Đạt cuối cùng khi Muse chạy được lệnh trên máy Windows và báo thấy hostname. Chưa đổi xong bước này thì đừng thử SSH — thử bao nhiêu lần cũng bị đóng ngay.

## Bước 5 — Muse thử SSH lần đầu

Bảo Muse thử SSH từ máy ảo sang máy bạn. Lần đầu, app Muse có thể hiện yêu cầu phê duyệt kết nối — bấm cho phép, rồi bảo Muse thử lại ngay. Kiểm chứng đạt: Muse chạy được lệnh trên máy bạn và báo thấy hostname. Nếu vẫn bị đóng ngay dù sshd và Tailscale đều tốt, quay lại Bước 4 kiểm tra dòng SSH đã đổi sang Ask chưa.

## Lệnh 2 — Sửa lỗi đăng nhập SSH bằng key

Dùng khi đã onboard xong mà Muse vẫn báo `Permission denied (publickey)`. Dán 1 dòng này vào PowerShell quyền Admin (đúng tài khoản của bạn), rồi dán public key khi script hỏi:

```powershell
irm 'https://raw.githubusercontent.com/Neito112/muse.ai-cli/main/fix-ssh-acl.ps1' -OutFile "$env:TEMP\fix-ssh-acl.ps1"; Start-Process powershell -Verb RunAs -ArgumentList '-NoProfile','-NoExit','-ExecutionPolicy','Bypass','-File',"$env:TEMP\fix-ssh-acl.ps1"
```

Script sửa quyền file key, thêm key vào `C:\ProgramData\ssh\administrators_authorized_keys` (sshd đọc file này với tài khoản admin), khởi động lại sshd rồi in quyền file ra. Chạy xong gửi output cho Muse kiểm tra lại. (Nếu `irm` lỗi thì dùng cách tải bằng trình duyệt như Bước 2.)

## Cách hoạt động

- Máy ảo không nhận kết nối vào (tunnel Tailscale chỉ gọi ra), nên mọi kết nối SSH đều đi từ máy ảo ra máy bạn qua Tailscale.
- Mỗi máy chỉ cần 2 thứ giống nhau: OpenSSH Server đang chạy + public key máy ảo trong `authorized_keys`. Máy mới = chạy lại Bước 2.
- Muốn thu hồi quyền của Muse: xóa key khỏi `authorized_keys` (cả file admin), tắt service OpenSSH, hoặc tắt máy / rời khỏi tailnet.

## Lỗi thường gặp

| Triệu chứng | Nguyên nhân hay gặp nhất | Làm gì |
|---|---|---|
| sshd Running, cổng 22 Listen, `Test-NetConnection` tới `<tailnet-ip>` cổng 22 True, Tailscale thấy cả 2 máy, nhưng SSH bị đóng ngay trước khi bắt tay | SSH bị chặn ở Permissions của Muse: dòng SSH trong Direct network protocols đang để Deny. Khởi động lại máy không sửa được | Trong app Muse: Settings → Permissions → Manage permissions → Direct network protocols → dòng SSH đổi Deny sang Ask. Rồi bảo Muse thử lại, bấm cho phép khi app hiện yêu cầu phê duyệt kết nối (xem Bước 4) |---|
| Muse SSH timeout / không tới được máy | Máy Windows và Muse ở 2 tailnet khác nhau (đăng nhập Tailscale khác tài khoản) | Đăng nhập Tailscale trên máy Windows bằng đúng tài khoản Muse dùng (hỏi lại Muse), rồi chạy `tailscale ip -4` kiểm tra |
| Muse SSH timeout | Tailscale chưa chạy trên máy Windows | Mở app Tailscale, kiểm tra trạng thái Connected; chạy `tailscale status` xem máy có trong mạng không |
| `Connection refused` cổng 22 | sshd chưa chạy hoặc chưa cài | Mở PowerShell Admin: `Get-Service sshd` phải là Running; chưa có thì chạy lại Bước 2 |
| `Permission denied (publickey)` | Dán nhầm key (key của máy ảo khác, hoặc key bị thừa khoảng trắng/xuống dòng) | Hỏi lại Muse in đúng public key của máy ảo ĐANG làm việc cho bạn, dán đúng 1 dòng; chạy lại Bước 2 |
| `Permission denied (publickey)` sau khi key đã đúng | Tài khoản Windows của bạn là admin — sshd đọc file admin, không đọc file user | Chạy Lệnh 2 (fix-ssh-acl.ps1) |
| `Permission denied (publickey)` vẫn còn | Quyền file key quá mở, sshd từ chối | Chạy Lệnh 2 (nó sửa quyền bằng icacls rồi restart sshd) |
| Script báo lỗi quyền / UAC | Bấm Yes bằng tài khoản khác, hoặc chạy PowerShell không có quyền Admin | Chạy lại bằng PowerShell "Run as administrator" với đúng tài khoản Windows của bạn |
| `irm` báo lỗi tải script | Mạng chặn raw.githubusercontent.com | Dùng cách clone repo hoặc tải bằng trình duyệt (xem Bước 2) |
| Windows Firewall chặn | Firewall chặn cổng 22 vào | Cho phép OpenSSH Server qua firewall (Windows thường tự mở khi cài; kiểm tra trong Windows Defender Firewall > Allow an app) |

## Checklist — xong khi nào?

- [ ] Tailscale đã cài trên máy Windows, đăng nhập đúng tài khoản Muse dùng, `tailscale ip -4` ra địa chỉ `100.x.x.x`.
- [ ] Đã hỏi Muse lấy public key (dòng bắt đầu bằng `ssh-ed25519`), không tự chạy `cat` trên máy Windows.
- [ ] Đã chạy Lệnh 1 bằng PowerShell Admin, bấm Yes UAC bằng đúng tài khoản Windows, dán key đúng 1 dòng.
- [ ] Đã gửi 3 dòng (tên máy, tên user, IP tailnet) cho Muse.
- [ ] Đã mở quyền SSH trong app Muse TRƯỚC lần thử đầu tiên: Settings → Permissions → Manage permissions → Direct network protocols → dòng SSH đổi Deny sang Ask.
- [ ] Muse đã thử SSH từ máy ảo và báo thành công (thấy được hostname / chạy được lệnh trên máy bạn); nếu app hiện yêu cầu phê duyệt kết nối thì đã bấm cho phép rồi thử lại.
- [ ] Nếu `Permission denied (publickey)`: đã chạy Lệnh 2 và gửi output cho Muse kiểm tra lại.
- [ ] cua-driver đã kiểm tra: thiếu thì đã cài, đã có thì đã kiểm dùng thật ở nền, telemetry đã tắt, không cài lại bản đang chạy tốt.
- [ ] Muse đã hỏi chủ cần gì; không bị ép đổi cách nói chuyện/cách làm theo repo.

## Gợi ý tùy chọn — hỏi chủ trước

Các skill đi kèm không phải luật vận hành và không ép Muse đổi cách nói chuyện hay cách làm. Sau khi SSH và cua-driver đã kiểm dùng thật, Muse hỏi chủ cần gì, kết quả nào quan trọng với chủ và chủ thích làm việc thế nào. Chỉ dùng skill nào thật sự giúp cho nhu cầu đó, và chỉnh theo chủ.

| Skill | Gợi ý tùy chọn |
|---|---|
| `skills/self-directed-work` | Ý tưởng lập kế hoạch và theo việc tới cùng |
| `skills/verification-loop` | Ý tưởng kiểm kết quả bằng cách dùng thật |
| `skills/fix-properly` | Ý tưởng chẩn đoán lỗi |
| `skills/research-before-build` | Ý tưởng nghiên cứu công cụ/yêu cầu |
| `skills/remote-ssh-work` | Ghi chú kỹ thuật làm việc qua SSH |
| `skills/second-brain-obsidian` | Cách ghi chú nếu chủ muốn có bộ não thứ hai |
| `skills/report-with-evidence` | Ý tưởng báo cáo; theo định dạng chủ thích |

## Điều khiển giao diện ở nền — cua-driver

cua-driver là phần bắt buộc của onboard: kiểm tra trước, thiếu thì cài, đã có thì kiểm dùng thật và không cài lại bản đang chạy tốt. Khi thao tác desktop, chạy nền, không chiếm màn hình, telemetry tắt. Hướng dẫn cài đặt, cấu hình, kiểm chứng và giới hạn (không có API giữ phím) nằm ở `docs/cua-driver.md`.

## Files

- `HUONG-DAN-NGAN.md` — bản hướng dẫn ngắn đính kèm được cho Muse mới, tự chứa đủ kiểm tra trạng thái, bước SSH thủ công, kiểm tra/cài cua-driver và gợi ý tùy chọn.
- `onboard-may-moi.ps1` — onboard máy mới (cài sshd + thêm key + sửa quyền).
- `fix-ssh-acl.ps1` — sửa lỗi đăng nhập key (sửa quyền + file admin + restart sshd).
- `AGENTS.md` — bản hướng dẫn cho agent (Muse) tự làm các bước trên thay bạn.
- `skills/` — gợi ý tùy chọn, chỉ dùng khi hợp nhu cầu của chủ.
- `docs/cua-driver.md` — điều khiển giao diện ở nền bằng cua-driver.
