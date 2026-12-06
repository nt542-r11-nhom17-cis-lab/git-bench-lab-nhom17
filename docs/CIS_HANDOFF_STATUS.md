# Bàn giao CIS GitHub Benchmark v1.2.0

Nhánh work, PR #8, checkpoint ban đầu 1483cf2. Hồ sơ ngày 2026-12-07. **120/120 mã đã được phân loại và có bước xử lý cụ thể.** [Báo cáo nộp bài](BAO_CAO_TONG_KET_CIS.md) · [PR #8](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/pull/8)

| Trạng thái | Số mục |
| --- | ---: |
| Đạt - đã xác minh | 63 |
| Đã tự động hóa - cần áp dụng hoặc xác nhận trên GitHub | 17 |
| Có quy trình - cần quyết định hoặc chứng cứ của Owner | 23 |
| Có hồ sơ đề nghị ngoại lệ | 17 |

**Xác minh thêm 9 mã**: 1.1.8, 1.3.7, 2.2.3, 2.2.8, 2.4.6, 3.1.4, 4.1.1, 4.1.2, 4.2.1. Mục đã xác minh giữ ngày chứng cứ gốc nếu lần này không chạy lại. Mục có script, quy trình hoặc ngoại lệ giữ bằng chứng đúng phạm vi quan sát.

### Kiểm chứng và bằng chứng

- **OIDC thật.** Run 47678630687 ký ba output và predicate CycloneDX. Gh xác minh digest, workflow, SHA, ref và hosted runner; từ chối dữ liệu sửa và ref không phù hợp. API công khai của GitHub trả 0 bản phát hành khi chụp, nên release production ghi bằng chứng riêng sau khi publish. [OIDC run](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47678630687) · [Provenance](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/attestations/77148142) · [SBOM đã ký](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/attestations/77148150)
- **Build và mã hóa.** Artifact tài nguyên của cả hai runner build, so sánh output và hai deployment trên run 47677990217. Run 47679674994 thực hiện mã hóa, upload, tải đúng ID và giải mã fixture; kiểm sai khóa và tamper. [Build](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47677990217) · [Mã hóa](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47679674994)
- **Inventory.** Run 47677990278 trả 9 nhánh, 0 nhánh cũ, 2 repo public và 0 chênh lệch. API collaborators phân trang trả 2 Repo Admin hiệu lực. [Inventory](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47677990278)
- **Local.** Bash syntax, YAML/Python/JSON, Actionlint, zizmor, Bandit, git diff --check; lock bốn công cụ và allowlist SHA; CycloneDX chứa bốn cạnh từ Requests và snapshot submission chứa cả npm/PyPI. Mock áp chính sách đầy đủ, giữ context/integration cũ, phục hồi Actions policy nếu PUT allowlist lỗi và vẫn chạy nhóm sau. Mock release tạo draft, kiểm SHA-256, thử lại không tạo bản trùng và chặn publish khi hash sai.
- **Các lỗi CI đã sửa.** Run 47677713500 cho thấy signer cũ từ chối CycloneDX; bản ký generic thành công. Actionlint run 47678636924 báo SC2012 trên bước kiểm file; bản sử dụng glob Bash kiểm đúng hai file thường và run 47678881175 xanh. [Actionlint run](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47678881175). Tải fixture bằng đúng ID và yêu cầu thư mục phẳng đã xác nhận trên run 47679674994.


## Trạng thái GitHub

Snapshot 2026-12-06T17:34:07Z, source PR a276b15, trạng thái BLOCKED / REVIEW_REQUIRED. Main vẫn được bảo vệ và yêu cầu hai approvals. Các endpoint repo/org phụ thuộc token/gói; 403 và quyền đọc được lưu trong snapshot. Script --audit là chỉ đọc. Phần --apply được chạy với CLI mô phỏng để thử đủ nhóm, rollback policy nếu allowlist lỗi và chạy tiếp. Thiết lập thật cần nhóm trưởng cấp quyền. [Snapshot API và run theo SHA](evidence/cis-final-2026-12-07.json)

## Bằng chứng và hành động theo từng mã

