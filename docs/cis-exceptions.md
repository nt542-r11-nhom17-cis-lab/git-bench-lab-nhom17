# Ngoại lệ CIS GitHub Benchmark v1.2.0

## CIS 3.1.8 — certifi

**Phạm vi và trạng thái.** Ứng dụng trong `nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17`, duy nhất phiên bản `certifi==2026.10.18` trong `requirements.lock`. Ngoại lệ được ghi nhận ngày 2026-12-06 và chờ Repo Admin cùng người phụ trách bảo mật xem xét. Hết hiệu lực lúc 00:00 UTC ngày 2026-12-18. Đầu mối theo dõi là nhóm CODEOWNERS.

**Căn cứ.** PyPI ghi file cuối của bản vá được công bố lúc `2026-10-18T16:21:07.655710Z`. Ngày kiểm tra 2026-12-06, bản này đã khoảng 49 ngày tuổi và API PyPI cho phiên bản trả `vulnerabilities: []`. Tất cả 22 bản ổn định, không bị yanked, đủ tuổi và tương thích với ràng buộc `certifi>=2023.5.7` của Requests đều có GHSA-6q48-6c7w-9gw2 / PYSEC-2026-4320. Khoảng ảnh hưởng theo GitHub là `>= 2019.03.09, < 2026.10.18`. Các bản phát hành sau bản vá còn mới hơn. [PyPI certifi 2026.10.18](https://pypi.org/pypi/certifi/2026.10.18/json) · [PyPI certifi](https://pypi.org/pypi/certifi/json) · [GitHub Advisory](https://github.com/advisories/GHSA-6q48-6c7w-9gw2)

**Rủi ro và biện pháp bù trừ.** Rút ngắn thời gian quan sát rủi ro cung ứng của phiên bản mới để giữ bản đã khắc phục lỗi. Khoá SHA-256 trong `requirements.lock`, xác minh chứng thực xuất bản PyPI theo repository đã duyệt, theo dõi tài khoản bảo trì và tiếp tục chạy quét advisory. Kiểm tra tuổi phát hành in rõ `EXCEPTION`, từ chối dùng ngoại lệ cho phiên bản khác và từ chối ngoại lệ nếu PyPI báo advisory.

**Kế hoạch đóng.** Sau `2026-12-17T16:21:07.655710Z`, chạy lại kiểm tra tuổi và advisory, xác nhận phiên bản vẫn sạch, xóa mục trong `age_exceptions` và lưu bằng chứng PR trong ma trận. Repo Admin và đầu mối bảo mật ghi quyết định duyệt, ngày và liên kết bằng chứng ở mục này. Mọi gia hạn cần được xem xét lại theo phần Exceptions ở trang in 8 của benchmark.
