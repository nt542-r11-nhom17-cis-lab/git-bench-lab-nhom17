# Bàn giao CIS GitHub Benchmark v1.2.0

Repository **nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17**, nhánh **work**, checkpoint trước phiên này **f1656c5**. Đối chiếu 120 mã, trang và loại đánh giá ngày 2026-12-06 (UTC+7). [Báo cáo nộp bài](BAO_CAO_TONG_KET_CIS.md) · [PR #8](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/pull/8) · [Issue #7](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/issues/7).

| Trạng thái | Số mục |
| --- | ---: |
| Đạt - đã xác minh | 54/120 |
| Đã triển khai - chờ chạy GitHub | 12/120 |
| Cần chạy script gh/UI | 37/120 |
| Ngoài phạm vi / Cần Enterprise | 16/120 |
| Ngoại lệ có tài liệu | 1/120 |

**Xác minh thêm 14 mục** so với 40 mục trước đó. Mã xác minh thêm: 1.1.2, 1.2.5, 1.5.6, 2.3.6, 2.3.7, 2.4.3, 2.4.4, 2.4.5, 3.2.3, 3.2.4, 5.1.6, 5.1.7, 5.2.1, 5.2.2.

## GitHub và đối chiếu quyền

Repo public, main ở a732daf, protected=true; ruleset 28615472 có 9 context bắt buộc, 2 approvals và chữ ký. PR #8 được tạo, trạng thái **BLOCKED / REVIEW_REQUIRED**. GitHub từ chối auto-merge vì repository chưa bật. Lệnh setup.sh --audit và collect-evidence.sh đọc được trạng thái public; các endpoint Admin trả 403 liệt kê trong [snapshot API](evidence/github-pr-8.json).

## GitHub Actions theo commit

| Commit | Workflow | Kết quả lúc chụp | Run |
| --- | --- | --- | --- |
| f1656c5 | PR #8 | success | [47675422003](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675422003) |
| f1656c5 | CIS 1.5 & 2.1 Security Pipeline | success | [47675426827](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675426827) |
| f1656c5 | CIS 4.1.2 and 4.1.3 - Protected Artifact | success | [47675426836](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675426836) |
| f1656c5 | CIS 3.2.3 - License Review | success | [47675426852](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675426852) |
| f1656c5 | CIS 3.2.2 - Dependency Vulnerability Scan | success | [47675426887](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675426887) |
| f1656c5 | CIS 3.2.4 - Ownership Monitor | failure | [47675426924](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675426924) |
| f1656c5 | CIS 3.2.1 - Dependency Usage Policy | success | [47675426941](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675426941) |
| f1656c5 | CIS - Pipeline Security Scan | success | [47675426951](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675426951) |
| f1656c5 | Dedicated Application Build Pipeline | success | [47675426954](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675426954) |
| f1656c5 | Source review | success | [47675426971](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675426971) |
| f1656c5 | Repository inventory | success | [47675427030](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675427030) |
| 49af7e9 | Dedicated Application Build Pipeline | pending | [47675806270](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675806270) |
| 49af7e9 | Repository inventory | success | [47675806287](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675806287) |
| 49af7e9 | Source review | success | [47675806288](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675806288) |
| 49af7e9 | CIS 3.2.2 - Dependency Vulnerability Scan | success | [47675806289](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675806289) |
| 49af7e9 | CIS 4.1.2 and 4.1.3 - Protected Artifact | success | [47675806290](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675806290) |
| 49af7e9 | CIS 3.2.1 - Dependency Usage Policy | success | [47675806316](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675806316) |
| 49af7e9 | CIS 3.2.3 - License Review | success | [47675806319](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675806319) |
| 49af7e9 | CIS - Pipeline Security Scan | success | [47675806327](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675806327) |
| 49af7e9 | CIS 3.2.4 - Ownership Monitor | success | [47675806330](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675806330) |
| 49af7e9 | CIS 1.5 & 2.1 Security Pipeline | success | [47675806389](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47675806389) |


Job 146164000834 trên f1656c5 phát hiện HTML PyPI thiếu tài khoản Requests trên runner. Bản sửa dùng package_roles, so cả vai trò lẫn account, và được kiểm với fixture rate limit, đổi vai trò và DTD. Skip không tương đương pass, đặc biệt ký OIDC/release và decrypt chỉ chạy main. Snapshot gắn SHA đã chạy; commit cập nhật báo cáo có thể đứng sau SHA đó.

## Kiểm tra local đã thực hiện

| Phạm vi | Lệnh hoặc phép thử | Kết quả |
| --- | --- | --- |
| Cú pháp và workflow | actionlint, zizmor --offline --persona auditor .github/workflows, PyYAML, JSON, Python compile, bash -n cho script và khối run, node --check, git diff --check | Đã qua. Các kiểm tra GitHub gắn SHA riêng trong bộ bằng chứng. |
| Ứng dụng và toolchain | pip-audit với requirements.lock và bốn lockfile CI, npm ci --ignore-scripts, npm audit, Bandit 1.8.6, Gitleaks 8.18.4 | 0 advisory tại lần đo; không phát hiện ở Bandit/Gitleaks. |
| Nguồn gói và giấy phép | check-dependency-artifacts.py --python-wheels và --npm-root, node --use-env-proxy scripts/verify-npm-signatures.mjs | 5 wheel PyPI và 1 npm package có license được duyệt. 5 attestations PyPI khớp nhà phát hành theo trusted root Sigstore đi kèm; 1 chữ ký registry npm hợp lệ. |
| Tuổi và quyền publish | python scripts/dependency-inventory.py --check-age --check-ownership và fixture XML-RPC | 6 gói khớp. Gate ghi ngoại lệ đúng certifi; retry rate limit, phát hiện đổi Owner thành Maintainer, từ chối DTD trong XML. |
| Artifact và deployment | scripts/artifact-crypto.py test, hai lần git archive, hai SBOM, hai lần scripts/deploy-lab.py | Đúng khóa, sai khóa và tamper cho kết quả mong đợi; archive/SBOM/deployment giống nhau; manifest sai bị từ chối. |
| GitHub setup | setup.sh --plan, --audit, collect-evidence.sh, mock API cho apply và verify attestation | Đọc cấu hình thực và ghi từng mã phản hồi. Payload upsert ruleset, Actions, environment và tham số xác minh được thử với CLI mô phỏng. |


## Bằng chứng và việc tiếp theo theo mã

Đã rà lại 26 mục chờ chạy và 37 mục Admin/UI trong checkpoint f1656c5. Với các mã chưa đủ trạng thái đạt, cột tiếp theo ghi tác vụ cần thực hiện, bao gồm những việc phụ thuộc lịch trên main, Secret hoặc Environment thật, bằng chứng audit tổ chức hay quyền API bổ sung.

### Đạt - đã xác minh (54)

- **1.1.1** — Git: HEAD gốc a732daf trùng origin/main; lịch sử b155ed4..a732daf và file được Git theo dõi. Duy trì mọi thay đổi qua PR.
- **1.1.2** — .github/workflows/source-review.yml; API xác nhận issue #7 là issue thật, PR #8 có Closes #7; PR #8: Link change to tracked task (run 47675806288, job 146165210792, SHA 49af7e9). Duy trì issue và kiểm tra truy vết cho PR tiếp theo.
- **1.1.4** — API rules/branches/main: dismiss_stale_reviews_on_push=true. Lưu PR mẫu có commit mới làm mất approval.
- **1.1.5** — API rules/branches/main: dismissal_restriction.enabled, allowed actor RepositoryRole 5. Kiểm tra thay đổi actor trong audit log.
- **1.1.6** — .github/CODEOWNERS có 4 reviewer cho toàn bộ paths; file hiện diện trên main a732daf. Rà soát quyền Write khi người phụ trách thay đổi.
- **1.1.7** — API rules/branches/main: require_code_owner_review=true. Duy trì danh sách CODEOWNERS có quyền Write.
- **1.1.10** — API rules/branches/main: strict_required_status_checks_policy=true. Duy trì strict trên các nhánh bảo vệ.
- **1.1.11** — API rules/branches/main: required_review_thread_resolution=true. Lưu PR bị chặn nếu còn thread mở.
- **1.1.12** — API rules/branches/main: required_signatures hiện hành. Dùng commit có GitHub Verified theo quy tắc hiện hành.
- **1.1.13** — API rules/branches/main: required_linear_history và PR allowed_merge_methods squash/rebase. Rà soát các ref ngoài default branch nếu đưa vào phạm vi.
- **1.1.14** — API ruleset 28615472 active, bypass_actors=[]. Theo dõi mọi thay đổi bypass tại audit log.
- **1.1.16** — API rules/branches/main: non_fast_forward active. Theo dõi đổi rule qua audit log.
- **1.1.17** — API rules/branches/main: deletion active. Theo dõi đổi rule qua audit log.
- **1.1.18** — GitHub PR run 47659548148: Gitleaks, Trivy, Actionlint thành công; các context trong ruleset hoạt động. Xác minh lại các job trên PR của nhánh work.
- **1.1.20** — API branches/main: protected=true, SHA a732daf; ruleset 28615472 active; snapshot GitHub PR #8. Chạy --audit sau thay đổi.
- **1.2.1** — API org repos type=public liệt kê finalrepo và git-bench-lab-nhom17; cả hai GET contents/SECURITY.md OK. Yêu cầu SECURITY.md khi thêm repo public.
- **1.2.5** — repository-inventory.yml và scripts/repository-inventory.py; API fork phân trang, forks_count=0 của repo đích; PR #8: Check branches and forks (run 47675806287, job 146165210757, SHA 49af7e9). Duy trì inventory theo lịch; mở rộng nếu thêm repo vào phạm vi.
- **1.5.1** — cis-scanners.yml Gitleaks Secret Scanner bật PR/push; run 46996652361 success trên main, local SHA-256 + quét lịch sử và worktree PASS; PR #8: Gitleaks Secret Scanner (run 47675806389, job 146165251868, SHA 49af7e9); local checksum Gitleaks đúng, quét sạch. Chạy lại Gitleaks trên PR mới và xác nhận push protection nếu có.
- **1.5.2** — Run 46996652361 Actionlint CI Scanner success; pipeline-security.yml zizmor; actionlint local PASS; PR #8: Actionlint CI Scanner (run 47675806389, job 146165251570, SHA 49af7e9); local Actionlint và zizmor sạch. Xem kết quả zizmor ở PR mới và giữ check bắt buộc.
- **1.5.3** — Run 46996652361 Trivy Security Scanner success với misconfig; Dockerfile có trong scope; PR #8: Trivy Security Scanner (run 47675806389, job 146165251796, SHA 49af7e9); Trivy fs misconfig có Dockerfile. Rà soát IaC mới nếu thêm deployment repo.
- **1.5.4** — Run 46996652484 Bandit và 47617506718 CodeQL Analyze (python) success trên main; PR #8: Python security checks (run 47675806288, job 146165210997, SHA 49af7e9); Analyze (python) (run 47675422003, job 146163991542, SHA f1656c5); Bandit local sạch. Chạy kiểm tra nguồn với code mới và rà soát kết quả CodeQL.
- **1.5.5** — Run 47656115682 Python/npm success trên main; local pip-audit và npm audit cho lock mới không có advisory. Chạy lại trên PR/mỗi tuần.
- **1.5.6** — license-review.yml kiểm license 5 wheel và npm tree đã khóa; PR #8: Scan Python package licenses (run 47675806319, job 146165210654, SHA 49af7e9). Duyệt thay đổi license trước khi nâng gói.
- **2.1.1** — .github/workflows job tách build, phân tích nguồn, license, inventory và security scans; run 46996652456 build success. Giữ job build độc lập với quyền ký/phát hành.
- **2.1.3** — Run 47624482387 trên main: Inspect runner, Verify platform, Scan runner packages success. Lưu ImageOS/ImageVersion và thông tin môi trường cho các build tiếp theo.
- **2.1.4** — Actions workflow runners ubuntu-24.04 và venv theo code; run 46996652456 trên main success. Kiểm tra mới khi thay image runner hoặc thêm công cụ.
- **2.1.6** — GitHub-hosted runner được cấp per-job trên Actions; API environment trusted-decryption cần reviewer; không phát hiện self-hosted trong YAML. Xác minh lại nếu thêm runner hoặc SSH.
- **2.1.8** — runner-check.yml scan job Grype và inventory dpkg; run 47624482387 success; report-only cho advisory. Rà soát finding, log và quyết định chính sách mức độ khi mở rộng scan.
- **2.1.9** — database_config.py lấy dữ liệu runtime và không có password mặc định; lab manifest chạy với môi trường sạch. Duy trì secret do môi trường cấp nếu có DB ngoài lab.
- **2.2.1** — Tất cả jobs khai báo ubuntu-24.04 GitHub-hosted; run 47624482387 xác nhận platform. Giữ workers ephemeral; đánh giá riêng khi thêm self-hosted.
- **2.2.6** — Run 47624482387 Scan runner packages success; Grype quét dpkg và có schedule. Xem phát hiện scan thay vì chỉ xem job xanh vì fail-build=false.
- **2.2.7** — Git theo dõi runner labels, Harden Runner policy, cấu hình công cụ trong .github/workflows và ci/. Quản lý cấu hình provisioning bằng Git nếu thêm self-hosted.
- **2.3.1** — Mọi build step trong app-build.yml và pipeline-io.yml được version control; run 46996652456 và 47658470778. Giữ các thao tác build ngoài UI ở dạng code.
- **2.3.2** — pipeline-io.yml job Generate SBOM and verify signatures, run 47658470778 thành công; app-build.yml truyền dist theo needs. Lưu bằng chứng compare hai outputs trong PR mới.
- **2.3.4** — .github/CODEOWNERS phủ .github/workflows; active ruleset require_code_owner_review và signed commits. Giữ bằng chứng PR thay pipeline.
- **2.3.6** — pipeline-security.yml zizmor trên PR/push; local Actionlint và zizmor sạch; PR #8: Scan workflow configuration (run 47675806327, job 146165210812, SHA 49af7e9). Đưa context vào ruleset khi có đúng quyền và mốc valid.
- **2.3.7** — zizmor và CodeQL Actions; run CodeQL main 47617506718; PR #8: Scan workflow configuration (run 47675806327, job 146165210812, SHA 49af7e9); Analyze (actions) (run 47675422003, job 146163991287, SHA f1656c5). Rà soát alert và giữ scan trên PR.
- **2.3.8** — cis-scanners.yml Gitleaks quét lịch sử redacted, gồm workflow; run 46996652361 success. Duy trì detector và lưu kết quả PR mới.
- **2.4.3** — dependency-vulnerability.yml kiểm hash, PyPI TUF/Sigstore, ECDSA npm và advisory ở lock ứng dụng/4 CI locks; PR #8: Scan Python dependencies (run 47675806289, job 146165210709, SHA 49af7e9); Scan npm dependencies (run 47675806289, job 146165211033, SHA 49af7e9). Duy trì gate hash, provenance và advisory.
- **2.4.4** — app-build.yml build matrix a/b rồi cmp archive, build.info và SBOM; local trùng từng byte; PR #8: Verify reproducible build and SBOM (run 47675426954, job 146165211097, SHA f1656c5). Lưu digest mỗi bản build.
- **2.4.5** — scripts/dependency-inventory.py --sbom sinh CycloneDX 6 components; pipeline-io.yml sinh runner SPDX run 47658470778; PR #8: Verify reproducible build and SBOM (run 47675426954, job 146165211097, SHA f1656c5). Ký SBOM trên main và lưu kèm provenance.
- **3.1.5** — pip --isolated chỉ PyPI, npm ci registry.npmjs.org, policy kiểm URL/hash; local tải 5 wheel và npm ci PASS. Duy trì registry và pin trong policy khi thêm ecosystem.
- **3.1.7** — 2 lockfile + .github/dependency-policy.json; local kiểm đủ 6 version/hash và nhà phát hành. Xác minh lại các pin sau PR Dependabot.
- **3.2.2** — Run 47656115682 thành công trên main; local pip-audit lock ứng dụng + bốn CI locks và npm audit không có vulnerability; PR #8: Scan Python dependencies (run 47675806289, job 146165210709, SHA 49af7e9); Scan npm dependencies (run 47675806289, job 146165211033, SHA 49af7e9); pip-audit và npm audit local 0 finding. Theo dõi schedule với lock hiện tại và cả tool locks.
- **3.2.3** — check-dependency-artifacts.py kiểm SPDX 5 wheel và npm tree; Apache-2.0/BSD-3-Clause/MIT/MPL-2.0 được duyệt; PR #8: Scan Python package licenses (run 47675806319, job 146165210654, SHA 49af7e9). Duyệt license ngoài danh sách trước khi thay policy.
- **3.2.4** — ownership-monitor.yml kiểm npm accounts và Owner/Maintainer PyPI qua package_roles; mô phỏng đổi vai trò cùng account bị từ chối; PR #8: Verify npm package ownership (run 47675806330, job 146165210395, SHA 49af7e9). Giữ lịch kiểm tra và duyệt thay đổi baseline.
- **4.4.1** — pipeline-io.yml sinh source commit/ref/run URL và SHA-256 cho artifact; run 47658470778 success trên main. Ghi thêm SLSA provenance cho archive sau khi main chạy workflow mới.
- **5.1.3** — Gitleaks và Trivy quét tracked code, bao gồm Dockerfile và cấu hình; run 46996652361 success; PR #8: Gitleaks Secret Scanner (run 47675806389, job 146165251868, SHA 49af7e9); Trivy Security Scanner (run 47675806389, job 146165251796, SHA 49af7e9); scope có code và deployment manifest. Rà soát paths khi tách deployment repo.
- **5.1.5** — cis-scanners.yml Trivy misconfig quét IaC trong run 46996652361 trên main; PR #8: Trivy Security Scanner (run 47675806389, job 146165251796, SHA 49af7e9); Trivy misconfig có Dockerfile. Thêm phạm vi scan cho manifest khi dùng công cụ IaC khác.
- **5.1.6** — deploy-lab.py đối chiếu schema và byte; local từ chối manifest sửa đổi; PR #8: Verify and deploy to isolated lab (run 47675426954, job 146166222243, SHA f1656c5). Giữ xác minh khi chuyển tới môi trường thật.
- **5.1.7** — app-build.yml đối chiếu git get-tar-commit-id với GITHUB_SHA và manifest cùng commit; PR #8: Verify and deploy to isolated lab (run 47675426954, job 146166222243, SHA f1656c5). Pin commit/digest của repo triển khai tách riêng khi có.
- **5.2.1** — app-build.yml tự động cài và smoke-test trong runner lab; PR #8: Verify and deploy to isolated lab (run 47675426954, job 146166222243, SHA f1656c5). Đánh giá riêng khi thêm production.
- **5.2.2** — app-build.yml chạy env -i và diff -qr trên hai deployment; local trùng byte; PR #8: Verify and deploy to isolated lab (run 47675426954, job 146166222243, SHA f1656c5). Pin image nếu mở rộng production.
- **5.2.4** — database_config.py lấy runtime env; lab smoke chạy env -i và không có password mặc định. Kiểm tra riêng service/registry/production nếu bổ sung.

### Đã triển khai - chờ chạy GitHub (12)

- **1.1.8** — repository-inventory.yml job Check branches and forks; scripts/repository-inventory.py; run 47627874374 trên PR #5; PR #8: Check branches and forks (run 47675806287, job 146165210757, SHA 49af7e9); cần lịch trên main và biên bản review/cleanup. Chạy lịch trên main và ghi lần rà soát/xóa nhánh đã duyệt.
- **1.2.6** — scripts/repository-inventory.py thu visibility vào artifact; docs/CIS_OPERATIONS.vi.md theo dõi với audit log; PR #8: Check branches and forks (run 47675806287, job 146165210757, SHA 49af7e9); snapshot của repo; lịch sử visibility cần audit log toàn org. Lưu snapshot định kỳ và sự kiện đổi visibility cho toàn bộ repo.
- **2.2.3** — app-build.yml tách build, kiểm tra, OIDC attest, deploy lab và publish với token riêng; PR #8: Build application package (a) (run 47675426954, job 146164001124, SHA f1656c5); Build application package (b) (run 47675426954, job 146164000902, SHA f1656c5); vai trò ký OIDC và publish chỉ chạy main. Xác minh các job chạy trên VM tách biệt và permission theo job.
- **2.2.8** — resource-monitor.yml thu CPU/RAM/disk; run 47625012909 pass trên job mẫu. Mở rộng monitoring thực đến các build jobs và xác nhận cảnh báo có người nhận.
- **2.4.1** — app-build.yml jobs Sign and verify build outputs and SBOM, Verify and publish attested release assets. Admin cấu hình immutable release, tag rule và reviewer; xác minh từng asset bản phát hành.
- **2.4.2** — requirements.lock, package-lock.json, ci/*.lock cố định artifact; uses pin SHA; Gitleaks kiểm SHA-256. PR chạy lock checks; rà soát công cụ lồng trong actions và runner image cập nhật.
- **2.4.6** — app-build.yml attest-sbom ký predicate gắn digest; verify-build-attestations.sh xác minh ref/digest và CycloneDX. Chạy trên main đã bảo vệ và lưu output gh attestation verify.
- **3.1.3** — app-build.yml attest-build-provenance và scripts/verify-build-attestations.sh. Chạy main, đối chiếu chứng thực đúng workflow và exact source SHA.
- **3.1.6** — app-build.yml ký SBOM độc lập và ký predicate gắn archive; scripts/verify-build-attestations.sh. Chạy main, lưu signed CycloneDX và xác minh gắn với archive.
- **4.1.1** — app-build.yml giới hạn job ký OIDC vào main; verifies archive/build.info/SBOM. Chạy trên main và thử xác minh ngoài workflow.
- **4.1.2** — artifact-encryption.yml tải ciphertext; scripts/artifact-crypto.py local round trip và tamper PASS; PR #8: Verify artifact encryption in isolation (run 47675806290, job 146165210370, SHA 49af7e9); fixture round trip/sai khóa/tamper; upload thật chỉ dispatch main. Chạy GitHub với recipient setup; xác nhận artifact không chứa plaintext.
- **4.2.1** — app-build.yml quyền id-token/attestations chỉ trong job ký; verify-build-attestations.sh khóa signer. Chứng minh một workflow, SHA, ref hoặc runner khác bị từ chối.

### Cần chạy script gh/UI (37)

- **1.1.3** — Ruleset 28615472 yêu cầu 2 approvals; PR #8 có trạng thái REVIEW_REQUIRED; chưa có chứng cứ MFA của reviewers. Org Owner xác minh 2FA, ghi PR có hai reviewer đủ điều kiện.
- **1.1.9** — Ruleset 28615472 có 9 context; docs/default-branch-ruleset.json có 13; docs/evidence/github-pr-8.json ghi trạng thái từng job. Chạy PR mẫu xanh, áp dụng --ruleset, kiểm tra thiếu check bị chặn.
- **1.1.15** — scripts/github-setup/setup.sh --merge-team; rules đang đọc chưa có Update rule. Org Owner chọn team Write và thử allowed/denied merge.
- **1.1.19** — API ruleset 28615472 có updated_at; docs/CIS_OPERATIONS.vi.md quy trình lưu audit log. Org Owner xuất hành động tạo/sửa/xóa ruleset và bằng chứng lưu định kỳ.
- **1.2.2** — scripts/github-setup/setup.sh --org đặt members_can_create_repositories=false. Org Owner áp dụng rồi kiểm tra bằng tài khoản non-owner.
- **1.2.3** — docs/REMAINING_GITHUB_SETTINGS.vi.md phần Member privileges; schema REST PATCH org thiếu trường cho lệnh hạn chế xóa repo. Org Owner giới hạn xóa/chuyển repo trong UI và lưu bằng chứng.
- **1.2.4** — docs/REMAINING_GITHUB_SETTINGS.vi.md phần Member privileges. Org Owner kiểm tra quyền xóa issue trong UI và các vai trò được cấp.
- **1.2.7** — docs/CIS_OPERATIONS.vi.md quy trình rà soát repo hằng tháng; API org liệt kê 2 repo active. Owner đối chiếu last activity, lưu quyết định và archive repo đủ điều kiện.
- **1.3.1** — docs/CIS_OPERATIONS.vi.md kiểm kê thành viên và outside collaborators. Org Owner xem lần hoạt động, lập danh sách và ghi bằng chứng thu hồi quyền.
- **1.3.2** — docs/REMAINING_GITHUB_SETTINGS.vi.md phần Member privileges; API org payload không trả policy tạo team. Org Owner kiểm tra quyền tạo team và lựa chọn theo gói.
- **1.3.3** — docs/CIS_OPERATIONS.vi.md quy trình rà soát Owner; chưa có inventory vai trò đặc quyền đầy đủ. Org Owner xuất danh sách Owner, kiểm tra số tối thiểu theo chính sách và quyền dự phòng.
- **1.3.4** — Repo chính hiện có protected main; docs/REMAINING_GITHUB_SETTINGS.vi.md phần Authentication security. Org Owner cưỡng chế MFA cho contributor đủ quyền, kiểm tra outside collaborators.
- **1.3.5** — GET org metadata không cung cấp two_factor_requirement_enabled cho token hiện tại. Org Owner kiểm tra Require two-factor authentication và lưu bằng chứng thực thi.
- **1.3.7** — Repo có bốn CODEOWNER nhưng quyền Admin của từng người chưa được chứng minh. Repo Admin xuất effective roles và chỉ định đúng hai Admin theo benchmark.
- **1.3.8** — scripts/github-setup/setup.sh --org đặt default_repository_permission=none. Org Owner áp dụng và kiểm tra quyền thừa kế.
- **1.3.9** — API org: is_verified=false. Org Owner hoàn tất xác minh DNS cho domain do org sở hữu.
- **1.3.13** — docs/CIS_OPERATIONS.vi.md có quy trình audit log và alert theo tổ chức; chưa có bằng chứng SIEM. Owner cấu hình alert cho hành vi SCM bất thường và kiểm tra thông báo.
- **1.4.1** — docs/REMAINING_GITHUB_SETTINGS.vi.md phần Third-party access. Owner cấu hình phê duyệt app, thử yêu cầu cài bằng non-owner.
- **1.4.2** — docs/CIS_OPERATIONS.vi.md quy trình rà soát installation mỗi quý. Owner kiểm kê thời điểm sử dụng theo app, duyệt thu hồi app stale.
- **1.4.3** — docs/CIS_OPERATIONS.vi.md kiểm kê phạm vi app/repo và permissions. Owner xác minh quyền mỗi installation và lưu quyền tối thiểu đã chọn.
- **1.4.4** — setup.sh --webhook hỗ trợ HTTPS/TLS/secret; API hooks trả 403. Admin dùng token phù hợp, kiểm tra HMAC receiver và thử delivery.
- **2.1.2** — actions đều pin SHA ở workflow; ci/*.lock và requirements.lock; runner ubuntu-24.04 là image cập nhật. Admin áp dụng SHA pinning, đánh giá image bất biến và override được kiểm soát.
- **2.1.5** — Actions jobs khai báo GITHUB_TOKEN contents:read mặc định; setup.sh và runbook về quyền Actions. Admin xác minh repo permissions, hạn chế dispatch và thay đổi environment.
- **2.1.7** — artifact-encryption.yml dùng ARTIFACT_DECRYPTION_PRIVATE_KEY_PEM trong trusted-decryption; API env secret trả 403. Admin xác minh scope, rotation, không trùng secret repo/org, thực hiện run có duyệt.
- **2.1.10** — setup.sh xoay repo webhook; docs/REMAINING_GITHUB_SETTINGS.vi.md yêu cầu kiểm tra receiver của hệ thống build. Kiểm kê webhook build và xác minh TLS, ký payload, replay.
- **2.1.11** — docs/REMAINING_GITHUB_SETTINGS.vi.md quyền Actions/Repo Admin; chưa đầy đủ effective roles. Xác minh số Admin tối thiểu và quyền inherited trên org/repo.
- **2.2.4** — runner-check.yml Harden Runner egress block ở workflow mẫu; run 47624482387 Check network success. Tạo allowlist cho từng workflow và xác minh traffic denied trên toàn bộ workers.
- **2.3.5** — Workflow events PR/push/schedule và release thủ công có environment; Actions permissions 403. Admin đánh giá dispatch, fork approval, app tokens và quyền Write.
- **3.1.1** — Local 5 PyPI attestation, 1 npm ECDSA, 6 lock hashes đã kiểm; mã pin Actions; API Actions permissions 403. Admin kiểm Actions allowlist theo benchmark, chạy TUF online trên GitHub và lưu bằng chứng.
- **3.1.2** — docs/CIS_OPERATIONS.vi.md yêu cầu SBOM theo nhà cung cấp; local app SBOM chỉ là inventory. Thu và xác minh SBOM của từng supplier/action, ghi quyết định khi thiếu.
- **3.1.4** — API dependency-graph/sbom xác nhận requests và is-number trong snapshot; lock/SBOM của PR có 6 package, chưa có bằng chứng GitHub graph main đủ bốn phụ thuộc Python gián tiếp. Sau khi merge, đối chiếu Dependency Graph với cả hai lockfile và lấp thiếu transitive bằng dependency submission nếu cần.
- **3.2.1** — Enforce approved dependency policy kiểm đủ 6 gói; docs/CIS_OPERATIONS.vi.md áp dụng ở mức org. Owner triển khai chính sách bắt buộc xuyên các repo, chứng minh từ chối gói chưa duyệt.
- **4.1.3** — API trusted-decryption có reviewer, prevent_self_review=true, branch main; secrets HTTP 403; PR #8 bước dùng khóa riêng skip theo điều kiện workflow. Xác minh secret phạm vi, tắt admin bypass, duyệt và chạy authorized-decryption trên main.
- **4.2.2** — API hiện chỉ có trusted-decryption; release-publishing và quyền job đã khai báo ở app-build.yml và setup.sh. Tạo environment, khóa tag/immutability, kiểm tra repo publishers và quyền upload.
- **4.3.4** — setup.sh --webhook quản lý repo webhook; API hooks 403. Xác minh HTTPS, HMAC, replay và đã loại bỏ webhook không dùng.
- **5.1.2** — CODEOWNERS và ruleset kiểm thay đổi manifest trong Git, docs/CIS_OPERATIONS.vi.md audit; chưa có audit deployment thực. Xuất sự kiện deployment/config; nối audit log cho môi trường production.
- **5.1.4** — deployment/lab-manifest.json ở repo public; chưa có ACL môi trường thực. Định cấu hình IAM theo vai trò trên repo deployment và xác minh Read/Write.

### Ngoài phạm vi / Cần Enterprise (16)

- **1.3.6** — docs/REMAINING_GITHUB_SETTINGS.vi.md phần domain/IdP; lab không xác minh domain doanh nghiệp; docs/cis-exceptions.md có căn cứ và điều kiện mở lại cho mã 1.3.6. Xác định domain được duyệt, triển khai qua IdP/enterprise phù hợp và kiểm tra lời mời.
- **1.3.10** — API org is_verified=false; docs/REMAINING_GITHUB_SETTINGS.vi.md về email notifications; docs/cis-exceptions.md có căn cứ và điều kiện mở lại cho mã 1.3.10. Xác minh domain, kiểm tra gói hỗ trợ và giới hạn notification ở Org Settings.
- **1.3.11** — docs/REMAINING_GITHUB_SETTINGS.vi.md về SSH CA; chưa có SSH CA của tổ chức trong phạm vi lab; docs/cis-exceptions.md có căn cứ và điều kiện mở lại cho mã 1.3.11. Enterprise Owner cấu hình CA, kiểm thử cấp và thu hồi SSH certificate khi áp dụng.
- **1.3.12** — docs/REMAINING_GITHUB_SETTINGS.vi.md về IP allow list; docs/cis-exceptions.md có căn cứ và điều kiện mở lại cho mã 1.3.12. Enterprise Owner xác định mạng egress, thử chính sách IP theo phạm vi.
- **2.2.2** — Workflow config/commands từ repo; workers tải actions và dependency đã khóa trong job; docs/cis-exceptions.md có căn cứ và điều kiện mở lại cho mã 2.2.2. Muốn đạt đầy đủ, cung cấp image và môi trường có sẵn cho worker không phụ thuộc tải runtime.
- **2.2.5** — runner-check.yml dùng Harden Runner ở job mẫu; chưa có runtime security toàn bộ workers; docs/cis-exceptions.md có căn cứ và điều kiện mở lại cho mã 2.2.5. Triển khai runtime giám sát/phòng vệ thống nhất ở môi trường build được quản trị.
- **2.3.3** — Actions artifacts thu output với retention 1–7 ngày; cùng hệ sinh thái GitHub với nguồn; docs/cis-exceptions.md có căn cứ và điều kiện mở lại cho mã 2.3.3. Chọn kho lưu trữ riêng tư và độc lập, thiết lập IAM và upload pipeline.
- **4.2.3** — Lab không quản trị private package registry; CI chỉ tiêu thụ npm và PyPI public; docs/cis-exceptions.md có căn cứ và điều kiện mở lại cho mã 4.2.3. Khi thêm registry, cưỡng chế MFA cho nhóm publisher và admin.
- **4.2.4** — Lab không quản trị private package registry; docs/REMAINING_GITHUB_SETTINGS.vi.md có kế hoạch IAM/SSO; docs/cis-exceptions.md có căn cứ và điều kiện mở lại cho mã 4.2.4. Kết nối quản lý user tập trung khi thêm registry.
- **4.2.5** — Repo và lab release artifacts có phạm vi public; ciphertext chỉ là fixture bảo vệ; docs/cis-exceptions.md có căn cứ và điều kiện mở lại cho mã 4.2.5. Dùng private registry/storage với anonymous disabled, thử truy cập không đăng nhập.
- **4.2.6** — Chưa có private package registry trong lab; docs/cis-exceptions.md có căn cứ và điều kiện mở lại cho mã 4.2.6. Chọn, ghi và rà soát nhóm administrator tối thiểu khi tạo registry.
- **4.3.1** — app-build.yml xác minh asset trước GitHub Release; lab không có policy admission của package registry; docs/cis-exceptions.md có căn cứ và điều kiện mở lại cho mã 4.3.1. Bật và kiểm thử policy từ chối artifact thiếu hoặc sai chữ ký ở registry.
- **4.3.2** — Script verify-build-attestations.sh kiểm asset của commit riêng; chưa có tổ chức quản trị registry; docs/cis-exceptions.md có căn cứ và điều kiện mở lại cho mã 4.3.2. Kiểm kê phiên bản trong registry và xác minh toàn bộ digest/chữ ký khi có registry.
- **4.3.3** — Lab không có private package registry; docs/CIS_OPERATIONS.vi.md yêu cầu audit IAM và config; docs/cis-exceptions.md có căn cứ và điều kiện mở lại cho mã 4.3.3. Bật, xuất và định kỳ rà soát audit log registry khi triển khai.
- **5.1.1** — deployment/lab-manifest.json tách thành directory trong repo nguồn; lab chưa có repo deployment riêng; docs/cis-exceptions.md có căn cứ và điều kiện mở lại cho mã 5.1.1. Tạo deployment repo riêng cho môi trường thực và kiểm tra quyền.
- **5.2.3** — Không có production đích trong deployment lab; docs/cis-exceptions.md có căn cứ và điều kiện mở lại cho mã 5.2.3. Cấu hình production environment có approvals, IAM và audit trước khi triển khai thực.

### Ngoại lệ có tài liệu (1)

- **3.1.8** — docs/cis-exceptions.md và docs/evidence/certifi-age.json: 22 ứng viên đủ tuổi và tương thích có PYSEC-2026-4320; bản vá 0 advisory, status EXCEPTION đúng pin. Repo Admin và Security duyệt; xóa ngoại lệ sau 2026-12-17 16:21:07 UTC nếu advisory sạch. Đánh giá tuổi tool locks riêng.
