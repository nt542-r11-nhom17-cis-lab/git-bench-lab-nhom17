# Chạy cấu hình CIS bằng tài khoản Owner

Mở repository ở nhánh `work` → **Code → Codespaces → Create codespace** rồi mở Terminal. Có thể chạy cấu hình trước khi merge PR #8. Lệnh áp dụng tác động tới repo và org thật, kể cả ruleset của `main`. [Nhánh work](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/tree/work)

## 1. Đăng nhập và chọn team

Chạy từ thư mục gốc của repo trong Codespaces. Hai lệnh đầu bỏ token tích hợp khỏi phiên shell để `gh` dùng tài khoản bạn đăng nhập. Đăng nhập bằng tài khoản Org Owner và hoàn tất bước cấp quyền theo hướng dẫn của GitHub.

```bash
unset GH_TOKEN GITHUB_TOKEN
git switch work
git pull --ff-only origin work
gh auth login --hostname github.com --git-protocol https --web --scopes repo,admin:org
gh api user/memberships/orgs/nt542-r11-nhom17-cis-lab --jq '{role,state}'
gh api orgs/nt542-r11-nhom17-cis-lab/teams --paginate --jq '.[] | [.name,.slug] | @tsv'
```

Kiểm tra kết quả membership là `role: admin`, `state: active`. Nếu danh sách team vẫn báo 403, kiểm tra tài khoản đăng nhập và chính sách cho phép GitHub CLI của org. Token tích hợp dùng lúc lập báo cáo trả 403 ở endpoint teams, nên chưa xác nhận được slug nào.

Vào **Teams**, chọn team được nhóm duyệt để merge. Nếu chưa có, bấm **New team**, ví dụ đặt tên **CIS Merge Maintainers**. Thêm đúng người được phép merge, rồi vào **Repositories** của team, thêm repo bài lab với quyền **Write**. Slug là phần sau `/teams/` trong URL của team. Giữ ruleset bảo vệ `main` hiện tại và vẫn lấy đủ hai approvals cho PR #8. [Teams của org](https://github.com/orgs/nt542-r11-nhom17-cis-lab/teams)

## 2. Chạy áp dụng và kiểm tra lại

Dán khối này sau khi có slug thật. Khi được hỏi, điền slug từ GitHub, ví dụ `cis-merge-maintainers` nếu GitHub đã tạo đúng slug đó.

```bash
read -r -p 'Slug team đã duyệt: ' CIS_MERGE_TEAM
export CIS_MERGE_TEAM
if [[ -n "$CIS_MERGE_TEAM" ]] &&
   gh api "orgs/nt542-r11-nhom17-cis-lab/teams/$CIS_MERGE_TEAM" --jq .slug; then
  bash scripts/github-setup/setup.sh --audit
  bash scripts/github-setup/setup.sh --apply
  bash scripts/github-setup/setup.sh --audit
fi
```

`--apply` xử lý các nhóm độc lập và báo nhóm còn lỗi. Script chỉ thêm context bắt buộc sau khi đã thấy chúng xanh trên PR dùng để xác minh. Chuẩn bị khóa, reviewer và webhook secret đã được duyệt nếu script báo thiếu. Xem cách truyền input tại [hướng dẫn cấu hình](REMAINING_GITHUB_SETTINGS.vi.md).

## 3. Đường dẫn thao tác cho 15 nhóm bị 403

Kết quả 403 dưới đây thuộc token tích hợp trong lượt trước. Nếu UI thiếu tùy chọn, kiểm tra quyền, gói GitHub và chính sách ở cấp org. [Log apply](evidence/owner-apply.log)

| Nhóm | Mở trang và thực hiện |
| --- | --- |
| Merge và auto merge | Tắt merge commits, giữ squash/rebase và bật auto merge ở Pull Requests. [Settings → General][general] |
| Quyền mặc định token Actions | Đặt Read repository contents and packages permissions, bỏ quyền để Actions tạo hoặc duyệt PR. [Settings → Actions → General][actions] |
| Phê duyệt PR từ fork | Chọn Require approval for all external contributors. [Settings → Actions → General][actions] |
| Allowlist và SHA pinning | Chọn allowlist phù hợp, bật full length SHA và đối chiếu [danh sách được duyệt](github-actions-allowlist.json). [Settings → Actions → General][actions] |
| Dependabot alerts | Bật Dependency graph nếu cần, rồi bật Dependabot alerts. [Settings → Advanced Security][security] |
| Dependabot security updates | Bật Dependabot security updates. [Settings → Advanced Security][security] |
| Secret scanning và push protection | Bật cả hai tùy chọn ở mục Secret scanning. [Settings → Advanced Security][security] |
| CodeQL default setup | Code scanning → CodeQL analysis → Set up → Default. [Settings → Advanced Security][security] |
| Ruleset bảo vệ main | Mở ruleset đang áp dụng cho default branch. Đối chiếu [policy](default-branch-ruleset.json), giữ hai approvals, chữ ký và các checks đang có. Chỉ thêm context đã xanh trên PR. [Settings → Rules → Rulesets][rules] |
| Quyền thành viên và mặc định bảo mật org | Hạ Base permissions và giới hạn tạo repo ở Member privileges. Bật mặc định Dependency graph và Dependabot cho repo mới trong phần bảo mật org. [Member privileges][privileges] · [Security settings của org][orgsec] |
| Môi trường giải mã | Mở `trusted-decryption`, đặt reviewer đã duyệt, chặn tự duyệt, tắt admin bypass và chỉ cho phép branch `main`. [Settings → Environments][envs] |
| Môi trường release | Tạo hoặc mở `release-publishing` và áp cùng các bảo vệ với nhóm reviewer đã duyệt. [Settings → Environments][envs] |
| Phạm vi khóa giải mã | Đặt `ARTIFACT_DECRYPTION_PRIVATE_KEY_PEM` ở environment `trusted-decryption`, và `ARTIFACT_RECIPIENT_PUBLIC_KEY_PEM` ở repository Actions variables. Dùng cặp PEM đã duyệt. [Environments][envs] · [Actions variables][vars] |
| Tag, immutable releases và bật release | Đặt tag ruleset cho `v*` chặn sửa/xóa, bật immutable releases. Chỉ đặt biến `CIS_RELEASE_ENABLED=true` trong `release-publishing` sau khi kiểm reviewer, main-only và admin bypass đã tắt. [Rulesets][rules] · [General][general] · [Environments][envs] |
| TLS webhook | Với từng webhook đang dùng, chọn HTTPS và Enable SSL verification. Thống nhất secret với receiver, kiểm tra HMAC và thử delivery. [Settings → Webhooks][hooks] |

[general]: https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/settings
[actions]: https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/settings/actions
[security]: https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/settings/security_analysis
[rules]: https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/settings/rules
[privileges]: https://github.com/organizations/nt542-r11-nhom17-cis-lab/settings/member_privileges
[orgsec]: https://github.com/organizations/nt542-r11-nhom17-cis-lab/settings/security_analysis
[envs]: https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/settings/environments
[vars]: https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/settings/variables/actions
[hooks]: https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/settings/hooks
