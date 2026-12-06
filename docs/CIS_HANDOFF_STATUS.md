# Bàn giao CIS GitHub Benchmark v1.2.0

Repository **nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17**, nhánh làm việc **work**, mốc đầu phiên `a732daf` (`origin/main` tại ngày 2026-12-06). Ma trận khớp 120 mã và số trang in của PDF đính kèm. Bằng chứng trải trên mã local, run đã có và REST chỉ đọc. Gói và phạm vi triển khai là của lab.

| Trạng thái | Số mục |
| --- | --- |
| Đạt - đã xác minh | 40/120 |
| Đã triển khai - chờ chạy GitHub | 26/120 |
| Cần chạy script gh/UI | 37/120 |
| Ngoài phạm vi / Cần Enterprise | 16/120 |
| Ngoại lệ có tài liệu | 1/120 |

**Xác minh thêm 32 mục** so với 8 mục có trạng thái đạt ở CSV đầu phiên. 53/120 cần thao tác Admin/UI, Enterprise hoặc môi trường ngoài lab. Ngoại lệ 3.1.8 được đếm riêng.

Mã xác minh thêm: 1.1.1, 1.1.4, 1.1.5, 1.1.6, 1.1.7, 1.1.10, 1.1.11, 1.1.12, 1.1.13, 1.1.14, 1.1.16, 1.1.17, 1.1.18, 1.1.20, 1.2.1, 1.5.1, 2.1.1, 2.1.3, 2.1.6, 2.1.8, 2.1.9, 2.2.1, 2.2.6, 2.2.7, 2.3.2, 2.3.4, 2.3.8, 3.1.5, 3.1.7, 4.4.1, 5.1.3, 5.2.4.

## Bằng chứng và việc tiếp theo theo mã

Link run mang ID trong bảng nằm dưới `https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/`. Ruleset nguồn là [28615472](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/rules/28615472). Để kiểm tra lại trạng thái máy chủ, chạy `scripts/github-setup/setup.sh --audit`. API Actions permissions, webhook, secrets, Dependabot và CodeQL admin trả 403 với token tích hợp. Các cột ma trận sử dụng ngày 2026-12-06 cho ngày kiểm tra bằng chứng hoặc trạng thái, còn run ID ghi rõ lần chạy đã có.

### Đạt - đã xác minh (40)

- **1.1.1** — Git: HEAD gốc a732daf trùng origin/main; lịch sử b155ed4..a732daf và file được Git theo dõi. Duy trì mọi thay đổi qua PR.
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
- **1.1.20** — API branches/main: protected=true, rules/branches/main trả rule đang áp dụng; main a732daf. Chạy --audit sau thay đổi.
- **1.2.1** — API org repos type=public liệt kê finalrepo và git-bench-lab-nhom17; cả hai GET contents/SECURITY.md OK. Yêu cầu SECURITY.md khi thêm repo public.
- **1.5.1** — cis-scanners.yml Gitleaks Secret Scanner bật PR/push; run 46996652361 success trên main, local SHA-256 + quét lịch sử và worktree PASS. Chạy lại Gitleaks trên PR mới và xác nhận push protection nếu có.
- **1.5.2** — Run 46996652361 Actionlint CI Scanner success; pipeline-security.yml zizmor; actionlint local PASS. Xem kết quả zizmor ở PR mới và giữ check bắt buộc.
- **1.5.3** — Run 46996652361 Trivy Security Scanner success với misconfig; Dockerfile có trong scope. Rà soát IaC mới nếu thêm deployment repo.
- **1.5.4** — Run 46996652484 Bandit và 47617506718 CodeQL Analyze (python) success trên main. Chạy kiểm tra nguồn với code mới và rà soát kết quả CodeQL.
- **1.5.5** — Run 47656115682 Python/npm success trên main; local pip-audit và npm audit cho lock mới không có advisory. Chạy lại trên PR/mỗi tuần.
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
- **2.3.8** — cis-scanners.yml Gitleaks quét lịch sử redacted, gồm workflow; run 46996652361 success. Duy trì detector và lưu kết quả PR mới.
- **3.1.5** — pip --isolated chỉ PyPI, npm ci registry.npmjs.org, policy kiểm URL/hash; local tải 5 wheel và npm ci PASS. Duy trì registry và pin trong policy khi thêm ecosystem.
- **3.1.7** — 2 lockfile + .github/dependency-policy.json; local kiểm đủ 6 version/hash và nhà phát hành. Xác minh lại các pin sau PR Dependabot.
- **3.2.2** — Run 47656115682 thành công trên main; local pip-audit lock ứng dụng + bốn CI locks và npm audit không có vulnerability. Theo dõi schedule với lock hiện tại và cả tool locks.
- **4.4.1** — pipeline-io.yml sinh source commit/ref/run URL và SHA-256 cho artifact; run 47658470778 success trên main. Ghi thêm SLSA provenance cho archive sau khi main chạy workflow mới.
- **5.1.3** — Gitleaks và Trivy quét tracked code, bao gồm Dockerfile và cấu hình; run 46996652361 success. Rà soát paths khi tách deployment repo.
- **5.1.5** — cis-scanners.yml Trivy misconfig quét IaC trong run 46996652361 trên main. Thêm phạm vi scan cho manifest khi dùng công cụ IaC khác.
- **5.2.4** — database_config.py lấy runtime env; lab smoke chạy env -i và không có password mặc định. Kiểm tra riêng service/registry/production nếu bổ sung.

