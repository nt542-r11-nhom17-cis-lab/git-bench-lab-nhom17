# Hoàn tất cấu hình GitHub của lab CIS

Repository đích là **nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17**. Các lệnh dưới đây dùng GitHub.com, Bash, gh và jq. Đăng nhập gh bằng tài khoản Repo Admin hoặc Org Owner với quyền API phù hợp. Thao tác environment với PEM cần thêm OpenSSL.

## Chạy qua GitHub CLI

Từ thư mục gốc, xem bản kế hoạch hoặc đọc cấu hình hiện tại.

    scripts/github-setup/setup.sh --plan --ruleset --codeql --environment
    scripts/github-setup/setup.sh --audit

Lệnh áp dụng cấu hình repo, Actions và Dependabot.

    scripts/github-setup/setup.sh --apply

Bật tùy chọn tương ứng khi có quyền và đã xác nhận giá trị cần áp dụng.

| Tùy chọn | Phạm vi và thứ tự |
| --- | --- |
| `--ruleset` | Đồng bộ ruleset `CIS default branch`. Ruleset hiện tại là [28615472](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/rules/28615472). Chạy sau khi các check mới xuất hiện và xanh trên PR mẫu. Script upsert theo tên, giữ loại rule bổ sung và status context đã có, cập nhật rule PR, nhắm nhánh mặc định và bỏ bypass cho ruleset do lab quản lý. |
| `--merge-team SLUG` | Tạo ruleset cập nhật nhánh mặc định riêng, chỉ team được chỉ định có bypass kiểu Pull request cho rule Update; rule PR và status checks ở ruleset chính vẫn áp dụng. Dùng team đã có quyền Write và xác minh bằng PR với từng vai trò. |
| `--codeql` | Bật CodeQL default setup nếu chưa được cấu hình. Run [47617506718](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47617506718) đã phân tích Actions và Python trên `main`; Admin xác nhận cấu hình hiện hành trước khi thay đổi. |
| `--environment --reviewer LOGIN --reviewer LOGIN` | Tạo/cập nhật `trusted-decryption` và `release-publishing`, chặn tự duyệt, chỉ cho nhánh `main`, giới hạn 1–6 reviewer. Nếu có reviewer đã được cấu hình, có thể bỏ cờ reviewer để giữ danh sách hiện tại. GitHub yêu cầu một reviewer trong danh sách phê duyệt deployment. |
| `--environment --public-key FILE --private-key FILE` | Kiểm tra cặp RSA, cập nhật biến repo `ARTIFACT_RECIPIENT_PUBLIC_KEY_PEM` và secret environment `ARTIFACT_DECRYPTION_PRIVATE_KEY_PEM`. Dùng file PEM bảo vệ ở máy admin, cấp khóa ít nhất 2048 bit và giữ khóa riêng ngoài lịch sử Git. |
| `--webhook ID --webhook-secret-file FILE` | Cập nhật webhook repo đã có qua HTTPS, cưỡng chế xác minh TLS và nhập secret từ stdin. Phối hợp với bên nhận trước khi xoay secret, sau đó xác minh thử delivery. |
| `--org` | Quyền Org Owner. Đặt base permission `none` và giới hạn tạo repo cho Owner trên toàn org. Chạy sau khi kiểm tra các quyền team đang dùng. |

Ví dụ đồng bộ ruleset sau khi PR mẫu đã chạy.

    scripts/github-setup/setup.sh --apply --ruleset

Trước khi áp dụng, lưu snapshot từ `--audit`. Sau khi chạy, so sánh audit trước/sau và xác minh từng job. Mỗi thao tác API lưu độc lập. Nếu một thao tác lỗi, kiểm tra audit và chạy lại với cùng cờ sau khi xử lý lỗi. Các endpoint trả 403 cho token tích hợp trong phiên này gồm Actions permissions, secrets, webhook, Dependabot alerts/updates và CodeQL default setup. Dùng token phù hợp; 403 chỉ thể hiện giới hạn của token kiểm tra.

## Các mục cần thao tác Admin, Org Owner hoặc Enterprise

