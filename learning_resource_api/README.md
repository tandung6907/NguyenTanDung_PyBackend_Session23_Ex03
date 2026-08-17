# Learning Resource API

## 1. Bối cảnh

API quản lý tài nguyên học tập cho trung tâm đào tạo.

Hệ thống sử dụng FastAPI, JWT, Dependency, Middleware và CORS.

Dữ liệu được lưu bằng dictionary/list theo đúng phạm vi bài tập.

## 2. Vai trò

User:

- Xem danh sách tài nguyên đã xuất bản.
- Xem chi tiết tài nguyên đã xuất bản.
- Xem thông tin tài khoản hiện tại.

Admin:

- Xem tài nguyên đã xuất bản và chưa xuất bản.
- Thêm tài nguyên.
- Publish tài nguyên.
- Xóa tài nguyên.

## 3. Input/Output API

| API | Input | Kiểu | Output thành công | Lỗi |
|---|---|---|---|---|
| POST /auth/login | username, password | string | JWT | 401, 403, 422 |
| GET /users/me | Bearer token | JWT | UserResponse | 401, 403 |
| GET /resources | Bearer token | JWT | list Resource | 401 |
| GET /resources/{resource_id} | resource_id, token | int, JWT | Resource | 401, 404 |
| POST /resources | title, description, url, token | string, URL, JWT | Resource | 401, 403, 422 |
| PATCH /resources/{resource_id}/publish | resource_id, token | int, JWT | PublishResponse | 401, 403, 404 |
| DELETE /resources/{resource_id} | resource_id, token | int, JWT | 204 | 401, 403, 404 |
| GET /health | none | none | health status | none |

## 4. JWT

Sau khi đăng nhập thành công, API tạo JWT chứa:

- sub: username
- role: role tại thời điểm đăng nhập
- exp: thời điểm hết hạn

Current User Dependency giải mã JWT bằng SECRET_KEY.

Dependency không tin tưởng role trong token một cách tuyệt đối. Sau khi lấy username từ sub, hệ thống tìm lại user trong dictionary và lấy role hiện tại từ dữ liệu hệ thống.

Vì vậy nếu user được cấp token khi đang hoạt động rồi sau đó bị khóa, request tiếp theo sẽ trả về 403.

Nếu token chứa role `super_admin` nhưng dữ liệu hệ thống xác định user là `user`, dependency vẫn trả về user và không cấp quyền Admin.

## 5. Current User

Luồng:

1. Lấy Bearer token từ Authorization header.
2. Không có token thì 401.
3. Decode JWT.
4. Token sai chữ ký thì 401.
5. Token hết hạn thì 401.
6. Kiểm tra sub.
7. Tìm user trong dữ liệu hệ thống.
8. User không tồn tại thì 401.
9. User bị khóa thì 403.
10. Trả về user hiện tại.

## 6. Phân quyền

`require_admin` được tách thành dependency riêng.

Các endpoint:

- POST /resources
- PATCH /resources/{resource_id}/publish
- DELETE /resources/{resource_id}

đều sử dụng `Depends(require_admin)`.

User đăng nhập nhưng gọi các endpoint này sẽ nhận 403.

## 7. Quy tắc tài nguyên

User:

```text
is_published == true
```

Admin:

```text
all resources
```

Nếu User truy cập resource chưa publish, API trả 404 thay vì 403 để không làm lộ sự tồn tại của tài nguyên nội bộ.

Nếu resource không tồn tại, API cũng trả 404.

## 8. Middleware

RequestMiddleware thực hiện:

1. Tạo UUID request ID.
2. Ghi thời điểm bắt đầu.
3. Cho request đi tiếp.
4. Đo thời gian xử lý.
5. Thêm X-Request-ID.
6. Thêm X-Process-Time.
7. Log request ID, method, path, status và process time.

Middleware không tự kiểm tra Authorization.

Do đó:

- /health hoạt động public.
- /auth/login hoạt động public.
- OPTIONS không bị yêu cầu JWT.

## 9. CORS

Cho phép:

