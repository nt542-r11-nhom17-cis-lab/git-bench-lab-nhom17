# Báo cáo tổng kết CIS GitHub Benchmark v1.2.0

Repository **nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17** · Nhánh **work** · **2026-12-07 (giờ Việt Nam)**. [PR #8](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/pull/8)

**120/120 mục có kết luận, bằng chứng, ngày đánh giá và hành động cụ thể. 63/120 mục đã xác minh**, tăng **9 mục** so với commit 1483cf2. **17 mục** đã có cơ chế tự động hóa và còn bước áp dụng hoặc xác nhận ở môi trường GitHub tương ứng. **23 mục** có quy trình và yêu cầu quyết định, dữ liệu hoặc bằng chứng bởi Owner. **17 mục** có hồ sơ đề nghị ngoại lệ theo mẫu CIS, cần nhóm phê duyệt riêng.

| Phần benchmark | Tổng | Đã xác minh | Cấu hình/chạy có script | Quyết định hoặc chứng cứ Owner | Hồ sơ ngoại lệ |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1. Mã nguồn | 50 | 25 | 6 | 15 | 4 |
| 2. Build pipelines | 33 | 21 | 7 | 2 | 3 |
| 3. Dependencies | 12 | 6 | 1 | 4 | 1 |
| 4. Artifacts | 14 | 4 | 3 | 0 | 7 |
| 5. Deployment | 11 | 7 | 0 | 2 | 2 |
| **Tổng** | **120** | **63** | **17** | **23** | **17** |

## Kết quả theo phần

1. **Mã nguồn.** Đã kiểm lại bảo vệ main, danh sách Repo Admin, nhánh stale và inventory công khai. Script giữ ruleset hiện hành nếu các check định thêm chưa xanh. MFA, app review và nhật ký đầy đủ của org cần Owner.
2. **Build pipelines.** Hai worker độc lập có báo cáo CPU/RAM/disk và cảnh báo, so output theo byte. Chữ ký build và SBOM đã được xác minh qua OIDC. Runner image GitHub được cập nhật bởi nhà cung cấp; lock/hash và SHA pin bao phủ dependency do repo kiểm soát.
3. **Dependencies.** Duy trì khóa phiên bản/hash, kiểm provenance PyPI, chữ ký registry npm, license, advisory và thay đổi vai trò publish. CycloneDX theo dõi đủ sáu package và quan hệ transitive; job gửi snapshot chạy trên main. Hồ sơ ký build hoặc SBOM còn thiếu ở một số supplier được ghi theo đúng mã, phân biệt với SBOM do lab sinh.
4. **Artifacts.** Đã xác nhận mã hóa trước upload trong lab và danh tính OIDC cho ba asset định dạng release. Bản công khai phải qua draft, kiểm digest, xác minh tag và approvals; bước publish thật còn môi trường main và phiên bản được duyệt.
5. **Deployment.** Archive và manifest được kiểm theo commit, smoke test trong runner cô lập và đối chiếu hai kết quả. Production và kho cấu hình triển khai riêng được ghi phạm vi, rủi ro và biện pháp bù trừ.

### Kiểm chứng và bằng chứng

- **OIDC thật.** Run 47678630687 ký ba output và predicate CycloneDX. Gh xác minh digest, workflow, SHA, ref và hosted runner; từ chối dữ liệu sửa và ref không phù hợp. API công khai của GitHub trả 0 bản phát hành khi chụp, nên release production ghi bằng chứng riêng sau khi publish. [OIDC run](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47678630687) · [Provenance](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/attestations/77148142) · [SBOM đã ký](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/attestations/77148150)
- **Build và mã hóa.** Artifact tài nguyên của cả hai runner build, so sánh output và hai deployment trên run 47677990217. Run 47679674994 thực hiện mã hóa, upload, tải đúng ID và giải mã fixture; kiểm sai khóa và tamper. [Build](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47677990217) · [Mã hóa](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47679674994)
- **Inventory.** Run 47677990278 trả 9 nhánh, 0 nhánh cũ, 2 repo public và 0 chênh lệch. API collaborators phân trang trả 2 Repo Admin hiệu lực. [Inventory](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47677990278)
- **Local.** Bash syntax, YAML/Python/JSON, Actionlint, zizmor, Bandit, git diff --check; lock bốn công cụ và allowlist SHA; CycloneDX chứa bốn cạnh từ Requests và snapshot submission chứa cả npm/PyPI. Mock áp chính sách đầy đủ, giữ context/integration cũ, phục hồi Actions policy nếu PUT allowlist lỗi và vẫn chạy nhóm sau. Mock release tạo draft, kiểm SHA-256, thử lại không tạo bản trùng và chặn publish khi hash sai.
- **Các lỗi CI đã sửa.** Run 47677713500 cho thấy signer cũ từ chối CycloneDX; bản ký generic thành công. Actionlint run 47678636924 báo SC2012 trên bước kiểm file; bản sử dụng glob Bash kiểm đúng hai file thường và run 47678881175 xanh. [Actionlint run](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47678881175). Tải fixture bằng đúng ID và yêu cầu thư mục phẳng đã xác nhận trên run 47679674994.


## Phạm vi và việc nhóm trưởng thực hiện

- **Phê duyệt PR.** Hai reviewer đủ điều kiện bấm **Approve**. Sau khi checks đạt và đủ review, người có quyền chọn **Squash and merge**. Snapshot lúc 2026-12-06T17:34:07Z ghi **BLOCKED / REVIEW_REQUIRED**. [PR #8](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/pull/8)
- **Áp dụng GitHub.** Repo Admin hoặc Org Owner dùng một lệnh từ root repo. Script chạy từng nhóm độc lập và ghi lỗi quyền theo endpoint. Input riêng như slug team merge, PEM hoặc secret chỉ cần khi nhóm quyết định cấp hay xoay chúng. [Runbook một lệnh](REMAINING_GITHUB_SETTINGS.vi.md)

    bash scripts/github-setup/setup.sh --apply

- **Xử lý mục ngoài API và ngoại lệ.** Runbook chỉ rõ đường dẫn UI cho MFA, quyền org, ứng dụng và admin bypass. Chủ trì của từng hồ sơ rà lại 16 mục phạm vi và 3.1.8 theo lịch; lưu quyết định và biên bản. Certifi đã vá giữ nguyên đúng pin; đánh giá lại khi quá 60 ngày. [Hồ sơ 17 đề xuất](cis-exceptions.md)

[Ma trận 120 mục](cis-controls.csv) · [Handoff từng mã](CIS_HANDOFF_STATUS.md) · [Snapshot GitHub](evidence/cis-final-2026-12-07.json) · [Tải ZIP nhánh work](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/archive/refs/heads/work.zip)
