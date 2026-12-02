# CIS GitHub Benchmark v1.2.0 — repo lab hợp nhất

Bản làm việc để triển khai và kiểm chứng 120 khuyến nghị. Bảng theo dõi tại [docs/cis-controls.csv](docs/cis-controls.csv) có mã, tiêu chí, phương pháp và số trang in của PDF cho từng mục. Chỉ điền “Đạt” sau khi ghi bằng chứng đúng hệ thống đích và ngày xác minh.

## Nguồn

| Repo | Commit nhập |
|---|---|
| dtk01062006/cis-github-actions-lab | 44b2a579e85c6cc5dd8b272ab69416cbff2ac212 |
| nt542-r11-nhom17-cis-lab/finalrepo | e052945db5b4a2bace480b5ab98446a8b82da02e |

Nhập snapshot vào lịch sử Git mới. Các pipeline kiểm tra dependency, mã hóa, ký và kiểm tra chữ ký, truy xuất nguồn gốc, giám sát runner và quét cấu hình cùng nằm trong .github/workflows. Thay workflow chỉ in thông báo bằng Bandit. Trivy trả mã lỗi khi có phát hiện theo ngưỡng HIGH/CRITICAL. Các kết quả trong docs/upstream-history là tài liệu của nguồn và chỉ áp dụng ở đó.

## Đưa vào vận hành

1. Tại organization dành cho lab, tạo repo đích, đưa commit khởi tạo lên main rồi xác nhận danh tính hai quản trị viên và nhóm review có quyền write. Thiết lập CODEOWNERS cho mã nhạy cảm, .github, các manifest phụ thuộc và chính file CODEOWNERS. Ví dụ nguồn trong docs/upstream-history cần đổi sang nhóm thực của đích.
2. Chạy các workflow trên PR ở repo đích, đối chiếu tên check thực tế với docs/default-branch-ruleset.json. Nhập ruleset vào Settings → Rules → Rulesets. Thử các PR có check lỗi, thiếu lượt duyệt, commit chưa ký và thảo luận chưa giải quyết. Lưu kết quả cùng cấu hình hiệu lực và nhật ký thay đổi.
3. Tạo cặp khóa mã hóa riêng cho đích. Đặt PEM công khai vào repository variable ARTIFACT_RECIPIENT_PUBLIC_KEY_PEM và khóa riêng vào environment secret ARTIFACT_DECRYPTION_PRIVATE_KEY_PEM của trusted-decryption. Giới hạn nhánh main, cấu hình reviewer bắt buộc và ngăn tự duyệt trước khi chạy workflow mã hóa thủ công. Kiểm tra log giải mã và kiểm tra người không có quyền bị từ chối.
4. Kiểm tra từng mục cấp organization cùng owner, gồm danh tính, MFA, domain, SSH CA, IP, app, webhook và audit log. Xác nhận miền, CA, dải IP và tài khoản quản trị thực tế trước khi cấu hình. Các thay đổi phải nằm trong phạm vi organization đích đã thống nhất.
5. Ghi rõ registry, người có quyền upload và admin, cơ chế ký tin cậy và xác minh lúc nhận artifact. Dùng bản phát hành của repo đích để thử cả artifact hợp lệ và artifact đã bị sửa. Public key đi kèm artifact demo cần đối chiếu với nguồn tin cậy độc lập.
6. Xác định môi trường triển khai và người được phép triển khai. Thu bằng chứng cho quyền production, cấu hình được pin, quy trình deploy tự động và khả năng dựng lại cùng phiên bản. Với kiểm soát định kỳ, lưu lần kiểm tra thực tế, người phụ trách và lịch tiếp theo.
7. Với mỗi mã trong bảng, mở trang tương ứng của PDF và thực hiện mục Audit trên đúng phạm vi. Ghi link cấu hình, run, log hoặc biên bản phù hợp. Ghi rõ thiếu tính năng, chưa triển khai hoặc thiếu quyền khi còn khoảng trống.

Repository hiện có các pipeline mẫu và ruleset đề xuất. Registry, triển khai, quyền organization, review thực tế và các bằng chứng vận hành phải được thiết lập ở đích.