### Đã triển khai - chờ chạy GitHub (26)

- **1.1.2** — .github/pull_request_template.md; source-review.yml job Link change to tracked task; actionlint PASS. Mở PR mẫu liên kết issue thật; chạy check rồi bổ sung vào ruleset.
- **1.1.8** — repository-inventory.yml job Check branches and forks; scripts/repository-inventory.py; run 47627874374 trên PR #5. Chạy lịch trên main và ghi lần rà soát/xóa nhánh đã duyệt.
- **1.2.5** — repository-inventory.yml lấy fork API phân trang; fork count hiện tại của repo đích 0. Chạy lịch, đối chiếu fork ngoài org và rà soát toàn bộ repo.
- **1.2.6** — scripts/repository-inventory.py thu visibility vào artifact; docs/CIS_OPERATIONS.vi.md theo dõi với audit log. Lưu snapshot định kỳ và sự kiện đổi visibility cho toàn bộ repo.
- **1.5.6** — license-review.yml kiểm tra wheel và npm tree; local 5 wheel và 1 package PASS. Ghi run GitHub của job license với cả hai hệ sinh thái.
- **2.2.3** — app-build.yml tách build, kiểm tra, OIDC attest, deploy lab và publish với token riêng. Xác minh các job chạy trên VM tách biệt và permission theo job.
- **2.2.8** — resource-monitor.yml thu CPU/RAM/disk; run 47625012909 pass trên job mẫu. Mở rộng monitoring thực đến các build jobs và xác nhận cảnh báo có người nhận.
- **2.3.6** — pipeline-security.yml zizmor trên mọi PR/push main; workflow mới actionlint local PASS. Chạy job Scan workflow configuration của PR mới rồi đưa vào ruleset.
- **2.3.7** — pipeline-security.yml zizmor; CodeQL Actions run 47617506718; workflow trigger mở rộng. Lưu zizmor và CodeQL của commit mới, kiểm tra triage findings.
- **2.4.1** — app-build.yml jobs Sign and verify build outputs and SBOM, Verify and publish attested release assets. Admin cấu hình immutable release, tag rule và reviewer; xác minh từng asset bản phát hành.
- **2.4.2** — requirements.lock, package-lock.json, ci/*.lock cố định artifact; uses pin SHA; Gitleaks kiểm SHA-256. PR chạy lock checks; rà soát công cụ lồng trong actions và runner image cập nhật.
- **2.4.3** — dependency-vulnerability.yml kiểm wheel hash, PyPI attestation, npm registry signature và advisory; local PASS. Chạy GitHub, xác nhận TUF refresh hoạt động và gate bắt buộc.
- **2.4.4** — app-build.yml matrix replica a/b chạy Git archive/SBOM và cmp; PR #6 run 47659548206 success. Chạy matrix trên PR nhánh work và lưu digest cả hai bản.
- **2.4.5** — scripts/dependency-inventory.py --sbom sinh 6 component CycloneDX; pipeline-io.yml runner SPDX run 47658470778. Lưu artifact ứng dụng và runner trên commit mới.
- **2.4.6** — app-build.yml attest-sbom ký predicate gắn digest; verify-build-attestations.sh xác minh ref/digest và CycloneDX. Chạy trên main đã bảo vệ và lưu output gh attestation verify.
- **3.1.3** — app-build.yml attest-build-provenance và scripts/verify-build-attestations.sh. Chạy main, đối chiếu chứng thực đúng workflow và exact source SHA.
- **3.1.6** — app-build.yml ký SBOM độc lập và ký predicate gắn archive; scripts/verify-build-attestations.sh. Chạy main, lưu signed CycloneDX và xác minh gắn với archive.
- **3.2.3** — scripts/check-dependency-artifacts.py; local Apache-2.0/BSD-3-Clause/MIT/MPL-2.0 được duyệt ở 5 wheel + 1 npm artifact. Chạy job license trên GitHub và lưu output của cả Python và npm.
- **3.2.4** — ownership-monitor.yml cron và PR; local khớp 5 PyPI maintainer sets và 1 npm owner set. Chạy job trên GitHub; rà soát thay role ở PyPI bằng nguồn độc lập nếu cần.
- **4.1.1** — app-build.yml giới hạn job ký OIDC vào main; verifies archive/build.info/SBOM. Chạy trên main và thử xác minh ngoài workflow.
- **4.1.2** — artifact-encryption.yml tải ciphertext; scripts/artifact-crypto.py local round trip và tamper PASS. Chạy GitHub với recipient setup; xác nhận artifact không chứa plaintext.
- **4.2.1** — app-build.yml quyền id-token/attestations chỉ trong job ký; verify-build-attestations.sh khóa signer. Chứng minh một workflow, SHA, ref hoặc runner khác bị từ chối.
- **5.1.6** — scripts/deploy-lab.py kiểm file thường, schema và byte cùng checkout; local từ chối manifest sửa đổi. Xác minh run mới và giữ bằng chứng archive sai bị từ chối.
- **5.1.7** — app-build.yml so git get-tar-commit-id với GITHUB_SHA; manifest khớp pinned checkout, attestation source digest. Chạy workflow main, kiểm thử digest giả hoặc manifest sửa đổi bị từ chối.
- **5.2.1** — app-build.yml job Verify and deploy to isolated lab; deploy-lab.py triển khai tự động vào thư mục tạm. Chạy trên PR/main; đánh giá riêng nếu có môi trường chạy thật.
- **5.2.2** — app-build.yml tạo hai deployment sạch và diff -qr; local 2 deployment và SBOM byte-identical. Lưu run trên hosted runner và pin digest OS nếu cần production.

### Cần chạy script gh/UI (37)

- **1.1.3** — API ruleset 28615472: 2 approvals, last push approval; MFA của reviewers chưa có quyền đọc. Org Owner xác minh 2FA, ghi PR có hai reviewer đủ điều kiện.
- **1.1.9** — API ruleset 28615472 bắt buộc chín context; docs/default-branch-ruleset.json bổ sung bốn context mới. Chạy PR mẫu xanh, áp dụng --ruleset, kiểm tra thiếu check bị chặn.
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
- **3.1.4** — Dependency Graph pip run 47620876524 trên main; application SBOM 6 components. Admin kiểm graph npm và Python đã cập nhật theo cả hai lockfile.
- **3.2.1** — Enforce approved dependency policy kiểm đủ 6 gói; docs/CIS_OPERATIONS.vi.md áp dụng ở mức org. Owner triển khai chính sách bắt buộc xuyên các repo, chứng minh từ chối gói chưa duyệt.
- **4.1.3** — API trusted-decryption có reviewer, prevent_self_review=true và branch main; secret listing 403; test sai khóa local bị từ chối. Xác minh secret phạm vi, tắt admin bypass, duyệt và chạy authorized-decryption trên main.
- **4.2.2** — app-build.yml chỉ job Release có contents:write và environment release-publishing. Tạo environment, khóa tag/immutability, kiểm tra repo publishers và quyền upload.
- **4.3.4** — setup.sh --webhook quản lý repo webhook; API hooks 403. Xác minh HTTPS, HMAC, replay và đã loại bỏ webhook không dùng.
- **5.1.2** — CODEOWNERS và ruleset kiểm thay đổi manifest trong Git, docs/CIS_OPERATIONS.vi.md audit; chưa có audit deployment thực. Xuất sự kiện deployment/config; nối audit log cho môi trường production.
- **5.1.4** — deployment/lab-manifest.json ở repo public; chưa có ACL môi trường thực. Định cấu hình IAM theo vai trò trên repo deployment và xác minh Read/Write.

### Ngoài phạm vi / Cần Enterprise (16)

- **1.3.6** — docs/REMAINING_GITHUB_SETTINGS.vi.md phần domain/IdP; lab không xác minh domain doanh nghiệp. Xác định domain được duyệt, triển khai qua IdP/enterprise phù hợp và kiểm tra lời mời.
- **1.3.10** — API org is_verified=false; docs/REMAINING_GITHUB_SETTINGS.vi.md về email notifications. Xác minh domain, kiểm tra gói hỗ trợ và giới hạn notification ở Org Settings.
- **1.3.11** — docs/REMAINING_GITHUB_SETTINGS.vi.md về SSH CA; chưa có SSH CA của tổ chức trong phạm vi lab. Enterprise Owner cấu hình CA, kiểm thử cấp và thu hồi SSH certificate khi áp dụng.
- **1.3.12** — docs/REMAINING_GITHUB_SETTINGS.vi.md về IP allow list. Enterprise Owner xác định mạng egress, thử chính sách IP theo phạm vi.
- **2.2.2** — Workflow config/commands từ repo; workers tải actions và dependency đã khóa trong job. Muốn đạt đầy đủ, cung cấp image và môi trường có sẵn cho worker không phụ thuộc tải runtime.
- **2.2.5** — runner-check.yml dùng Harden Runner ở job mẫu; chưa có runtime security toàn bộ workers. Triển khai runtime giám sát/phòng vệ thống nhất ở môi trường build được quản trị.
- **2.3.3** — Actions artifacts thu output với retention 1–7 ngày; cùng hệ sinh thái GitHub với nguồn. Chọn kho lưu trữ riêng tư và độc lập, thiết lập IAM và upload pipeline.
- **4.2.3** — Lab không quản trị private package registry; CI chỉ tiêu thụ npm và PyPI public. Khi thêm registry, cưỡng chế MFA cho nhóm publisher và admin.
- **4.2.4** — Lab không quản trị private package registry; docs/REMAINING_GITHUB_SETTINGS.vi.md có kế hoạch IAM/SSO. Kết nối quản lý user tập trung khi thêm registry.
- **4.2.5** — Repo và lab release artifacts có phạm vi public; ciphertext chỉ là fixture bảo vệ. Dùng private registry/storage với anonymous disabled, thử truy cập không đăng nhập.
- **4.2.6** — Chưa có private package registry trong lab. Chọn, ghi và rà soát nhóm administrator tối thiểu khi tạo registry.
- **4.3.1** — app-build.yml xác minh asset trước GitHub Release; lab không có policy admission của package registry. Bật và kiểm thử policy từ chối artifact thiếu hoặc sai chữ ký ở registry.
- **4.3.2** — Script verify-build-attestations.sh kiểm asset của commit riêng; chưa có tổ chức quản trị registry. Kiểm kê phiên bản trong registry và xác minh toàn bộ digest/chữ ký khi có registry.
- **4.3.3** — Lab không có private package registry; docs/CIS_OPERATIONS.vi.md yêu cầu audit IAM và config. Bật, xuất và định kỳ rà soát audit log registry khi triển khai.
- **5.1.1** — deployment/lab-manifest.json tách thành directory trong repo nguồn; lab chưa có repo deployment riêng. Tạo deployment repo riêng cho môi trường thực và kiểm tra quyền.
- **5.2.3** — Không có production đích trong deployment lab. Cấu hình production environment có approvals, IAM và audit trước khi triển khai thực.

### Ngoại lệ có tài liệu (1)

- **3.1.8** — docs/cis-exceptions.md; 22 bản certifi tương thích đủ tuổi có PYSEC-2026-4320; gate tuổi 6 gói ứng dụng ghi EXCEPTION. Repo Admin và Security duyệt; xóa ngoại lệ sau 2026-12-17 16:21:07 UTC nếu advisory sạch. Đánh giá tuổi tool locks riêng.

## Kiểm tra tại máy và các ràng buộc khi bàn giao

- GitHub Actions của nhánh `work` sẽ chạy khi mở PR. Các job chỉ dành cho `main` cần chạy sau merge. Các phiên bản lock/runner mới được kiểm tra tại máy theo bằng chứng dưới đây.
- Cấu hình máy chủ do Admin/Owner áp dụng theo [runbook](REMAINING_GITHUB_SETTINGS.vi.md). Dùng đúng mốc PR có tất cả check xanh trước khi mở rộng required contexts.
- Cơ sở tái sử dụng các thay đổi đã xem từ [PR #5](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/pull/5) và [PR #6](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/pull/6). Phối hợp khi merge các PR trùng phạm vi để tránh xung đột lockfiles/workflow.

### Kết quả local

| Kiểm tra | Kết quả |
| --- | --- |
| Đối chiếu PDF | 120 mã, số trang in và loại Manual/Automated trùng CSV; 120 bản ghi có bằng chứng, hành động và ngày xác minh. |
| Cú pháp và kiểm tra Git | Actionlint 1.7.1, zizmor 1.31.1 (offline auditor), 14 YAML, 8 JSON, 6 Python, 2 Bash, 1 JavaScript, 42 khối shell và 4 heredoc Python trong workflow; `git diff --check` sạch. |
| Phân tích code và bí mật | Bandit 1.8.6: không phát hiện vấn đề; 3 chú thích mức dòng cho HTTPS đã giới hạn và cách gọi verifier bằng đối số cố định. Gitleaks 8.18.4: checksum đúng, quét lịch sử và cây làm việc sạch. |
| Policy, tuổi, advisory, license, tài khoản | 6 gói khớp pin/hash và baseline owner/maintainer. `pip-audit` sạch với lock ứng dụng và 4 lock công cụ CI; `npm audit` ghi 0 lỗ hổng. Hợp lệ 5 license wheel và 1 license npm. Tuổi gói ghi ngoại lệ đúng phiên bản certifi. |
| Chữ ký nhà cung cấp | 5 wheel PyPI xác minh chữ ký theo repo nhà phát hành dùng trusted root Sigstore đi kèm verifier ở chế độ offline; GitHub Actions thực hiện TUF refresh online. 1 chữ ký ECDSA registry npm hợp lệ với lock. |
| Build và deployment | Hai archive và hai CycloneDX SBOM (6 component) giống theo byte; deployment hai lần cho kết quả giống nhau; dữ liệu manifest bị sửa bị từ chối trước khi ghi. |
| Mã hóa artifact | Round trip RSA-OAEP/AES-GCM thành công. Recipient sai và ciphertext bị sửa bị từ chối. |
| GitHub setup và attest verifier | `--plan`, `--help` và `--audit` chạy local. Các route ghi, việc hợp nhất ruleset và đối số gh attestation được kiểm thử với CLI mô phỏng. Các ghi thay đổi cấu hình GitHub và provenance OIDC cần môi trường GitHub thực. |
