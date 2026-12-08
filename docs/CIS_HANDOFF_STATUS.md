# Handoff CIS ngày 2026-12-08

[Tổng kết và số liệu theo từng phần](BAO_CAO_TONG_KET_CIS.md) · [Ma trận 120 mã](cis-controls.csv) · [Ngoại lệ được duyệt](cis-exceptions.md)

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

## Checkpoint GitHub

- Remote `https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17.git`. `main` ở `a732daf3f3e3811d302b140800b1771af4aaedfd`, `work` ở `36cdfbf341128e30678b24b9a07e0003eb170282`. Giữ trạng thái PR #6 và #8. [PR #6](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/pull/6) · [PR #8](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/pull/8) · [Ruleset đang Active](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/rules/28615472)
- [Snapshot GitHub](evidence/cis-2026-12-08-github.json) lưu endpoint REST đã thử. REST công khai trả HTTP 403 vì giới hạn truy vấn. `bash scripts/github-setup/setup.sh --audit --org` dừng tại `GET /repos/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17`. Dữ liệu repo, PR, ruleset và Actions đọc từ Git remote và giao diện GitHub.
- Các kết quả 403/404 theo endpoint ở đợt có token được giữ nguyên. 403 gồm quyền Actions, allowlist, duyệt fork, webhook, CodeQL, Dependabot và immutable releases. 404 gồm audit log tổ chức và policy nhánh của môi trường release trong phiên trước. Đây là giới hạn quan sát của các lần audit, cần đọc lại với quyền phù hợp. [Log audit trước](evidence/owner-audit.log)
- Việc thử nghiệm và cấp quyền thực tế vẫn cần đi qua ruleset, CODEOWNERS, người duyệt môi trường và scope đã phê duyệt. Hồ sơ scan và các ngoại lệ trên work vẫn dùng được theo phạm vi đã ghi.

## Việc còn lại theo người xử lý

| Người xử lý | Công việc và bằng chứng cần lưu |
| --- | --- |
| Maintainer CI và reviewer | Chạy CI trên nhánh chứa bản sửa, sau đó xác minh đúng bản đã merge lên main. Thu hai job build độc lập, job so sánh, digest ba đầu ra và ZIP gắn đúng run. Kiểm tra riêng job skip theo event. |
| Repo Admin và Org Owner | Chạy lại `setup.sh --audit --org` bằng phiên có quyền. Thu bằng chứng cho ruleset, MFA thành viên, quyền cài app, kiểm kê visibility và log tổ chức theo từng mã trong ma trận. |
| Quản trị registry và người duyệt môi trường | Xác định registry, ACL, cơ chế từ chối upload thiếu chữ ký, audit events và quyền lấy artifact. Kiểm thử giải mã bằng recipient đã duyệt rồi lưu run. |
| Đầu mối chuỗi cung ứng | Thu SBOM và chứng thực ký của supplier theo từng chính sách. Ký trên CI của lab chưa chứng minh nguồn của supplier. |
| Quản trị production | Cung cấp deployment repo, manifest ghim SHA, môi trường đích, dấu vết duyệt và log xác thực. |

## Lệnh kiểm tra đọc và đối chiếu

```bash
git remote -v
git rev-parse origin/main origin/work
gh pr view 6 --json state,isDraft,headRefOid,mergeStateStatus,statusCheckRollup
gh pr view 8 --json state,headRefOid,reviewDecision,mergeStateStatus,statusCheckRollup
bash scripts/github-setup/setup.sh --audit --org
actionlint -color=false
python3 scripts/check-build-policy.py
```

Bảng `cis-controls.csv` lưu người chủ trì, bằng chứng, phạm vi, ngày đối chiếu, tiêu chí Audit và hành động cho cả 120 mã. Cột `Nhóm A/B/C` là nhóm của checkpoint trước. Dùng cột `Trạng thái bàn giao 2026-12-08` cho số liệu hiện tại.