### Đạt - đã xác minh (63)

- **1.1.1** — Git: HEAD gốc a732daf trùng origin/main; lịch sử b155ed4..a732daf và file được Git theo dõi. Duy trì mọi thay đổi qua PR.
- **1.1.2** — .github/workflows/source-review.yml; API xác nhận issue #7 là issue thật, PR #8 có Closes #7; PR #8: Link change to tracked task (run 47675806288, job 146165210792, SHA 49af7e9). Duy trì issue và kiểm tra truy vết cho PR tiếp theo.
- **1.1.4** — API rules/branches/main: dismiss_stale_reviews_on_push=true. Lưu PR mẫu có commit mới làm mất approval.
- **1.1.5** — API rules/branches/main: dismissal_restriction.enabled, allowed actor RepositoryRole 5. Kiểm tra thay đổi actor trong audit log.
- **1.1.6** — .github/CODEOWNERS có 4 reviewer cho toàn bộ paths; file hiện diện trên main a732daf. Rà soát quyền Write khi người phụ trách thay đổi.
- **1.1.7** — API rules/branches/main: require_code_owner_review=true. Duy trì danh sách CODEOWNERS có quyền Write.
- **1.1.8** — Run 47677990278, job 146172143261: 9 nhánh, 0 nhánh 90 ngày; workflow loại nhánh bảo vệ và PR đang mở khỏi danh sách xem xét.. Repo Admin xem artifact repository-inventory hằng tuần và ghi quyết định khi xuất hiện nhánh stale.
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
- **1.3.7** — gh api repos/.../collaborators?affiliation=all&per_page=100, lọc permissions.admin=true theo tất cả trang: 2 Repo Admin hiệu lực.. Repo Admin rà lại khi thay đổi vai trò hoặc thành viên team.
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
- **2.2.3** — Run 47677990217: matrix a/b, compare và deploy trên job tách; app-build.yml cấp id-token/attestations ở signer, contents-write ở publish/submission; work proof 47677983868.. Giữ quyền ở job tách biệt khi bổ sung cloud deployment.
- **2.2.6** — Run 47624482387 Scan runner packages success; Grype quét dpkg và có schedule. Xem phát hiện scan thay vì chỉ xem job xanh vì fail-build=false.
- **2.2.7** — Git theo dõi runner labels, Harden Runner policy, cấu hình công cụ trong .github/workflows và ci/. Quản lý cấu hình provisioning bằng Git nếu thêm self-hosted.
- **2.2.8** — Run 47677990217 tải hai artifact tài nguyên 15999861725 và 15999777930; monitor-build.sh đo CPU/RAM/disk, phát ::warning:: ở 85% và trả nguyên mã lỗi build.. Maintainer theo dõi annotations Actions của từng worker build và cập nhật ngưỡng theo sức chứa runner.
- **2.3.1** — Mọi build step trong app-build.yml và pipeline-io.yml được version control; run 46996652456 và 47658470778. Giữ các thao tác build ngoài UI ở dạng code.
- **2.3.2** — pipeline-io.yml job Generate SBOM and verify signatures, run 47658470778 thành công; app-build.yml truyền dist theo needs. Lưu bằng chứng compare hai outputs trong PR mới.
- **2.3.4** — .github/CODEOWNERS phủ .github/workflows; active ruleset require_code_owner_review và signed commits. Giữ bằng chứng PR thay pipeline.
- **2.3.6** — pipeline-security.yml zizmor trên PR/push; local Actionlint và zizmor sạch; PR #8: Scan workflow configuration (run 47675806327, job 146165210812, SHA 49af7e9). Đưa context vào ruleset khi có đúng quyền và mốc valid.
- **2.3.7** — zizmor và CodeQL Actions; run CodeQL main 47617506718; PR #8: Scan workflow configuration (run 47675806327, job 146165210812, SHA 49af7e9); Analyze (actions) (run 47675422003, job 146163991287, SHA f1656c5). Rà soát alert và giữ scan trên PR.
- **2.3.8** — cis-scanners.yml Gitleaks quét lịch sử redacted, gồm workflow; run 46996652361 success. Duy trì detector và lưu kết quả PR mới.
- **2.4.3** — dependency-vulnerability.yml kiểm hash, PyPI TUF/Sigstore, ECDSA npm và advisory ở lock ứng dụng/4 CI locks; PR #8: Scan Python dependencies (run 47675806289, job 146165210709, SHA 49af7e9); Scan npm dependencies (run 47675806289, job 146165211033, SHA 49af7e9). Duy trì gate hash, provenance và advisory.
- **2.4.4** — app-build.yml build matrix a/b rồi cmp archive, build.info và SBOM; local trùng từng byte; PR #8: Verify reproducible build and SBOM (run 47675426954, job 146165211097, SHA f1656c5). Lưu digest mỗi bản build.
- **2.4.5** — scripts/dependency-inventory.py --sbom sinh CycloneDX 6 components; pipeline-io.yml sinh runner SPDX run 47658470778; PR #8: Verify reproducible build and SBOM (run 47675426954, job 146165211097, SHA f1656c5). Ký SBOM trên main và lưu kèm provenance.
- **2.4.6** — Run 47678630687 job 146174189030 ký SBOM như subject và predicate CycloneDX gắn archive, gh attestation verify thành công.. Giữ gate khi publish main và lưu link attestation với bản phát hành.
- **3.1.4** — SBOM mới theo lockfile giám sát 6 package và 4 cạnh từ Requests; dependency-submission.py xác minh snapshot local; app-build.yml gửi npm/PyPI graph trên main.. Sau merge đối chiếu Dependency Graph GitHub với lock. Duy trì kiểm đủ transitive và review mỗi lần nâng cấp.
- **3.1.5** — pip --isolated chỉ PyPI, npm ci registry.npmjs.org, policy kiểm URL/hash; local tải 5 wheel và npm ci PASS. Duy trì registry và pin trong policy khi thêm ecosystem.
- **3.1.7** — 2 lockfile + .github/dependency-policy.json; local kiểm đủ 6 version/hash và nhà phát hành. Xác minh lại các pin sau PR Dependabot.
- **3.2.2** — Run 47656115682 thành công trên main; local pip-audit lock ứng dụng + bốn CI locks và npm audit không có vulnerability; PR #8: Scan Python dependencies (run 47675806289, job 146165210709, SHA 49af7e9); Scan npm dependencies (run 47675806289, job 146165211033, SHA 49af7e9); pip-audit và npm audit local 0 finding. Theo dõi schedule với lock hiện tại và cả tool locks.
- **3.2.3** — check-dependency-artifacts.py kiểm SPDX 5 wheel và npm tree; Apache-2.0/BSD-3-Clause/MIT/MPL-2.0 được duyệt; PR #8: Scan Python package licenses (run 47675806319, job 146165210654, SHA 49af7e9). Duyệt license ngoài danh sách trước khi thay policy.
- **3.2.4** — ownership-monitor.yml kiểm npm accounts và Owner/Maintainer PyPI qua package_roles; mô phỏng đổi vai trò cùng account bị từ chối; PR #8: Verify npm package ownership (run 47675806330, job 146165210395, SHA 49af7e9). Giữ lịch kiểm tra và duyệt thay đổi baseline.
- **4.1.1** — Run 47678630687 ký đủ ba release-shaped assets trong chính workflow và gh attestation verify từng digest; các report CI được phân loại riêng.. Sau merge kiểm chữ ký cho release thật trước phân phối.
- **4.1.2** — Run 47679674994, job 146177548087: RSA/AES-GCM, tải đúng ID ciphertext, kiểm hai tệp thường và decrypt thành công; sai khóa và tamper bị từ chối.. Dispatch main với protected recipient khi cần chứng minh khóa vận hành thật.
- **4.2.1** — gh attestation verify trên run 47678630687 khóa repository, workflow, SHA, source ref và hosted runner; test work certificate dưới policy main bị từ chối.. Giữ việc xác minh danh tính ký cho mọi release và mở lại nếu thay provider.
- **4.4.1** — pipeline-io.yml sinh source commit/ref/run URL và SHA-256 cho artifact; run 47658470778 success trên main. Ghi thêm SLSA provenance cho archive sau khi main chạy workflow mới.
- **5.1.3** — Gitleaks và Trivy quét tracked code, bao gồm Dockerfile và cấu hình; run 46996652361 success; PR #8: Gitleaks Secret Scanner (run 47675806389, job 146165251868, SHA 49af7e9); Trivy Security Scanner (run 47675806389, job 146165251796, SHA 49af7e9); scope có code và deployment manifest. Rà soát paths khi tách deployment repo.
- **5.1.5** — cis-scanners.yml Trivy misconfig quét IaC trong run 46996652361 trên main; PR #8: Trivy Security Scanner (run 47675806389, job 146165251796, SHA 49af7e9); Trivy misconfig có Dockerfile. Thêm phạm vi scan cho manifest khi dùng công cụ IaC khác.
- **5.1.6** — deploy-lab.py đối chiếu schema và byte; local từ chối manifest sửa đổi; PR #8: Verify and deploy to isolated lab (run 47675426954, job 146166222243, SHA f1656c5). Giữ xác minh khi chuyển tới môi trường thật.
- **5.1.7** — app-build.yml đối chiếu git get-tar-commit-id với GITHUB_SHA và manifest cùng commit; PR #8: Verify and deploy to isolated lab (run 47675426954, job 146166222243, SHA f1656c5). Pin commit/digest của repo triển khai tách riêng khi có.
- **5.2.1** — app-build.yml tự động cài và smoke-test trong runner lab; PR #8: Verify and deploy to isolated lab (run 47675426954, job 146166222243, SHA f1656c5). Đánh giá riêng khi thêm production.
- **5.2.2** — app-build.yml chạy env -i và diff -qr trên hai deployment; local trùng byte; PR #8: Verify and deploy to isolated lab (run 47675426954, job 146166222243, SHA f1656c5). Pin image nếu mở rộng production.
- **5.2.4** — database_config.py lấy runtime env; lab smoke chạy env -i và không có password mặc định. Kiểm tra riêng service/registry/production nếu bổ sung.