| CIS | Việc cần thực hiện và bằng chứng cần lưu |
| --- | --- |
| 1.1.2, 1.1.3, 1.1.9, 1.1.15 | Repo Settings → Rules → Rulesets. Kiểm tra PR liên kết issue thật, hai người duyệt có MFA, tất cả context vừa thêm xuất hiện, team làm merge có quyền phù hợp. Lưu một PR hợp lệ và một PR bị chặn khi thiếu điều kiện. |
| 1.1.8, 1.1.19, 1.2.5–1.2.7 | Duyệt artifact `repository-inventory` hằng tuần. Đối chiếu cả org với audit log, tải sự kiện thay ruleset, visibility, fork, archive; lưu phạm vi và người duyệt. Nếu audit log API/stream bị giới hạn theo gói, dùng Organization Settings → Audit log để xuất bằng chứng có thể lấy hoặc chuyển sang gói hỗ trợ. Xem [audit log GitHub](https://docs.github.com/organizations/keeping-your-organization-secure/managing-security-settings-for-your-organization/reviewing-the-audit-log-for-your-organization). |
| 1.2.2–1.2.4, 1.3.2, 1.3.8 | Org Settings → Member privileges. Chạy `--org` cho quyền tạo repo và base permission. Kiểm tra riêng quyền xóa/chuyển repo và xóa issue. Kiểm soát việc tạo team qua mô hình quản trị org và UI nếu gói cung cấp tùy chọn; lưu thiết lập công khai của org và danh sách account được ủy quyền. |
| 1.3.1, 1.3.3, 1.3.7, 2.1.5, 2.1.11, 2.3.5 | Org People và Repo Collaborators and teams. Định kỳ rà soát người dùng ngoài org, tài khoản không hoạt động, quyền Owner, hai Repo Admin được chỉ định và quyền khởi chạy build. Kiểm tra quyền thừa kế qua team, GITHUB_TOKEN và tác tử tự động. |
| 1.3.4, 1.3.5 | Org Settings → Authentication security. Kiểm tra/cưỡng chế 2FA sau khi thông báo thành viên; kiểm tra riêng outside collaborators và quyền merge. Sử dụng secret scanning push protection và mặc định token Read tại Repo Settings → Actions → General. |
| 1.3.6, 1.3.9–1.3.12 | Xác minh domain và badge với domain tổ chức sở hữu; giới hạn email notification cho verified domains. Với nhãn mời theo email công ty, SSH CA và IP allow list, dùng chính sách tổ chức/enterprise phù hợp. SAML/IdP, Enterprise Managed Users, SSH CA và IP allow list phụ thuộc gói, mô hình danh tính và khả năng tổ chức. |
| 1.3.13, 1.4.1–1.4.3 | Bật quy trình rà soát audit log/alert, kiểm soát phê duyệt cài GitHub Apps/OAuth Apps tại Org Settings → Third-party access. Lập danh sách installation, permissions, repos và owner, rà soát mỗi quý và thu hồi installation dư sau khi phê duyệt. |
| 1.4.4, 2.1.10, 4.3.4 | Rà soát webhooks của repo, org và hệ thống build; chạy lệnh xoay secret cho từng repo webhook hiện có. Bên nhận kiểm tra HMAC SHA-256 qua `X-Hub-Signature-256` trên body gốc bằng so sánh thời gian hằng và quản lý trùng delivery ID. Lưu chứng cứ delivery đúng được chấp nhận và delivery sai chữ ký bị từ chối. |
| 2.1.2, 2.1.7, 2.2.4, 2.2.5, 2.2.8 | Xác nhận SHA pinning và allowlist Actions, kể cả dependency lồng nhau. Xem xét runner image bất biến, egress policy, runtime security/giám sát tài nguyên toàn bộ workers nếu cần kiểm soát đầy đủ. Lab đang dùng image do GitHub cập nhật và runner hardening ở workflow kiểm tra runner. |
| 2.3.3, 4.2.1–4.2.6, 4.3.1–4.3.3 | Muốn đánh giá phần registry/storage đầy đủ, chọn kho riêng tư có IAM/SSO, giới hạn publisher, bắt buộc attestation khi upload và audit log. Sau khi tạo, kiểm kê tất cả version và xác minh attestation cho từng version. GitHub Actions artifacts/release công khai của lab có phạm vi khác kho package riêng tư. |
| 3.1.1, 3.1.2, 3.1.4, 3.2.1 | Actions → General → Allowed actions and reusable workflows, duyệt chính sách ở mức org cho action theo SHA ở Git, giữ phép dùng GitHub Actions đã duyệt và thêm action lồng nhau khi cần. Kiểm tra Dependency Graph cho npm và PyPI, triển khai policy khoá gói cho mọi repo trong org và yêu cầu SBOM nhà cung cấp theo quy trình vận hành. |
| 5.1.1, 5.1.2, 5.1.4, 5.2.3 | Để áp dụng cho production, tạo repo deployment riêng do nhóm triển khai quản lý và thiết lập environment riêng với approvals, branch rules, audit log. Lab giữ manifest mô phỏng trong `deployment/` và chỉ triển khai vào runner cô lập. |

## Release có xác minh

Trong Repo Settings, bật **Immutable releases** và tắt admin bypass ở environment **release-publishing**. Bảo vệ tag `v*` khỏi cập nhật/xóa với ruleset tag và giới hạn người tạo tag. Chỉ sau khi các thiết lập đã được duyệt, đặt biến ở environment `release-publishing`.

    gh api --method PUT repos/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/immutable-releases
    gh variable set CIS_RELEASE_ENABLED --env release-publishing --body true

Tạo tag hợp lệ trỏ chính xác commit trên `main`, sau đó chạy `app-build.yml` trên `main` với tham số `release_tag`. Workflow xác minh provenance, digest nguồn và signed SBOM trước khi tải ba asset. GitHub tự tạo các link Source code từ tag. Bằng chứng release ký ở đây áp dụng cho các asset do pipeline tạo. Áp dụng tương tự với environment `trusted-decryption`: tắt admin bypass, kiểm tra phạm vi secret, dispatch workflow và ghi lại reviewer, kết luận hai job và link run.
