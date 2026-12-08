# Handoff CIS ngày 2026-12-08

[Tổng kết và số liệu theo từng phần](BAO_CAO_TONG_KET_CIS.md) · [Ma trận 120 mã](cis-controls.csv) · [Ngoại lệ được duyệt](cis-exceptions.md)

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
