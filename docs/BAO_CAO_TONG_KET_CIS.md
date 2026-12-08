# Tổng kết CIS GitHub Benchmark v1.2.0

## Đối chiếu danh sách 61 mã ngày 2026-12-08

| Phạm vi | Đạt đã xác minh | Ngoại lệ đã duyệt | Đã triển khai, còn thiếu bằng chứng cụ thể | Bị chặn bởi điều kiện bên ngoài |
| --- | ---: | ---: | ---: | ---: |
| 61 mã trong danh sách ban đầu | 2 | 14 | 21 | 24 |
| 120 mã trong toàn ma trận | 38 | 17 | 22 | 43 |

Trong danh sách 61, `1.1.1` và `5.1.5` đã đạt trong phạm vi lab. Bổ sung đối chiếu cục bộ cho 24 mã, giữ kết luận Audit của cả 120 mã. Hai checkout độc lập của commit kỹ thuật `7ec4459` tạo TAR, SBOM và `build.info` giống từng byte. Sáu thành phần khớp lockfiles trong TAR. Hai lần cài lab độc lập cho sáu file có SHA-256 bằng nhau. 2.4.4 và 2.4.5 có kết quả ở PR #6, PR #8 và local. Còn thiếu run đúng SHA trên main và xác nhận độ phủ của mọi build trong phạm vi. [Checklist theo mã](CIS_CHECKLIST_61.md) · [Kết quả kiểm thử](evidence/cis-61-local.json) · [Handoff GitHub](CIS_HANDOFF_STATUS.md#tiếp-tục-github-sau-đăng-nhập)

Cả 17 ngoại lệ đã được đối chiếu với hồ sơ và lịch tái xét. Mốc gần nhất là tái xét `certifi` khi bản vá đủ 60 ngày vào 2026-12-17 16:21:07 UTC, trước hạn ngoại lệ 2026-12-18 00:00 UTC. [Hồ sơ ngoại lệ](cis-exceptions.md)


Đối chiếu ngày 2026-12-08, giờ Việt Nam. Repo `nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17`. [Ma trận 120 mã](cis-controls.csv) · [Handoff và giới hạn](CIS_HANDOFF_STATUS.md) · [Ngoại lệ](cis-exceptions.md)

## Cập nhật cục bộ sau checkpoint `a5f15de`

Rà đủ cả 43 mục cần quyền hoặc bằng chứng. Bổ sung bằng chứng cho **27 mã**, gồm **9** mã trong nhóm 43 và **18** mã chờ main. Số mục đổi trạng thái là **0**. Tổng vẫn **38 đạt, 22 chờ main, 17 ngoại lệ đã duyệt và 43 cần quyền hoặc bằng chứng**.