### Đã tự động hóa - cần áp dụng hoặc xác nhận trên GitHub (17)

- **1.1.9** — setup.sh apply_branch_rules đọc PR #8 kiểm cả 13 context; ruleset đang hiệu lực bắt buộc 9; mock chứng minh thiếu context sẽ giữ ruleset hiện tại.. Repo Admin chạy setup.sh --apply để thêm context sau khi tất cả đã xanh.
- **1.1.15** — setup.sh apply_merge_team tạo ruleset cập nhật default branch với bypass mode Pull request cho team đã duyệt; mock đạt.. Org Owner chỉ định slug team có Write qua CIS_MERGE_TEAM, chạy --apply và kiểm PR bằng tài khoản trong/ngoài team.
- **1.2.2** — setup.sh apply_org_settings PATCH members_can_create_repositories=false cho active Owner; mock API đạt.. Org Owner chạy --apply, xác minh thành viên thường không tạo được repo.
- **1.2.6** — Inventory run 47677990278 thấy 2 repo public, drift 0; baseline .github/public-repository-inventory.json cảnh báo thay đổi; --audit có truy vấn repo.access.. Org Owner đối chiếu sự kiện repo.access trên Audit log. Khi repo mất khỏi public snapshot, xác nhận là đổi visibility hay xóa.
- **1.3.8** — setup.sh apply_org_settings PATCH default_repository_permission=none; mock API đạt.. Org Owner chạy --apply và kiểm một thành viên không có quyền team kế thừa.
- **1.4.4** — setup.sh kiểm webhook hoạt động và TLS, xoay HMAC qua webhook config với file đầu vào; mock API đạt, GET thật HTTP 403.. Repo Admin chạy --apply, cung cấp secret thống nhất với receiver và xác nhận delivery HMAC hợp lệ/sai.
- **2.1.2** — setup.sh đặt sha_pinning_required; CI check-build-policy kiểm SHA đầy đủ và lock hash; runner ubuntu-24.04 là ảnh do GitHub cập nhật.. Repo Admin chạy --apply; Maintainer duyệt thay đổi runner và ghi kế hoạch ảnh immutable nếu mở rộng phạm vi.
- **2.1.5** — setup.sh đặt Actions token read và giữ policy hạn chế cũ; apply_environment cố định main, reviewer và prevent-self-review.. Repo Admin chạy --apply, đối chiếu actor có quyền dispatch và thử từ tài khoản không được cấp Write.
- **2.1.7** — setup.sh kiểm sự tồn tại của public-key variable và secret environment, so fingerprint nếu cấp khóa mới; API secret thật HTTP 403.. Admin chạy --apply với khóa đã duyệt nếu thiếu, xác minh dùng đúng environment và chạy decrypt có approval.
- **2.1.10** — setup.sh bật kiểm TLS và chỉ xoay secret ở webhook HTTPS đã chọn; TLS receiver ngoài repo do Owner vận hành.. Admin chạy --apply, kiểm HMAC và chống replay tại receiver của CI.
- **2.3.5** — setup.sh áp quyền token mặc định read, ruleset và môi trường; dựa trên quyền write/changes của GitHub với manual dispatch.. Repo Admin chạy --apply rồi kiểm quyền trigger và fork approval setting phù hợp với public repo.
- **2.4.1** — OIDC run 47678630687 ký build.info, archive và SBOM; app-build.yml chỉ publish draft sau khi hash từng asset khớp và tag trỏ main; mock publish/retry/tamper đạt.. Sau merge và --apply, chọn tag main đã duyệt, chạy release thật, lưu release ID và attestations. Public repo chưa có release lịch sử tại snapshot.
- **2.4.2** — check-build-policy.py xác minh 4 CI locks, 13 workflows và allowlist action SHA; Gitleaks và Actionlint checksum; build deps npm/PyPI hash; image hosted vẫn là nhãn ubuntu-24.04.. Repo Admin áp SHA pinning; Maintainer dùng ảnh immutable theo digest và duyệt dependency runtime do vendor quản nếu đưa vào phạm vi bắt buộc.
- **3.1.1** — 5 PyPI wheel attestations và ECDSA npm đã xác minh ở CI; setup.sh khai báo SHA và allowlist gồm cả composite setup-trivy đã kiểm.. Repo Admin áp allowlist; rà soát supplier, package signatures và runtime plugin của action khi thay pin.
- **4.1.3** — API trusted-decryption: main-only, prevent-self-review và admin bypass tắt; setup.sh kiểm scope secret, protected decrypt của PR skip đúng điều kiện.. Admin chạy --apply; dispatch Protected Artifact ở main và reviewer duyệt job giải mã.
- **4.2.2** — setup.sh đồng bộ release environment/reviewers, tag rules và immutable release, chỉ đặt biến bật release nếu admin bypass đã tắt.. Admin chạy --apply và kiểm danh sách publishers. Tắt bypass trong UI nếu script báo và xác nhận tag/version đã duyệt.
- **4.3.4** — setup.sh --apply kiểm TLS cho webhook hiện hữu, hỗ trợ HMAC có secret đã duyệt; receiver được đề cập trong runbook.. Chạy --apply, xác minh HMAC/body nguyên vẹn và chống replay tại receiver. Thu hồi webhook dư sau quyết định Owner.

