# Áp dụng chính sách GitHub cho lab CIS

Chạy từ thư mục gốc bằng tài khoản Repo Admin. Cần quyền Org Owner để sửa thiết lập toàn tổ chức. GitHub CLI đã đăng nhập và jq phải có sẵn. Lệnh audit chỉ đọc thông tin mà token hiện tại được phép truy cập.

    bash scripts/github-setup/setup.sh --audit
    bash scripts/github-setup/setup.sh --apply

Một lần áp dụng xử lý các nhóm độc lập. Script cài token Actions đọc mặc định, yêu cầu maintainer duyệt workflow PR từ tất cả cộng tác viên ngoài qua fork, SHA pinning và allowlist, cấu hình merge, Dependabot, secret scanning và CodeQL khi API cho phép. Nó đồng bộ ruleset theo tên, giữ các rule bổ sung và các context đã có, đặt bảo vệ môi trường/tag và immutable releases, xác minh phạm vi khóa giải mã và điều chỉnh xác minh TLS của webhook đang hoạt động. Tài khoản Org Owner có thể chạy cùng lệnh để áp dụng base permission tối thiểu và giới hạn tạo repo của lab.

Script giữ ruleset nhánh chính hiện tại nếu bất kỳ context định thêm chưa xanh trên PR được chọn. Nó tiếp tục các nhóm khác khi một endpoint báo lỗi, in nhóm chưa hoàn thành và trả mã thoát khác 0. Xem kết quả `--audit` sau khi chạy để lưu bằng chứng đã áp dụng. Việc bật tự động merge vẫn giữ yêu cầu hai review, chữ ký, CODEOWNERS và status checks.

| Nếu cần cấu hình riêng | Input tùy chọn trước cùng lệnh |
| --- | --- |
| Giới hạn merge vào đúng team được duyệt | Đặt `CIS_MERGE_TEAM` thành slug team có quyền Write. Khi chưa có team được duyệt, script giữ rule hiện tại và báo rõ thiếu input. |
| Chọn PR làm bằng chứng cho context | Đặt `CIS_CHECK_PR`. Mặc định dùng PR #8. |
| Tạo environment với reviewers đã được duyệt | Mặc định giữ reviewers hiện có hoặc lấy reviewers của `trusted-decryption` cho `release-publishing`. Admin có thể truyền tối đa sáu cờ `--reviewer LOGIN`. |
| Cấp hoặc xoay khóa giải mã | Đặt `CIS_ARTIFACT_PUBLIC_KEY_FILE` và `CIS_ARTIFACT_PRIVATE_KEY_FILE` trỏ tới cặp PEM đã duyệt. Script so dấu vân tay khóa và gửi khóa riêng qua stdin vào đúng environment. |
| Xoay webhook secret đã thống nhất với bên nhận | Đặt `CIS_WEBHOOK_ID` và `CIS_WEBHOOK_SECRET_FILE`. Script xác minh URL đã là HTTPS và bật kiểm TLS; receiver phải thực thi HMAC và chống phát lại. |

Nếu gói hoặc token từ chối API quản trị, lưu mã HTTP và tên nhóm từ `--audit`. Với repo public, kiểm tra danh sách [GitHub Actions được duyệt](github-actions-allowlist.json) trước khi đổi policy. Rule mới chỉ được áp dụng sau khi PR có bằng chứng context xanh. Mọi giá trị bí mật được cấp riêng từ người có quyền.

Để lưu kết quả đọc sau khi áp dụng, chạy từ root repo. JSON ghi context đang bắt buộc, context có thể thêm, trạng thái đọc của audit log, fork approval, môi trường và số webhook TLS. Các mục không có quyền đọc có mã HTTP và giá trị rỗng. Dữ liệu không chứa secret hoặc URL webhook.

    bash scripts/github-setup/collect-evidence.sh nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17 8 > cis-owner-evidence.json

## Thao tác trên GitHub không được API thiết lập trong lab

1. **PR #8 → Files changed → Review changes → Approve.** Hai reviewer đủ điều kiện, gồm CODEOWNER theo ruleset, duyệt commit hiện tại. Kiểm tra các checks và xử lý thread. Người có quyền bấm **Squash and merge** sau khi đủ điều kiện, hoặc lên lịch auto-merge sau khi script bật tùy chọn cấp repo. [PR #8](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/pull/8)
2. **Organization → Settings → Authentication security và Member privileges.** Kiểm tra Require two-factor authentication cho thành viên và outside collaborators. Xác nhận chính sách tạo team, xóa issue, xóa/chuyển repo. Các trường đọc được ở REST không có đối số ghi tương ứng trong PATCH organization. [Member privileges](https://docs.github.com/en/organizations/managing-organization-settings/managing-member-privileges-in-your-organization)
3. **Organization → Settings → Third-party access.** Bật quy trình phê duyệt app, kiểm tra các installation và quyền của chúng. Xác minh domain của tổ chức trong **Verified and approved domains** nếu tổ chức có domain để xác minh. [Thiết lập tổ chức](https://docs.github.com/en/organizations/managing-organization-settings)
4. **Repository → Settings → Environments → release-publishing và trusted-decryption.** Bỏ chọn cho phép admin bỏ qua protection rules nếu tùy chọn đang bật. Chạy lại `--apply` để bật biến release sau khi script đọc được approver, branch policy và admin bypass đã tắt. [Thiết lập môi trường](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)

## Công việc quản trị đòi hỏi quyết định hoặc hạ tầng

- Owner xem báo cáo nhánh không hoạt động và repo public trước mỗi kỳ rà soát. Xóa nhánh, lưu trữ repo, thu hồi người dùng hoặc app cần biên bản duyệt đối tượng cụ thể. Audit log phải bao phủ thay đổi visibility và ruleset; snapshot public chỉ thấy trạng thái tại thời điểm chụp. Kiểm tra người trực nhận cảnh báo bất thường. [GitHub audit log](https://docs.github.com/en/organizations/keeping-your-organization-secure/managing-security-settings-for-your-organization/reviewing-the-audit-log-for-your-organization)
- Duyệt Owner, outside collaborators, quyền hiệu lực của repo và bằng chứng MFA. Tại lần đo của PR #8, REST trả đúng hai Repo Admin hiệu lực trong danh sách collaborators. Quyền mời/xóa thành viên và cấu hình MFA toàn tổ chức vẫn thuộc Org Owner.
- Chỉ tạo release khi nhóm đã chọn phiên bản và có tag `vMAJOR.MINOR.PATCH` trỏ tới đúng commit main. **Actions → Dedicated Application Build Pipeline → Run workflow** với tham số `release_tag`. Workflow xác minh lại OIDC, tag, SBOM và digest từng asset, rồi đối chiếu SHA-256 từ GitHub. Với artifact mã hóa thật, chạy **Protected Artifact** trên main và duyệt môi trường giải mã.
- Áp policy supply chain cho các repo thuộc phạm vi và lưu SBOM từ supplier có cung cấp. Dependency Snapshot job chỉ gửi graph thật trên main, nên đối chiếu GitHub Dependency Graph sau khi merge. Repository deployment riêng, immutable runner images, giám sát runtime toàn worker, Enterprise hoặc package registry cần quyết định phạm vi theo [hồ sơ ngoại lệ](cis-exceptions.md).