```text
http://localhost:3000
http://localhost:5173
```

Cho phép:

- GET
- POST
- PATCH
- DELETE
- OPTIONS

Cho phép header:

- Authorization
- Content-Type

Không sử dụng `allow_origins=["*"]`.

## 10. Luồng đăng nhập

```text
Frontend
   ↓
POST /auth/login
   ↓
Validate input
   ↓
Tìm username
   ↓
Kiểm tra password
   ↓
Kiểm tra is_active
   ↓
Tạo JWT
   ↓
Response access_token
```

## 11. Luồng current user

```text
Request
   ↓
Authorization: Bearer token
   ↓
get_current_user
   ↓
Decode JWT
   ↓
Kiểm tra exp
   ↓
Kiểm tra sub
   ↓
Tìm user trong hệ thống
   ↓
Kiểm tra is_active
   ↓
Current User
```

## 12. Luồng Admin

```text
Request
   ↓
get_current_user
   ↓
require_admin
   ↓
current_user["role"] == "admin"?
   ↓
Có → Endpoint
Không → 403
```

## 13. Luồng Middleware

```text
Request
   ↓
CORS Middleware
   ↓
Request Middleware
   ↓
Router
   ↓
Dependency
   ↓
Service
   ↓
Response
   ↓
X-Request-ID
X-Process-Time
```

## 14. Luồng OPTIONS

```text
Browser
   ↓
OPTIONS request
   ↓
CORS Middleware
   ↓
Kiểm tra Origin
   ↓
Origin hợp lệ
   ↓
CORS response
```

OPTIONS không đi qua yêu cầu JWT của các endpoint nghiệp vụ.

## 15. Phân biệt HTTP Status

401:

- Không có token.
- Token sai.
- Token hết hạn.
- Token thiếu sub.
- User không tồn tại.

403:

- User bị khóa.
- User không có quyền Admin.

404:

- Resource không tồn tại.
- User truy cập resource chưa publish.

422:

- Request body sai kiểu.
- Thiếu trường.
- Dữ liệu không đạt validation.

## 16. Cấu trúc thư mục

```text
learning-resource-api/
├── main.py
├── config.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
│
├── data/
│   └── store.py
├── dependencies/
│   ├── authentication.py
│   └── authorization.py
├── middleware/
│   └── request_middleware.py
├── routers/
│   ├── auth_router.py
│   ├── user_router.py
│   ├── resource_router.py
│   └── health_router.py
├── schemas/
│   └── schemas.py
├── security/
│   └── security.py
├── services/
│   ├── auth_service.py
│   └── resource_service.py
└── tests/
    ├── conftest.py
    ├── test_auth.py
    ├── test_authorization.py
    └── test_edge_cases.py
```

## 17. Chạy project

```text
python -m venv .venv
```

Windows:

```text
.venv\Scriptsctivate
```

Cài thư viện:

```text
pip install -r requirements.txt
```

Tạo `.env` từ `.env.example`.

Chạy:

```text
uvicorn main:app --reload
```

Swagger:

```text
http://127.0.0.1:8000/docs
```

## 18. Tài khoản mẫu

Admin:

```text
username: admin01
password: 123456
```

User:

```text
username: student01
password: 123456
```

User bị khóa:

```text
username: student02
password: 123456
```

## 19. Test

Chạy:

```text
pytest -v
```

Các nhóm test:

- Login thành công.
- Username không tồn tại.
- Sai password.
- Tài khoản bị khóa.
- Token hợp lệ nhưng user bị khóa sau khi cấp token.
- Token chứa role giả.
- Token hết hạn.
- User xem resource published.
- Admin xem tất cả resource.
- User không tạo resource.
- User không publish.
- User không xóa.
- Admin tạo resource.
- Admin publish.
- Admin xóa.
- User truy cập resource unpublished nhận 404.
- Resource không tồn tại nhận 404.
- OPTIONS không cần JWT.
- Health public.
- CORS origin không hợp lệ.
- Request có X-Request-ID và X-Process-Time.
- Dữ liệu input sai không làm API crash.
