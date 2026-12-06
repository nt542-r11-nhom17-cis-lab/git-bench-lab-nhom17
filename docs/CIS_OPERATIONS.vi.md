# Vận hành và thu thập bằng chứng CIS

## Kiểm soát thay đổi

Gắn issue vào PR, thêm kế hoạch kiểm thử và lưu liên kết PR trong audit. Thay đổi workflow, manifest, policy, baseline owner, lockfile, ruleset và ngoại lệ đều qua CODEOWNERS. Xem quyền Write của từng CODEOWNER, quy tắc mặc định và kết quả check bên cạnh chính sách trong Git.

Song song với ma trận, Admin lưu kết quả thực thi theo repo, commit, run ID và job. Phân biệt kết quả tại máy local với kết quả GitHub Actions của đúng commit. Check được skip, run trên nhánh khác hoặc trạng thái API 403 cần theo dõi riêng.

## Rà soát repo, thành viên và ứng dụng

Hằng tuần, dùng artifact `repository-inventory`, báo cáo danh sách nhánh quá 90 ngày, fork và visibility. Đối chiếu với PR đang mở và xác nhận owner chịu trách nhiệm trước khi xóa nhánh stale. Mỗi tháng, Org Owner rà soát visibility, fork ngoài tổ chức, repo quá hạn sử dụng, quyền Admin, thành viên, outside collaborators và quyền app. Dùng audit log để đối chiếu thay đổi ruleset, repo và quyền truy cập. Lưu issue nội bộ có phạm vi, người duyệt, ngày, bằng chứng, quyết định và thời hạn theo dõi.

Mỗi quý, kiểm tra installation không dùng, phạm vi repo và từng quyền đọc/ghi. Yêu cầu HMAC và TLS cho webhook hoạt động, diễn tập xoay secret cùng receiver và theo dõi delivery. Kiểm tra tài khoản phân phối, deploy và package registry cùng chính sách 2FA, thời hạn và quyền tối thiểu.

## Duyệt dependency và nhà cung cấp

Duyệt các mục mới trong chính sách theo tên, version, nguồn, license, advisory, tuổi, quyền publish và provenance. Lưu mã SPDX/CycloneDX cùng checksum và bằng chứng chữ ký từ mỗi nhà cung cấp có SBOM. Nếu nhà cung cấp chưa có SBOM, ghi tình trạng và phương án đánh giá/rà soát có thời hạn trước khi phê duyệt; SBOM sinh từ lockfile là bằng chứng inventory của lab. Owner bộ phận an toàn phải duyệt baseline theo chính sách của tổ chức.

Chỉ dùng npm registry chính thức, PyPI chính thức và lockfile có hash. So sánh license từ wheel và npm package đã xác minh. PyPI public project page cung cấp danh sách tài khoản maintainer, thiếu thông tin phân tách Owner/Maintainer và thay đổi vai trò; so sánh chính xác thêm/bớt account, coi lỗi lấy dữ liệu là thất bại và xác minh thay đổi bằng nguồn duy trì độc lập. Đối với npm so sánh danh sách `maintainers` hiện tại. Khi registry xoay key, lấy key ID và xác minh SHA-256 của DER qua kênh đã duyệt trước khi sửa policy.

Trên PR của Dependabot, đối chiếu manifest, cập nhật lại `requirements.lock` cùng tất cả hash hoặc npm lockfile, cập nhật baseline có chủ đích, và yêu cầu duyệt CODEOWNERS. Quét cả lock ứng dụng và công cụ CI theo phạm vi riêng. Gate tuổi hiện áp dụng cho sáu gói ứng dụng. Khi thu hồi một ngoại lệ, cập nhật tài liệu và ma trận trong cùng PR.

## Tính toàn vẹn, lưu trữ và deployment

Job build tạo hai archive và hai SBOM độc lập rồi so sánh nội dung. GitHub OIDC ký provenance và SBOM trên `main`; giới hạn danh tính ký theo repository, workflow, ref, commit và GitHub-hosted runner. Người nhận xác minh bằng GitHub CLI mới có lệnh `gh attestation verify` và `scripts/verify-build-attestations.sh`. Đặt `GITHUB_REPOSITORY` và `GITHUB_SHA` thành repository nguồn và commit được phê duyệt, rồi truyền thư mục asset vào script. Kênh phát hành chỉ nên nhận tài liệu phải công khai. Dữ liệu nhạy cảm dùng kho riêng hoặc mã hóa theo recipient key.

Workflow mã hóa giữ khóa riêng trong environment. Cần kiểm tra hai job trên `main` với reviewer thực tế và duy trì kiểm thử local xác nhận khóa sai hoặc ciphertext sửa đổi bị từ chối.

Lab smoke test kiểm tra archive, manifest cùng commit và hai thư mục triển khai cách ly. Khi mở rộng production, dùng storage riêng, deployment repo riêng, IAM tối thiểu, kiểm tra chữ ký trước deployment và ghim file manifest tới commit/digest đã được phê duyệt. Runner image GitHub-hosted do nhà cung cấp cập nhật. Các run mô phỏng runner scan và resource monitoring có phạm vi trong từng workflow.
