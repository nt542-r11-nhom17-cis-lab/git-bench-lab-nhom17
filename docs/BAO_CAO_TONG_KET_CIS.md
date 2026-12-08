# Tổng kết CIS GitHub Benchmark v1.2.0

Đối chiếu ngày 2026-12-08, giờ Việt Nam. Repo `nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17`. [Ma trận 120 mã](cis-controls.csv) · [Handoff và giới hạn](CIS_HANDOFF_STATUS.md) · [Ngoại lệ](cis-exceptions.md)

## Kết quả theo phạm vi

Mốc HTML cũ có **55/116** mục tính là đạt. Hồ sơ `work` trước đợt này ghi **64/120** mục đã kiểm chứng trong phạm vi lab, gồm bằng chứng PR, cùng 17 ngoại lệ và 39 mục cần xử lý. Cách đếm dưới đây yêu cầu bằng chứng đủ tiêu chí Audit khi đưa vào cột **Đạt**. Các kiểm tra chỉ chạy trên nhánh hoặc PR nằm ở cột **Chờ main**. Giảm số mục được gọi là đạt phản ánh việc đánh giá lại phạm vi bằng chứng.

| Phần | Đạt | Chờ main | Ngoại lệ | Cần quyền/bằng chứng | Tổng |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1. Mã nguồn | 21 | 4 | 4 | 21 | 50 |
| 2. Build pipeline | 14 | 6 | 3 | 10 | 33 |
| 3. Phụ thuộc | 2 | 4 | 1 | 5 | 12 |
| 4. Artifact | 0 | 2 | 7 | 5 | 14 |
| 5. Triển khai | 1 | 6 | 2 | 2 | 11 |
| Toàn bộ | 38 | 22 | 17 | 43 | 120 |
| Phạm vi lịch sử | 38 | 22 | 14 | 42 | 116 |

Phạm vi lịch sử 116 loại riêng bốn mã sau. Ma trận 120 vẫn giữ từng mã, lý do và hồ sơ ngoại lệ nếu có.

- **1.3.9** — Audit yêu cầu hồ sơ tổ chức Enterprise có Verified badge.
- **1.3.10** — Audit yêu cầu chính sách thông báo email theo miền đã xác minh ở Enterprise.
- **1.3.11** — Audit yêu cầu tổ chức Enterprise có SSH CA và cấp SSH certificate.
- **1.3.12** — Audit yêu cầu IP allowlist hiệu lực ở Enterprise.

## CIS 2.4.4 và 2.4.5

| Phạm vi | SHA nhánh PR | Job và kết luận |
| --- | --- | --- |
| PR #6, Draft | `d612798c16606475a27bb3bf810af35691c6a127` | [Verify reproducible build and SBOM](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47659548206/job/146113964148) thành công. Hai worker đã chạy và GitHub lưu ZIP `cis-lab-build`. |
| PR #8, Open | `36cdfbf341128e30678b24b9a07e0003eb170282` | [Verify reproducible build and SBOM](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47746814471/job/146390494182) thành công. [Verify and deploy to isolated lab](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47746814471/job/146390590400) cũng thành công. Job ký trên main, gửi dependency graph và phát hành bị skip theo điều kiện. |
| `main` | `a732daf3f3e3811d302b140800b1771af4aaedfd` | [Build lần 2](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/46996652456/attempts/2) chỉ tạo `dist/build.info`. Workflow ở commit này chưa có phần SBOM ứng dụng và hai worker so sánh. |

Hai checkout cục bộ cùng commit kỹ thuật `d6c241c94f7c478477d9cefa6ca0778dcfd2b19d` tạo `build.info`, `cis-lab.tar` và `cis-lab.cdx.json` trùng từng byte. TAR mang đúng commit và hai lockfile, CycloneDX ghi sáu gói. Chạy thử manifest lệch lockfile bị từ chối. CI trên GitHub của commit kỹ thuật còn chờ tại thời điểm thu bằng chứng cục bộ. [SHA-256 từng tệp và kết quả kiểm thử](evidence/cis-2026-12-08-local.json) · [Snapshot GitHub, Run URL, merge refs và digest ZIP](evidence/cis-2026-12-08-github.json) · [Ảnh CI của PR #8](evidence/cis-pr8-ci-sbom.jpg)

## Thay đổi kỹ thuật và xác minh

- Bổ sung allowlist HTTPS cho ba job có danh sách rỗng trong `app-build.yml`, `resource-monitor.yml`, `source-review.yml`. Bộ kiểm tra `check-build-policy.py` nay từ chối danh sách rỗng. Giữ nguyên mode `block`, pin SHA, scanner, quyền và các điều kiện release.
- Job so sánh in SHA-256 và lưu vào GitHub step summary. Việc đối chiếu thực thi egress trên GitHub của bản sửa còn chờ CI ở commit mới.
- Actionlint 1.7.1, Bash syntax và bộ kiểm tra 29 job/13 workflow đều đạt cục bộ. Hai lượt triển khai lab đối chiếu sáu tệp. Kiểm thử mã hóa từ chối khóa sai và ciphertext đã sửa.
- `certifi==2026.10.18` giữ nguyên. PyPI trả không có advisory cho phiên bản khóa và file cuối có thời điểm `2026-10-18T16:21:07.655710Z`. Bản cũ hơn bị ảnh hưởng bởi GHSA-6q48-6c7w-9gw2. Ngoại lệ phê duyệt còn hiệu lực. [PyPI](https://pypi.org/pypi/certifi/2026.10.18/json) · [GitHub Advisory](https://github.com/advisories/GHSA-6q48-6c7w-9gw2)
