# Báo cáo tổng kết CIS GitHub Benchmark v1.2.0

Repository **nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17** · Nhánh **work** · Ngày đối chiếu **2026-12-06 (UTC+7)**. [PR #8](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/pull/8)

Đã đối chiếu **120/120 khuyến nghị** với PDF theo mã, trang in và loại đánh giá. **54/120 mục đã xác minh**, tăng **14 mục** so với checkpoint f1656c5. Có **12 mục** chờ thực thi hoặc đối chiếu thêm trên GitHub, **37 mục** cần Admin/Owner, **16 mục** ngoài phạm vi hoặc cần Enterprise, và **1 ngoại lệ** được ghi riêng.

| Phần | Tổng | Đã xác minh | Chờ GitHub | Admin/UI | Ngoài phạm vi/Enterprise | Ngoại lệ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1. Mã nguồn | 50 | 23 | 2 | 21 | 4 | 0 |
| 2. Build Pipelines | 33 | 18 | 5 | 7 | 3 | 0 |
| 3. Dependencies | 12 | 5 | 2 | 4 | 0 | 1 |
| 4. Artifacts | 14 | 1 | 3 | 3 | 7 | 0 |
| 5. Deployment | 11 | 7 | 0 | 2 | 2 | 0 |
| **Tổng** | **120** | **54** | **12** | **37** | **16** | **1** |

## Kết quả theo từng phần

1. **Mã nguồn.** Nhánh main được bảo vệ bằng ruleset 28615472 với 2 approvals, CODEOWNERS, gạt approval cũ, ký commit, lịch sử tuyến tính và chặn force-push/xóa nhánh. PR #8 liên kết issue #7. MFA, quyền tổ chức, webhook và lịch sử audit cần chứng cứ quản trị.
2. **Build Pipelines.** Quét workflow, bí mật và cấu hình IaC; khóa công cụ, tạo hai bản build và so archive/SBOM theo byte. Các job ký OIDC và phát hành chạy trên main theo điều kiện bảo vệ.
3. **Dependencies.** Kiểm hash, publisher provenance, advisory, license và quyền publish. PyPI dùng API package_roles để phân biệt Owner và Maintainer. Sigstore/TUF xác minh wheel PyPI; chữ ký ECDSA xác minh gói npm.
4. **Artifacts.** RSA-OAEP/AES-GCM được kiểm round trip, sai khóa và tamper. Workflow xác minh provenance rồi mới publish GitHub Release. Việc phát hành thật cần môi trường release-publishing. Phần package registry riêng có điều kiện rõ cho từng mã.
5. **Deployment.** Archive, manifest và bước smoke test gắn với đúng commit. Lab so hai deployment cô lập trên runner. Repository deployment riêng và production được đánh giá ở [hồ sơ phạm vi](cis-exceptions.md).

## Ngoại lệ 3.1.8

Giữ **certifi==2026.10.18**. Cả **22 phiên bản ổn định, tương thích và quá 60 ngày** đều có advisory PYSEC-2026-4320. Bản đã vá không có advisory tại thời điểm đo. Hồ sơ ghi phạm vi đúng phiên bản, ngày hết hạn và cách kiểm tra để đóng ngoại lệ. [Căn cứ và điều kiện đóng](cis-exceptions.md) · [22 ứng viên và kết quả PyPI](evidence/certifi-age.json)

## Trạng thái trên GitHub

Đã đẩy nhánh work và mở PR #8. Bản chụp tại commit 49af7e9 ghi REVIEW_REQUIRED và 3 yêu cầu review. GitHub từ chối auto-merge vì repository chưa bật tính năng này. Các endpoint quản trị trả **HTTP 403** với token hiện tại. Các job chỉ chạy trên main cần bằng chứng sau khi đủ điều kiện merge. [PR #8](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/pull/8) · [Bản chụp API và SHA các run](evidence/github-pr-8.json)

## Kiểm tra local đã thực hiện

| Phạm vi | Lệnh hoặc phép thử | Kết quả |
| --- | --- | --- |
| Cú pháp và workflow | actionlint, zizmor --offline --persona auditor .github/workflows, PyYAML, JSON, Python compile, bash -n cho script và khối run, node --check, git diff --check | Đã qua. Các kiểm tra GitHub gắn SHA riêng trong bộ bằng chứng. |
| Ứng dụng và toolchain | pip-audit với requirements.lock và bốn lockfile CI, npm ci --ignore-scripts, npm audit, Bandit 1.8.6, Gitleaks 8.18.4 | 0 advisory tại lần đo; không phát hiện ở Bandit/Gitleaks. |
| Nguồn gói và giấy phép | check-dependency-artifacts.py --python-wheels và --npm-root, node --use-env-proxy scripts/verify-npm-signatures.mjs | 5 wheel PyPI và 1 npm package có license được duyệt. 5 attestations PyPI khớp nhà phát hành theo trusted root Sigstore đi kèm; 1 chữ ký registry npm hợp lệ. |
| Tuổi và quyền publish | python scripts/dependency-inventory.py --check-age --check-ownership và fixture XML-RPC | 6 gói khớp. Gate ghi ngoại lệ đúng certifi; retry rate limit, phát hiện đổi Owner thành Maintainer, từ chối DTD trong XML. |
| Artifact và deployment | scripts/artifact-crypto.py test, hai lần git archive, hai SBOM, hai lần scripts/deploy-lab.py | Đúng khóa, sai khóa và tamper cho kết quả mong đợi; archive/SBOM/deployment giống nhau; manifest sai bị từ chối. |
| GitHub setup | setup.sh --plan, --audit, collect-evidence.sh, mock API cho apply và verify attestation | Đọc cấu hình thực và ghi từng mã phản hồi. Payload upsert ruleset, Actions, environment và tham số xác minh được thử với CLI mô phỏng. |


## Hồ sơ nộp

- [Ma trận 120 mã](cis-controls.csv) ghi trạng thái, bằng chứng và bước tiếp theo.
- [Handoff](CIS_HANDOFF_STATUS.md) liệt kê từng mã, run ID, và kết quả kiểm tra local.
- [Runbook quản trị](REMAINING_GITHUB_SETTINGS.vi.md) giải thích phạm vi còn phụ thuộc GitHub Admin/Org Owner.
- [Tải ZIP nhánh work](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/archive/refs/heads/work.zip).