### Có quy trình - cần quyết định hoặc chứng cứ của Owner (23)

- **1.1.3** — Ruleset 28615472 yêu cầu hai approvals; GitHub trả REVIEW_REQUIRED cho PR #8; audit org chưa thấy trường two_factor_requirement_enabled.. Hai reviewers đủ điều kiện phê duyệt PR #8; Org Owner xác nhận MFA của reviewers trong ảnh audit.
- **1.1.19** — setup.sh --audit đọc ruleset và truy vấn org audit log; quyền tích hợp không có log sự kiện toàn tổ chức.. Org Owner xuất repository_ruleset events từ Audit log, thử một thay đổi quản lý có ghi log và lưu biên bản.
- **1.2.3** — OpenAPI GET org có members_can_delete_repositories; PATCH org thiếu trường ghi; docs/REMAINING_GITHUB_SETTINGS.vi.md mục Member privileges.. Org Owner áp giới hạn xóa/chuyển repo ở Member privileges và lưu chính sách quyền.
- **1.2.4** — OpenAPI GET org có members_can_delete_issues; PATCH org thiếu trường ghi; runbook Member privileges.. Org Owner tắt quyền xóa issue cho thành viên thường trong Member privileges, kiểm tài khoản thử.
- **1.2.7** — Run 47677990278 thu pushed_at và archived từ hai repo public, lưu artifact; docs/CIS_OPERATIONS.vi.md quy trình archive.. Owner duyệt lịch sử hoạt động mỗi tháng, xác nhận chủ sở hữu và archive đối tượng đã được duyệt.
- **1.3.1** — docs/CIS_OPERATIONS.vi.md xác định owner và quy trình rà soát; REST public không cung cấp thời điểm hoạt động toàn bộ thành viên.. Org Owner đối chiếu người dùng, outside collaborators và sao lưu quyết định thu hồi quyền định kỳ.
- **1.3.2** — GET org có members_can_create_teams, schema PATCH không có trường ghi; runbook Member privileges.. Org Owner cấu hình tạo team tại Member privileges nếu tính năng khả dụng ở gói, lưu bằng chứng.
- **1.3.3** — setup.sh --audit đếm Owner nhìn thấy qua API; token tích hợp không thấy private membership.. Org Owner mở People hoặc chạy audit với token có read:org, lưu tổng Owner và quyết định giữ quyền.
- **1.3.4** — Ruleset kiểm reviewers; REST org không trả trạng thái MFA của contributor cho token tích hợp.. Org Owner áp MFA, kiểm outside collaborators và bằng chứng trước khi cấp Write hoặc merge.
- **1.3.5** — Schema PATCH org không có two_factor_requirement_enabled; --audit đọc trường này nếu token đủ quyền.. Org Owner mở Authentication security và bật Require two-factor authentication, lưu số người tuân thủ.
- **1.3.9** — REST org trả is_verified=false; lab chưa có domain sở hữu được xác minh.. Org Owner thêm domain của mình, tạo DNS TXT và hoàn tất Verify trong Verified and approved domains.
- **1.3.13** — CodeQL, zizmor và Gitleaks thực thi trên PR; docs/CIS_OPERATIONS.vi.md quy trình giám sát, chưa có alert audit toàn org.. Owner chọn nguồn audit, kênh thông báo được duyệt, tạo sự kiện mẫu và ghi bằng chứng trigger/triage.
- **1.4.1** — Runbook Third-party access mô tả phê duyệt theo tổ chức; không có policy yêu cầu duyệt installation bằng API repo.. Org Owner bật quy trình phê duyệt ứng dụng và thử yêu cầu từ tài khoản thường.
- **1.4.2** — docs/CIS_OPERATIONS.vi.md quy trình kiểm kê installation mốc dùng gần nhất và tách app không sử dụng.. Org Owner kiểm danh sách Third-party access và phê duyệt thu hồi từng app stale.
- **1.4.3** — docs/CIS_OPERATIONS.vi.md ghi kiểm app permissions, phạm vi repo và loại token; không đọc được toàn bộ installation.. Org Owner đối chiếu quyền của từng app với use case đã duyệt và lưu thay đổi quyền.
- **2.1.11** — --audit trả 2 Admin hiệu lực của repo; danh sách admin của build service/organization còn cần đối chiếu quyền.. Org Owner kiểm chứng quyền quản lý Actions ở repo/org và bảo đảm số quản trị viên ở mức tối thiểu.
- **2.2.4** — runner-check.yml block egress trong workflow mẫu; build và các scanner có tập endpoint riêng chưa cưỡng chế toàn diện.. Maintainer lập allowlist thực của từng workflow, thử positive/negative egress và duyệt thay đổi nhà cung cấp.
- **3.1.2** — Lab tạo SBOM CycloneDX 6 package; docs/CIS_OPERATIONS.vi.md yêu cầu supplier cung cấp SBOM, không thể thay supplier xác nhận.. Đầu mối chuỗi cung ứng thu SBOM từ từng supplier, lưu chữ ký và phê duyệt riêng các trường hợp thiếu.
- **3.1.3** — Run 47678630687 xác minh SLSA metadata cho build lab, CI xác minh năm wheel PyPI. ECDSA npm xác minh digest. Registry is-number 7.0.0 trả 1 registry signature và publisher_attestations=null trong snapshot.. Đầu mối chuỗi cung ứng thu provenance build từ npm/upstream hoặc trình hồ sơ chấp nhận rủi ro riêng trước đánh giá đầy đủ.
- **3.1.6** — Run 47678630687 cung cấp và xác minh signed CycloneDX của mã lab; SBOM ký bởi tất cả nhà cung cấp thư viện vẫn chưa có nguồn quan sát.. Đầu mối chuỗi cung ứng yêu cầu SBOM ký của từng package/artifact upstream, xác minh độc lập hoặc lập đề xuất ngoại lệ rõ supplier.
- **3.2.1** — Run policy check kiểm 6 pin của repo đích, setup.sh cấu hình mặc định org; chưa có chính sách và bằng chứng ở mọi repo của tổ chức.. Org Owner nhân policy CI vào các repo được quản trị và lưu case gói ngoài allowlist bị chặn.
- **5.1.2** — Git/CODEOWNERS và ruleset ghi lịch sử manifest; app-build.yml job deploy lab gắn SHA; production audit trail chưa áp dụng.. Maintainer triển khai lưu event, SHA và approvals mỗi lần đổi cấu hình thực; tái xét nếu thêm production.
- **5.1.4** — deployment/lab-manifest.json là mock trong repo public; không có repository deployment thật để phân cấp IAM.. Owner chọn nhóm Read/Write, đưa cấu hình thực vào repo deployment riêng khi có và thử quyền theo vai trò.