| Mã CIS | Bằng chứng cục bộ và phạm vi |
| --- | --- |
| 1.1.2 | Kiểm tra theo API Issues, fixture nhận issue thật theo định dạng và từ chối PR hoặc ID không tồn tại. |
| 1.1.8 | Fixture phân loại nhánh cũ và loại main, nhánh được bảo vệ hoặc có PR mở khỏi danh sách cần xử lý. |
| 1.2.5 | Fixture phân trang gồm fork trùng, khử trùng và cảnh báo khi tổng GitHub khác danh sách public. |
| 1.2.6 | Inventory ghi sai lệch visibility giữa snapshot public và danh mục được duyệt. Fixture xác nhận cảnh báo. |
| 1.2.7 | Inventory ghi repo công khai chưa lưu trữ và ngưng push từ 90 ngày. Fixture xác nhận repo đủ điều kiện được đưa vào danh sách rà soát. |
| 2.4.2 | Kiểm thử PyPI wheel SHA-256, npm registry URL, npm integrity và khóa xác minh với fixture ngoại tuyến. |
| 2.4.3 | Wheel có metadata đúng nhưng SHA-256 sai bị từ chối. npm từ chối URL, integrity, chữ ký hoặc khóa sai. |
| 2.4.4 | Hai checkout độc lập từ cùng commit tạo build.info, TAR và CycloneDX trùng byte. Kiểm thử từ chối từng loại đầu ra bị sửa. |
| 2.4.5 | CycloneDX có sáu gói. Bộ kiểm tra đối chiếu tên, phiên bản và các cạnh với hai lockfile có trong TAR. |
| 2.4.6 | Fixture ECDSA xác minh đúng nội dung, từ chối nội dung bị sửa và khóa khác. Đây là kiểm thử cục bộ. |
| 3.1.2 | Bộ xác minh đánh dấu SBOM do repo tạo. Cờ supplier_attestations_verified là false. |
| 3.1.3 | Đã tách checksum nội bộ, chữ ký registry npm và fixture chữ ký. Bằng chứng này chưa xác thực build metadata của từng nhà cung cấp. |
| 3.1.5 | PyPI từ chối redirect khác origin trước khi truy cập. npm yêu cầu HTTPS vào registry được duyệt và URL tarball khớp tên, phiên bản khóa. |
| 3.1.6 | Fixture chữ ký xác minh chuỗi kiểm thử của repo. SBOM nội bộ được đối chiếu lockfile, chưa có chữ ký SBOM của supplier. |
| 3.1.7 | Các phép thử xác nhận URL npm đúng phiên bản và wheel phải khớp SHA-256 đã khóa ngoài so sánh tên/phiên bản. |
| 3.2.3 | Wheel có metadata giấy phép hợp lệ nhưng hash sai vẫn bị từ chối trước kiểm tra giấy phép. |
| 4.1.1 | Chữ ký ECDSA fixture từ chối payload đã đổi và sai khóa. Kiểm tra bundle so archive và SBOM với checkout. |
| 4.1.2 | Chạy lại RSA-OAEP/AES-GCM bằng fixture, xác nhận bản mã sửa bị từ chối. |
| 4.1.3 | Fixture giải mã từ chối bên nhận dùng khóa sai. |
| 4.4.1 | Bộ xác minh xuất commit và SHA-256 của ba artifact ứng dụng. Archive sai commit, build.info sai version và SBOM lệch bị từ chối. |
| 5.1.2 | Workflow đã chuẩn bị lưu báo cáo xác minh commit và các digest cạnh deployment audit. Hai lượt triển khai fixture cho kết quả giống nhau. |
| 5.1.3 | Cổng triển khai lab từ chối giá trị credential gắn trực tiếp hoặc làm fallback trong cấu hình Python mà không in giá trị. |
| 5.1.6 | Fixture từ chối manifest sai schema, sai Python và TAR bị sửa trước khi ghi file triển khai. |
| 5.1.7 | Archive phải có đúng commit và khớp manifest của checkout. Fixture từ chối archive của revision khác. |
| 5.2.1 | Chạy đường dẫn deploy thực tế hai lần bằng script của repo, đối chiếu sáu tệp. Job chưa chạy cho commit này trên GitHub. |
| 5.2.2 | Hai triển khai độc lập cho sáu tệp khớp SHA-256. Đây là kiểm chứng tái lập riêng cho lab. |
| 5.2.4 | Mẫu hardcoded password, getenv có giá trị mặc định và fallback literal bị từ chối trước khi cài vào lab. |

[Kết quả fixture, SHA và digest](evidence/cis-offline-fixtures-2026-12-08.json) · [Ma trận 120 mã và bước còn thiếu cho từng mã](cis-controls.csv)

Hai checkout độc lập trên commit kỹ thuật `4e3fa954e73815b15439901ebe7e96a0b97fcc26` cho ba tệp trùng byte. Hai lượt cài đặt cho sáu tệp có cùng SHA-256. **12 test Python**, **5 trường hợp npm**, Actionlint 1.7.1 và kiểm tra cú pháp Bash đều đạt. Các fixture chạy ngoại tuyến. Bằng chứng CI của PR #6 và #8 và bằng chứng cục bộ `a5f15de` được giữ ở phần bên dưới.

Sau đăng nhập, kiểm tra head của PR #8 trước khi đưa bản sửa lên. CI cần xác minh job truy vết issue bằng quyền đọc, job build a/b và xác minh SBOM, kiểm tra scanner, egress, mã hóa và triển khai lab. Owner, registry, supplier và production xử lý từng phần còn thiếu theo ma trận. Không có quyết định ngoại lệ mới trong đợt cục bộ này.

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
