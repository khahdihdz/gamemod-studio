# GameMod Studio

Nền tảng Việt hóa và xử lý tài nguyên game theo mô hình Cloudflare Pages + VPS.

## Thành phần hiện có
- `frontend/`: giao diện web tiếng Việt (Bootstrap 5).
- `backend/`: FastAPI upload, phân tích archive, dịch chuỗi qua Muse2API, xuất ZIP.
- `deploy/`: Dockerfile và Docker Compose cho VPS.
- `backend/.env.example`: cấu hình backend mẫu.

## Chạy backend
```bash
cd backend
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Sửa MUSE_API_KEY, MUSE_MODEL, CORS_ORIGINS trong .env
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Health check: `GET /api/health`.

## Muse2API
Mặc định base URL: `https://museapi.salehot.io.vn/v1`.
Cấu hình `MUSE_API_KEY` và `MUSE_MODEL` ở VPS. Model phải là model mà Muse2API của bạn hỗ trợ. Không đặt API key trong frontend.

## Deploy Docker
Từ thư mục gốc:
```bash
cp backend/.env.example backend/.env
# Điền secrets và domain Pages
docker compose -f deploy/docker-compose.yml up -d --build
```

## Cloudflare Pages
Deploy thư mục `frontend/` dưới dạng static site, không cần build command. Backend cần HTTPS và CORS allowlist đúng domain Pages.

## Trạng thái hỗ trợ (MVP)
- ZIP/JAR: giải nén an toàn cơ bản, quét và dịch chuỗi văn bản phổ biến, xuất ZIP.
- APK: endpoint hiện thông báo cần cài/viết Apktool adapter; chưa build hoặc ký APK.
- Unity: chỉ xử lý archive ZIP thông thường; chưa giải mã AssetBundle/SerializedFile.
- PC EXE: chỉ nhận upload; không thực thi binary. Hãy cung cấp thư mục Data/archive riêng để xử lý.
- Font patch: chưa có engine patch font atlas/glyph tự động.

Đây là MVP kỹ thuật, không phải công cụ mod toàn diện. Cần adapter riêng theo engine/định dạng. Chỉ chỉnh sửa game bạn sở hữu hoặc được phép kiểm thử.
