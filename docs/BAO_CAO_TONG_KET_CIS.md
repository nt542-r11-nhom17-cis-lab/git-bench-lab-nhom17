# Báo cáo tổng kết CIS GitHub Benchmark v1.2.0

Nhóm 17 · Repository **nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17** · Nhánh **work** · **2026-12-07 (giờ Việt Nam)**. [PR #8](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/pull/8)

## Trạng thái mới nhất sau khi bật chặn egress

**120 mục có hồ sơ. 64 đạt đã xác minh, 17 ngoại lệ đã phê duyệt, 39 còn cần bằng chứng hoặc thao tác.** Bảng trong phần tổng hợp vẫn đúng cho cả 5 phần.

- **CIS 2.2.4.** Trên work, 06fd493 áp dụng `egress-policy: block` ở bước Harden Runner đầu tiên cho cả 29/29 job trong 13 YAML. Gate từ chối job không có block và allowlist sai định dạng. Kiểm thử local đổi build job về audit đã bị từ chối như dự kiến. Mỗi job chỉ khai báo các endpoint HTTPS phục vụ chức năng; nhóm GitHub Actions/Artifact do chính Harden Runner cho phép theo thiết lập của action. Actionlint 1.7.1 không báo lỗi. Snapshot PR tại commit kỹ thuật và các lượt dispatch/push dùng cùng policy cho job tương ứng có **23/23 success**, 0 failure, 0 kết quả khác. [Run kiểm tra mạng](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47746259975) · [Kết quả và allowlist từng job](evidence/cis-egress-block-work.json)
- **Nguồn allowlist.** Dịch vụ lưu log thô của GitHub và trang StepSecurity trả 403 từ môi trường kiểm tra. Endpoint được đối chiếu theo mã repo và action đã pin, sau đó chạy block thật. Vòng đầu zizmor fail tại bước scanner. Action đã pin tải wheel khóa hash từ PyPI; bổ sung `pypi.org` và `files.pythonhosted.org` rồi chạy lại, giữ nguyên online audit. [Lượt lỗi](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47745400324) · [Lượt kiểm tra lại](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47745535129) · [Mã action](https://github.com/zizmorcore/zizmor-action/blob/85b2b9fb8e3325e7a23d7d0a9d7ba5ae0f999e3e/action.sh). Syft cần thêm `raw.githubusercontent.com` để lấy installer đã pin. Probe mạng báo lỗi riêng cho phép thử allow/deny và thử lại kết nối đến host được phép. Runner Check và nhóm scanner bắt buộc xếp hàng theo commit để lượt cũ bị kẹt không chặn lượt mới. [Mã Syft downloader](https://github.com/anchore/sbom-action/blob/66cbf4bc1f1c0d2edc94016e65bc221b6bb0ad6c/src/github/SyftGithubAction.ts)
- **Phạm vi đã chạy.** Build tái lập/triển khai lab, SBOM worker, vòng mã hóa ciphertext bằng khóa tạm, quét dependency và OIDC work proof dùng egress block. OIDC được kiểm trên 42b3f32, lần chỉnh sau không đổi job OIDC. Chưa kiểm chứng 5 job chỉ chạy trên main: ký main, gửi dependency graph, publish release, mã hóa bằng khóa thật và giải mã bằng khóa được bảo vệ. CodeQL mặc định do GitHub quản lý nằm ngoài 29 job YAML. Vì vậy 2.2.4 đã khép kín phần cấu hình trong repo và còn bước xác minh các worker thực tế này. [Build PR](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47746258777) · [Mã hóa](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47745535036) · [OIDC](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47745393369) · [SBOM](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47745902220)
- **PR #8.** GitHub xác nhận 2 approvals ở commit `13c82d1`. Thử squash với đúng head và GitHub trả `the base branch policy prohibits the merge`. API báo BLOCKED dù review APPROVED, 9 check bắt buộc đã qua và không thấy thread còn mở; API chưa chỉ rõ điều kiện còn thiếu, và endpoint rule suites trả 403. Khi push workflow, GitHub đã chuyển cả hai lượt cũ sang DISMISSED và reviewDecision sang REVIEW_REQUIRED. Main quan sát vẫn ở `a732daf`, chưa có lượt main của thay đổi mới. [PR #8](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/pull/8) · [Ruleset](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/rules/28615472)
- **Audit/apply.** Lượt mới vẫn thấy ruleset active, hai approvals, chữ ký, 9 context và môi trường trusted-decryption giới hạn main. `--apply` chưa hoàn tất 16 nhóm: 15 vướng HTTP 403 và một nhóm cần slug `CIS_MERGE_TEAM`. [Audit](evidence/github-setup-egress-audit.log) · [Apply](evidence/github-setup-egress-apply.log)

### Việc Owner và reviewer cần thực hiện

1. Hai reviewer đủ điều kiện phê duyệt PR #8 ở commit cuối. Nếu hộp merge còn hiện blocked sau khi checks xanh, mở phần giải thích điều kiện bị chặn của GitHub và xử lý điều kiện đó. Dùng **Squash and merge** theo ruleset hiện có. [PR #8](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/pull/8)
2. Đăng nhập bằng quyền Owner/Admin và xử lý các nhóm bị 403 theo [OWNER_QUICK_RUN.vi.md](OWNER_QUICK_RUN.vi.md). Chọn team Write phụ trách merge nếu áp chính sách theo team. Bật môi trường và cấu hình khóa bằng quy trình đã duyệt.
3. Sau merge chạy **Dedicated Application Build Pipeline** trên main để xác minh ký và dependency graph. Chạy **Protected Artifact** trên main khi cặp khóa và reviewer môi trường đã sẵn sàng. Release cần một tag `vMAJOR.MINOR.PATCH` nhóm chọn, trỏ chính xác commit main đã duyệt, cùng môi trường `release-publishing` đã qua kiểm tra. [Actions](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions)
4. Lưu Run URL của 5 job chỉ chạy trên main và bằng chứng mạng của job GitHub quản lý. Cập nhật các mục ngoài repo, gồm HMAC ở receiver và provenance/SBOM ký từ supplier, theo từng mã trong ma trận.

**64/120 mục thuộc phần có thể hoàn thành và kiểm chứng trong phạm vi cá nhân/repo.** Đã rà soát đủ 40 mã đang cần thao tác nhóm ở checkpoint ea985ba. Báo cáo này ghi chính xác phần đã có thể bổ sung trên nhánh work và giao chủ trì cho các bước còn lại.

| Nhóm | Số mục | Phạm vi |
| --- | ---: | --- |
| **A — Đã hoàn thành và kiểm chứng** | **64** | Cá nhân/repo trong phạm vi lab, dùng bằng chứng từ work/PR #8 và trạng thái repo đọc được |
| **B — Đã phê duyệt ngoại lệ (CIS Exception)** | **17** | Owner phê duyệt ngày 2026-12-07; có lịch tái xét |
| **C — Cần người có quyền hoặc nhà cung cấp** | **39** | Đã hoàn thành phần chuẩn bị có thể làm trên work; còn hành động và chủ trì theo từng mã |
| **Tổng** | **120** | Ma trận lưu đủ mã, nhóm, bằng chứng, ngày và bước tiếp theo |

| Phần CIS | A | B | C |
| --- | ---: | ---: | ---: |
| 1. Mã nguồn | 25 | 4 | 21 |
| 2. Build pipelines | 21 | 3 | 9 |
| 3. Dependencies | 6 | 1 | 5 |
| 4. Artifacts | 4 | 7 | 3 |
| 5. Deployment | 8 | 2 | 1 |

## Bằng chứng mới của phần cá nhân

- **Triển khai lab.** Đối chiếu base SHA, checkout SHA, manifest, archive và SHA-256 trước/sau cho các tệp cấu hình. Bằng chứng có người chạy, thời điểm và run ID; phạm vi là lab cô lập. [Build và audit triển khai](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47681353688)
- **Chuỗi cung ứng.** CI lưu JSON riêng cho npm và PyPI. Phép đo trên những artifact đã khóa ghi nhận 0/6 gói có ứng viên SBOM nhúng. Năm wheel PyPI có chứng thực xuất bản đã xác minh; npm có chữ ký registry cho integrity. Các phát hiện này xác định rõ tài liệu còn cần supplier cung cấp. [Dependency CI](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47681353675)
- **Egress.** Đã dispatch workflow runner-check trên work. Job kiểm tra bắt buộc GitHub được phép truy cập và example.com ngoài allowlist bị chặn trên runner mẫu. Việc áp cùng nguyên tắc cho toàn bộ runner cần phê duyệt endpoint theo nhóm CI. [Run thủ công](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47681363000) · [Run PR](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47681353762)
- **Audit GitHub chỉ đọc.** Snapshot tại SHA 80e0fe2: 9 context đang bắt buộc, 13 context đề xuất. 1 trong 13 context chưa có kết luận xanh ở thời điểm chụp. Repo có 2 Admin nhìn thấy; audit log org, apps, webhook và policy Actions còn bị giới hạn token. Mock xác nhận payload yêu cầu approval cho mọi PR ngoài qua fork. [Snapshot và liên kết từng check](evidence/cis-work-personal-review.json) · [Ruleset](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/rules/28615472)
- **Chữ ký và bảo mật build đã có.** OIDC ký build, archive và CycloneDX; kiểm tra dữ liệu bị sửa, ref sai và giải mã fixture tải đúng ID đã chạy trên work. [OIDC](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47678630687) · [Mã hóa](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47679674994)

## Nhóm A — Phần cá nhân đã kiểm chứng

Ma trận có đầy đủ 64 mã nhóm A kèm liên kết hoặc tên kiểm tra, ngày quan sát và phạm vi. Đối với cấu hình triển khai, chứng cứ mô tả lab chạy trên GitHub Actions. [Ma trận 120 mục](cis-controls.csv) · [Bằng chứng từng mã](CIS_HANDOFF_STATUS.md)

## Nhóm B — Hồ sơ ngoại lệ

Owner đã phê duyệt 17 ngoại lệ ngày 2026-12-07, gồm 16 mục về phạm vi và ngoại lệ 3.1.8 của certifi. Hồ sơ lưu rủi ro, biện pháp bù trừ và lịch tái xét. [Hồ sơ ngoại lệ](cis-exceptions.md)

## Nhóm C — Danh sách cần người khác thực hiện

GitHub vẫn trả **REVIEW_REQUIRED** và nhánh main giữ ruleset. Hai reviewer đủ điều kiện bấm Approve trên PR #8; người có quyền tiến hành merge khi thỏa ruleset. Repo Admin chạy quy trình đã chuẩn bị. Org Owner cung cấp chính sách và nhật ký không đọc được từ token hiện tại.

| Chủ trì bước còn lại | Mã thuộc nhóm C |
| --- | --- |
| Reviewer và Org Owner | 1.1.3 |
| Repo Admin | 1.1.9, 2.1.5, 2.3.5, 3.1.1 |
| Org Owner và Repo Admin | 1.1.15 |
| Org Owner | 1.1.19, 1.2.2, 1.2.3, 1.2.4, 1.2.6, 1.2.7, 1.3.1, 1.3.2, 1.3.3, 1.3.4, 1.3.5, 1.3.8, 1.3.9, 1.3.13, 1.4.1, 1.4.2, 1.4.3, 2.1.11, 3.2.1 |
| Repo Admin và bên nhận webhook | 1.4.4, 2.1.10, 4.3.4 |
| Repo Admin và Maintainer CI | 2.1.2, 2.2.4, 2.4.2 |
| Repo Admin và reviewer môi trường | 2.1.7, 2.4.1, 4.1.3, 4.2.2 |
| Đầu mối chuỗi cung ứng và nhà cung cấp | 3.1.2, 3.1.3, 3.1.6 |
| Org Owner và Maintainer triển khai | 5.1.4 |

Người có quyền Repo Admin hoặc Org Owner chạy lệnh sau từ thư mục gốc.

    bash scripts/github-setup/setup.sh --apply

[Hướng dẫn thao tác Admin/Owner](REMAINING_GITHUB_SETTINGS.vi.md) · [Tin nhắn có thể gửi cho nhóm](TIN_NHAN_NHOM.txt) · [Tải ZIP nhánh work](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/archive/refs/heads/work.zip)

## Kiểm tra với quyền hiện tại

- `setup.sh --audit` đọc được ruleset main (2 approvals, chữ ký, 9 check bắt buộc) và môi trường trusted-decryption chỉ cho main. Audit trả 403 với quyền Actions, allowlist, phê duyệt fork, CodeQL, Dependabot, immutable releases và webhook. Audit log org và branch policy của release-publishing trả 404. Các trường quyền org trả null. [Kết quả audit](evidence/owner-audit.log)
- `setup.sh --apply` báo 16 nhóm chưa hoàn tất. 15 nhóm gặp HTTP 403, gồm repo/auto merge, token Actions, fork, allowlist, Dependabot alerts và updates, secret scanning/push protection, CodeQL, ruleset main, membership org, hai environments, khóa giải mã, tag/release và webhook. Nhóm giới hạn cập nhật theo team cần `CIS_MERGE_TEAM`. Chưa có nhóm nào báo áp dụng thành công. [Kết quả apply](evidence/owner-apply.log)
- Repo Admin/Org Owner chạy lại `bash scripts/github-setup/setup.sh --apply` bằng phiên gh có quyền quản trị tương ứng. Thiết lập từ UI và các điều kiện như reviewer môi trường, khóa đúng scope, HMAC phía receiver và bằng chứng của supplier vẫn theo từng mã trong ma trận. [Hướng dẫn](REMAINING_GITHUB_SETTINGS.vi.md)
- Hai reviewer đủ điều kiện duyệt PR #8. API trả PR mở, chưa merge và danh sách reviews rỗng tại thời điểm kiểm tra. CIS 1.1.3 còn cần bằng chứng MFA. Sau merge, các bằng chứng chỉ chạy được trên main và release thật được ghi riêng trong ma trận. [PR #8](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/pull/8)

## Actions chạy thủ công trên work

Đã xác minh kết quả cuối của 11 lượt dispatch (10 thành công, 1 bỏ qua, 0 lỗi) trên SHA `7ed33ec`. Protected Artifact bỏ qua các job theo điều kiện event/ref của YAML. Các lần chạy thủ công dưới đây là bằng chứng trong phạm vi work. [Snapshot JSON](evidence/owner-dispatch-work.json)

| Workflow | Trạng thái quan sát | Run |
| --- | --- | --- |
| CIS - Pipeline Input Output | success | [Actions](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47733484315) |
| CIS - Pipeline Security Scan | success | [Actions](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47733484653) |
| CIS - Runner Check | success | [Actions](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47733483773) |
| CIS - Runner Resource Monitor | success | [Actions](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47733484202) |
| CIS 3.2.1 - Dependency Usage Policy | success | [Actions](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47733484245) |
| CIS 3.2.2 - Dependency Vulnerability Scan | success | [Actions](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47733484662) |
| CIS 3.2.3 - License Review | success | [Actions](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47733484552) |
| CIS 3.2.4 - Ownership Monitor | success | [Actions](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47733484354) |
| CIS 4.1.2 and 4.1.3 - Protected Artifact | skipped | [Actions](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47733484492) |
| Dedicated Application Build Pipeline | success | [Actions](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47733484748) |
| Repository inventory | success | [Actions](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47733484336) |

Job kiểm tra mạng hoàn tất và bước kiểm kết nối cho phép/bị chặn đạt. API trả trạng thái từng bước; tải tệp log thô gặp 403 tại dịch vụ lưu log. CIS 2.2.4 vẫn cần bằng chứng cho mọi build worker theo phạm vi. [Job Check network](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47733483773/job/146348176129)

Protected Artifact bỏ qua đúng điều kiện: fixture chỉ chạy với `pull_request`, hai job dùng mã hóa/giải mã thật chỉ chạy khi dispatch trên `main`. Manual Application Build thành công ở các job build và so sánh; OIDC trên work yêu cầu push, ký và gửi dependency graph cần `main`, deploy lab chạy trên PR hoặc trên main sau khi ký thành công, còn publish yêu cầu dispatch `main` kèm tag. Vì vậy đợt dispatch không bổ sung release có chữ ký (2.4.1), SBOM ký từ supplier (3.1.6) hay giải mã với môi trường thật (4.1.3). Kết quả giữ nguyên 64 đạt, 17 ngoại lệ phê duyệt và 39 mục cần bằng chứng hoặc thao tác bổ sung.

Endpoint danh sách team của org trả HTTP 403 với token tích hợp. Hướng dẫn Owner chọn slug có quyền Write, đăng nhập Codespaces và thao tác UI cho đủ 15 nhóm ở [OWNER_QUICK_RUN.vi.md](OWNER_QUICK_RUN.vi.md).

## Mốc trước khi bật chặn toàn bộ (f65af0e)

Actionlint 1.7.1 không báo lỗi. `python3 scripts/check-build-policy.py` xác minh 4 lock CI, 13 workflow, Docker digest và Harden Runner là bước đầu của 29 job khai báo (7 block, 22 audit). Thử đổi action bảo vệ của job build trong bản sao local bị gate từ chối. Scanner, quyền job, bảo vệ main và khóa thật vẫn theo cấu hình hiện hành. Fixture mã hóa dispatch trên work đã thành công với khóa tạm và artifact ciphertext ID 16023625836. OIDC work proof cũng thành công, artifact ID 16022334259. Deployment audit của PR lưu artifact ID 16021984692. [Mã hóa](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47734838317) · [OIDC](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47734830696) · [Deploy lab](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47734836711)

Phạm vi đếm là YAML trong repo. Các job ma trận dùng cùng bước guard cho từng replica. Workflow mặc định do GitHub quản lý như CodeQL nằm ngoài cây YAML này. Audit thu dữ liệu runner để chuẩn bị allowlist. Các job dùng registry, quét, OIDC, dịch vụ lưu artifact hoặc release cần đo và kiểm tiếp trước khi bật block. CIS 2.2.4 chưa đủ bằng chứng cưỡng chế mọi worker và CIS 2.2.5 vẫn là ngoại lệ đã duyệt về bảo vệ runtime đầy đủ.

Cả 13 context trong ruleset đề xuất đã xanh trên PR #8 tại commit kỹ thuật. Ruleset hiện hữu yêu cầu 9 context, nên Owner vẫn cần áp dụng phần cấu hình bổ sung và kiểm tra lại kết quả ở head hiện tại. [Checks PR #8](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/pull/8/checks)

Snapshot commit `f65af0e7185c7862df72e5bfc993e84618cccba4`: 23 lượt, 23 thành công, 0 lỗi, 0 trạng thái khác. Kết quả từng lần chạy và SHA được lưu trong [snapshot Actions](evidence/work-runner-coverage-runs.json). Các job cần main, release tag, review môi trường hoặc điều kiện event cụ thể được đánh giá theo workflow YAML.

Kết quả ma trận vẫn là **64 đạt đã xác minh, 17 ngoại lệ đã phê duyệt, 39 còn cần bằng chứng hoặc thao tác**. [Ma trận đủ 120 mã](cis-controls.csv) · [Hướng dẫn Owner cho 15 nhóm HTTP 403](OWNER_QUICK_RUN.vi.md)

| Bước cần hoàn tất | Mã CIS liên quan |
| --- | --- |
| Hai reviewer duyệt PR #8; Owner xác nhận MFA của người duyệt | 1.1.3 |
| Repo Admin/Org Owner áp chính sách hoặc bổ sung bằng chứng quyền, audit, membership và ứng dụng | 1.1.9, 1.1.15, 1.1.19, 1.2.2, 1.2.3, 1.2.4, 1.2.6, 1.2.7, 1.3.1, 1.3.2, 1.3.3, 1.3.4, 1.3.5, 1.3.8, 1.3.9, 1.3.13, 1.4.1, 1.4.2, 1.4.3, 2.1.5, 2.1.11, 2.3.5, 3.1.1, 3.2.1, 4.2.2 |
| Merge theo ruleset rồi kiểm khóa và release thật trên main với reviewer môi trường | 2.1.7, 2.4.1, 4.1.3 |
| Owner phối hợp hệ thống nhận webhook để kiểm TLS, HMAC và chống phát lại | 1.4.4, 2.1.10, 4.3.4 |
| Maintainer CI và quản trị nền tảng xác minh block trên main, worker do GitHub quản lý, ảnh runner và khóa runtime | 2.1.2, 2.2.4, 2.4.2 |
| Nhà cung cấp cung cấp provenance và SBOM ký theo từng artifact | 3.1.2, 3.1.3, 3.1.6 |
| Owner và nhóm triển khai xác minh quyền cấu hình triển khai thực tế | 5.1.4 |
