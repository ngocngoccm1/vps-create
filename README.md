# Telegram Bot Lab — Ubuntu 24.04 + Docker + GitHub Codespaces

**Tiếng Việt:** Một bộ khởi tạo để thử bot Telegram trên Linux, không cần thuê VPS. Codespaces cung cấp máy ảo Linux; Dev Container cung cấp môi trường Ubuntu 24.04. Docker Compose là lựa chọn thứ hai để chạy bot dưới dạng container riêng. **Không đảm bảo 24/7** và không vượt giới hạn GitHub Codespaces.

**English:** A reproducible Ubuntu 24.04 development environment for testing a simple Telegram bot. Codespaces is not a free always-on VPS.

## Cấu trúc

```text
.devcontainer/devcontainer.json  # Khai báo Dev Container cho Codespaces
.devcontainer/Dockerfile       # Ubuntu 24.04 + công cụ dev
Dockerfile                     # Ubuntu 24.04 tối giản cho bot
compose.yaml                   # Docker Compose service bot
bot/main.py                    # Bot mẫu, Python standard library
.env.example                   # Mẫu cấu hình, KHÔNG chứa token thật
scripts/check.sh               # Kiểm tra môi trường
```

## A. Tạo Codespace từ repo (đề xuất)

1. Tạo **private repository** mới trên GitHub. Giải nén bộ starter và upload **toàn bộ file, kể cả thư mục `.devcontainer`**; commit lên nhánh `main`.
2. Vào repository → **Code → Codespaces → Create codespace on main**. Chọn máy **2-core** nếu có.
3. Đợi VS Code trên trình duyệt mở ra. GitHub đọc `.devcontainer/devcontainer.json`, build Ubuntu 24.04 và tự chạy `scripts/check.sh`.
4. Mở **Terminal → New Terminal**; chạy:

```bash
cat /etc/os-release
bash scripts/check.sh
```

> Đây là **container Linux** bên trong hạ tầng Codespaces, không phải một VPS độc lập. Không cần mở SSH hoặc ngrok để dùng terminal.

## B. Tạo bot Telegram

1. Trong Telegram, mở `@BotFather`, gửi `/newbot`, tạo bot và lấy token.
2. Trên GitHub repo → **Settings → Secrets and variables → Codespaces → New repository secret**:
   - Name: `TELEGRAM_BOT_TOKEN`
   - Value: token của bot.
3. Tạo mới / restart Codespace để secret xuất hiện trong environment. **Không dán token vào README, code hoặc commit `.env`.**
4. Trong terminal Codespaces, chạy:

```bash
# Check only that the secret exists; do not print the token
[ -n "${TELEGRAM_BOT_TOKEN:-}" ] && echo 'Token configured' || echo 'Token missing'
python3 bot/main.py
```

5. Mở bot trong Telegram, thử `/start`, `/ping`, `/status`, `/job`.
6. Để dừng: `Ctrl+C`.

**Bảo vệ bot:** Sau lần chạy đầu, xem chat ID của bạn qua một bot tự tạo hỗ trợ hiển thị ID hoặc dùng API `getUpdates` với token trong môi trường riêng, rồi đặt thêm Codespaces secret `ALLOWED_CHAT_ID` (giá trị là số ID). Restart Codespace. Khi chưa đặt, bất kỳ ai biết username bot đều có thể gọi các lệnh mẫu (job mẫu chỉ tính tổng số).

## C. Chạy bot bằng Docker Compose (tùy chọn)

Dùng **một** cách chạy tại một thời điểm: hoặc `python3 bot/main.py` hoặc Compose, tránh `getUpdates` xung đột.

```bash
# Check Docker/Compose are available in this Codespace
docker version
docker compose version
# Codespaces secrets thường được inject thành biến môi trường
docker compose up -d --build
docker compose logs -f --tail=50
```

> Starter đã khai báo Dev Container feature `docker-outside-of-docker` để truy cập Docker daemon của Codespaces host. Nếu Docker không sẵn có do giới hạn môi trường, dùng cách B hoặc chạy Compose trên Linux host khác.

Các lệnh quản lý (khi Compose hoạt động):

```bash
docker compose ps
docker compose logs --tail=100
docker compose restart
docker compose down
```

Tùy chọn test trên máy Linux riêng: `cp .env.example .env`, thay token thật và `docker compose up -d --build`. File `.env` đã bị bỏ qua bởi `.gitignore`. Đừng upload `.env` lên GitHub.

## D. Kiểm tra lỗi

- **Token missing:** Xem secret `TELEGRAM_BOT_TOKEN`, restart Codespace. Không in token ra log.
- **409 Conflict:** Đang có một process polling khác hoặc webhook. Dừng bot cũ trước; nếu đã đăng ký webhook thì cần xóa webhook có chủ đích trước khi dùng polling.
- **Bot không trả lời:** Kiểm tra log Terminal, token, mạng và bot có đang chạy hay không.
- **Docker command fails:** Dùng chạy Python trực tiếp (B) hoặc cấu hình Docker Engine trên một host phù hợp.
- **Codespace stopped:** Bot cũng ngừng. `nohup`, `tmux` hoặc Docker restart policy **không** ngăn Codespaces bị dừng.

## E. Giới hạn, an toàn và chi phí

- Codespaces có giới hạn giờ compute/storage theo gói; máy chạy lâu có thể phát sinh phí nếu đã bật thanh toán.
- Idle timeout và giới hạn phiên chạy có thể dừng Codespace bất kể bot có hoạt động.
- `restart: unless-stopped` chỉ giúp Docker khởi động lại container **khi Docker host vẫn hoạt động**, không đánh thức Codespace đã dừng.
- Không cần `--privileged`, SSH root, noVNC hoặc ngrok cho Telegram long polling.
- Bot mẫu chỉ thực hiện một job minh họa ngắn, không nhận shell commands từ Telegram.
- Muốn 24/7 thực sự nên triển khai bản Dockerfile/Compose này trên VPS, VM Free Tier còn khả dụng, hoặc đổi sang kiến trúc webhook/serverless.

## F. Hướng phát triển

Thay logic trong `bot/main.py`, nhánh `elif text == "/job":` bằng tác vụ của bạn. Giữ token ở secret, giới hạn chat ID và kiểm soát thời gian chạy job để bot không bị nghẽn.

Nguồn tham khảo: [GitHub Codespaces](https://docs.github.com/en/codespaces) · [Dev Containers](https://containers.dev/) · [Telegram Bot API](https://core.telegram.org/bots/api) · [Repo tham khảo github-vps](https://github.com/l0n3m4n/github-vps)