### Có hồ sơ đề nghị ngoại lệ (17)

- **1.3.6** — docs/cis-exceptions.md có lý do riêng, rủi ro, bù trừ, vai trò phụ trách, tần suất và ngày tái xét cho 1.3.6.. Nhóm trưởng và người phụ trách bảo mật ghi quyết định từng mã; vai trò chủ trì rà đúng lịch và mở lại khi phạm vi thay đổi.
- **1.3.10** — docs/cis-exceptions.md có lý do riêng, rủi ro, bù trừ, vai trò phụ trách, tần suất và ngày tái xét cho 1.3.10.. Nhóm trưởng và người phụ trách bảo mật ghi quyết định từng mã; vai trò chủ trì rà đúng lịch và mở lại khi phạm vi thay đổi.
- **1.3.11** — docs/cis-exceptions.md có lý do riêng, rủi ro, bù trừ, vai trò phụ trách, tần suất và ngày tái xét cho 1.3.11.. Nhóm trưởng và người phụ trách bảo mật ghi quyết định từng mã; vai trò chủ trì rà đúng lịch và mở lại khi phạm vi thay đổi.
- **1.3.12** — docs/cis-exceptions.md có lý do riêng, rủi ro, bù trừ, vai trò phụ trách, tần suất và ngày tái xét cho 1.3.12.. Nhóm trưởng và người phụ trách bảo mật ghi quyết định từng mã; vai trò chủ trì rà đúng lịch và mở lại khi phạm vi thay đổi.
- **2.2.2** — docs/cis-exceptions.md có lý do riêng, rủi ro, bù trừ, vai trò phụ trách, tần suất và ngày tái xét cho 2.2.2.. Nhóm trưởng và người phụ trách bảo mật ghi quyết định từng mã; vai trò chủ trì rà đúng lịch và mở lại khi phạm vi thay đổi.
- **2.2.5** — docs/cis-exceptions.md có lý do riêng, rủi ro, bù trừ, vai trò phụ trách, tần suất và ngày tái xét cho 2.2.5.. Nhóm trưởng và người phụ trách bảo mật ghi quyết định từng mã; vai trò chủ trì rà đúng lịch và mở lại khi phạm vi thay đổi.
- **2.3.3** — docs/cis-exceptions.md có lý do riêng, rủi ro, bù trừ, vai trò phụ trách, tần suất và ngày tái xét cho 2.3.3.. Nhóm trưởng và người phụ trách bảo mật ghi quyết định từng mã; vai trò chủ trì rà đúng lịch và mở lại khi phạm vi thay đổi.
- **3.1.8** — docs/cis-exceptions.md và docs/evidence/certifi-age.json: cả 22 bản tương thích đủ tuổi có PYSEC-2026-4320. Gate --check-age ghi EXCEPTION đúng pin đã vá.. Repo Admin và đầu mối bảo mật phê duyệt. Kiểm lại sau 23:21:07 giờ Việt Nam ngày 17/12/2026 và đóng nếu scan sạch.
- **4.2.3** — docs/cis-exceptions.md có lý do riêng, rủi ro, bù trừ, vai trò phụ trách, tần suất và ngày tái xét cho 4.2.3.. Nhóm trưởng và người phụ trách bảo mật ghi quyết định từng mã; vai trò chủ trì rà đúng lịch và mở lại khi phạm vi thay đổi.
- **4.2.4** — docs/cis-exceptions.md có lý do riêng, rủi ro, bù trừ, vai trò phụ trách, tần suất và ngày tái xét cho 4.2.4.. Nhóm trưởng và người phụ trách bảo mật ghi quyết định từng mã; vai trò chủ trì rà đúng lịch và mở lại khi phạm vi thay đổi.
- **4.2.5** — docs/cis-exceptions.md có lý do riêng, rủi ro, bù trừ, vai trò phụ trách, tần suất và ngày tái xét cho 4.2.5.. Nhóm trưởng và người phụ trách bảo mật ghi quyết định từng mã; vai trò chủ trì rà đúng lịch và mở lại khi phạm vi thay đổi.
- **4.2.6** — docs/cis-exceptions.md có lý do riêng, rủi ro, bù trừ, vai trò phụ trách, tần suất và ngày tái xét cho 4.2.6.. Nhóm trưởng và người phụ trách bảo mật ghi quyết định từng mã; vai trò chủ trì rà đúng lịch và mở lại khi phạm vi thay đổi.
- **4.3.1** — docs/cis-exceptions.md có lý do riêng, rủi ro, bù trừ, vai trò phụ trách, tần suất và ngày tái xét cho 4.3.1.. Nhóm trưởng và người phụ trách bảo mật ghi quyết định từng mã; vai trò chủ trì rà đúng lịch và mở lại khi phạm vi thay đổi.
- **4.3.2** — docs/cis-exceptions.md có lý do riêng, rủi ro, bù trừ, vai trò phụ trách, tần suất và ngày tái xét cho 4.3.2.. Nhóm trưởng và người phụ trách bảo mật ghi quyết định từng mã; vai trò chủ trì rà đúng lịch và mở lại khi phạm vi thay đổi.
- **4.3.3** — docs/cis-exceptions.md có lý do riêng, rủi ro, bù trừ, vai trò phụ trách, tần suất và ngày tái xét cho 4.3.3.. Nhóm trưởng và người phụ trách bảo mật ghi quyết định từng mã; vai trò chủ trì rà đúng lịch và mở lại khi phạm vi thay đổi.
- **5.1.1** — docs/cis-exceptions.md có lý do riêng, rủi ro, bù trừ, vai trò phụ trách, tần suất và ngày tái xét cho 5.1.1.. Nhóm trưởng và người phụ trách bảo mật ghi quyết định từng mã; vai trò chủ trì rà đúng lịch và mở lại khi phạm vi thay đổi.
- **5.2.3** — docs/cis-exceptions.md có lý do riêng, rủi ro, bù trừ, vai trò phụ trách, tần suất và ngày tái xét cho 5.2.3.. Nhóm trưởng và người phụ trách bảo mật ghi quyết định từng mã; vai trò chủ trì rà đúng lịch và mở lại khi phạm vi thay đổi.
