# Lab 11 - RESTful Order Management Service & OpenAPI

## (A) Thông tin chung

| | |
|---|---|
| **Trường** | Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh |
| **Học phần** | INT1405 - Hệ thống Phân tán |
| **Sinh viên** | Trần Minh Khôi |
| **Mã sinh viên** | N23DCCN168 |
| **Email trường cấp** | n23dccn168@student.ptithcm.edu.vn |

## (B) Mô tả bài tập

**Nhóm:** Nhóm 1 - Bài tập Chuyên cần (Group 1 - Attendance Labs)

**Thuộc chương:** Lecture 11 - Web Services & SOA ([Slide 38-39](Lect11_web_services_soa.pdf))

### Đề bài

**Practical Programming Lab: RESTful Web Service & OpenAPI Simulator**

Lab Assignment Overview:
- Assignment Title: RESTful Order Management Service & OpenAPI Contract Simulator.
- Language: Python (Flask/FastAPI), Java (Spring Boot), or Go (Gin).
- Core Objective: Build a Richardson Level 2+ RESTful Web Service with OpenAPI 3.0 documentation.

Required Technical Features:
1. Implement resource URIs (`/api/v1/orders`) mapping standard HTTP verbs (GET, POST, PUT, DELETE).
2. Enforce HTTP status codes (200 OK, 201 Created, 400 Bad Request, 404 Not Found, 409 Conflict).
3. Implement JWT-based Bearer Token authentication filter.
4. Include HATEOAS `_links` in response payloads for order state transitions (Pay, Cancel, Ship).
5. Export valid OpenAPI 3.0 YAML specification file.

Grading Rubric: RESTful Resource Design & HTTP Verb Semantics (35%), HATEOAS Hypermedia Links & State Transitions (25%), JWT Authentication Filter & Error Handling (25%), OpenAPI 3.0 Contract Specification & Documentation (15%).

## Cài đặt và chạy

Cần Python 3 (đã chạy với Python 3.12 trên Windows 11).

```
git clone https://github.com/KhoiTran2905/Lab-manager-DS.git
cd Lab-manager-DS/Nhom1_ChuyenCan
pip install flask
python lab11/client_demo.py
```

Trên Windows, nếu tiếng Việt bị lỗi font, chạy `$env:PYTHONIOENCODING = "utf-8"` (PowerShell) trước.

`client_demo.py` tự bật server rồi gọi thử 18 tình huống. Muốn chạy riêng server (cổng 5000): `python lab11/order_service.py`.

## Ảnh chụp màn hình

![Lab 11 - kết quả chạy, phần 1](screenshots/run-1.png)

![Lab 11 - kết quả chạy, phần 2](screenshots/run-2.png)

Log dạng chữ của một lần chạy khác: [trace.txt](trace.txt)

## Báo cáo

Cách làm, kết quả và hạn chế: [REPORT.md](REPORT.md)
