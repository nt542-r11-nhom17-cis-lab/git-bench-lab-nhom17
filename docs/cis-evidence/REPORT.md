# Báo cáo kiểm tra CIS GitHub Benchmark v1.2.0

Ngày đối chiếu **06/12/2026**. Phạm vi là 120 khuyến nghị đối với repository `git-bench-lab-nhom17`. [Bảng 120 mục](cis-controls.csv) ghi mã, trang in của benchmark, trạng thái, nguồn và đường dẫn ảnh. Khi một ảnh liên quan đến nhiều mục, kết quả từng mục vẫn dựa trên phạm vi kiểm tra ghi trong bảng.

| Phần benchmark | Số mục |
|---|---:|
| Source Code | 50 |
| Build Pipelines | 33 |
| Dependencies | 12 |
| Artifacts | 14 |
| Deployment | 11 |
| **Tổng số mục theo dõi** | **120** |

## Kết quả

- Nhánh mặc định có ruleset **Active**. GitHub yêu cầu hai lượt duyệt, review của CODEOWNERS và chín check bắt buộc. PR #1 và PR #2 vẫn đang mở vào ngày đối chiếu.
- Chín check bắt buộc trên PR #2 đều thành công. Check tuổi dependency báo lỗi vì bản vá `certifi 2026.10.18` chưa quá 60 ngày. Grype báo lỗ hổng mức Medium trở lên trên gói của Ubuntu runner.
- Gói build và SBOM đã tạo trên PR #2. Job attestation được bỏ qua trên PR và dành cho lần chạy trên `main`. Môi trường giải mã và kho triển khai thực tế cần lần chạy với cấu hình đích.
- Kết quả là bằng chứng kỹ thuật theo từng mục. Trạng thái **đã thử trên PR** thể hiện phạm vi của nhánh kiểm tra. Các mục về quyền, vận hành định kỳ hoặc hạ tầng cần bằng chứng tương ứng trước khi kết luận đạt.

## Kiểm tra artifact tải từ GitHub Actions

| Kiểm tra | Kết quả |
|---|---|
| ZIP build `cis-lab-build` | SHA-256 `bd0cad77215154f1ecf17cf0c89a647d58fe42b93735f22f4e8766ed5093be61` trùng digest trên GitHub |
| Dựng lại `cis-lab.tar` | Lấy commit `34103fc70c495a4310a185cd0a99ae2c59aa1225` từ chính archive. Archive dựng lại khớp từng byte với bản tải xuống. SHA-256 `bc8b4229ebcddb8e5c45e09f8852c9f2f3a8372caa349c6f398f6e309550e456` |
| SBOM ứng dụng | Hợp lệ theo schema CycloneDX 1.5 và chứa 6 thành phần |
| ZIP demo chữ ký | SHA-256 `710b07c4185efbe1f28414d3be831127b853eaf5526f62f4b3bbbb2e14418eeb` trùng digest trên GitHub |
| Chữ ký demo | OpenSSL xác minh ba tệp gốc bằng public key đi kèm và từ chối ba tệp có nội dung thay đổi. Hash của artifact và SBOM khớp `origin.json`. Kiểm tra này xác nhận tính toàn vẹn theo khóa demo. |

## Ảnh minh chứng

| Ảnh | Nội dung và nguồn GitHub | Mục liên quan |
|---|---|---|
| [Ảnh 01](images/01-ruleset.jpg) | [Ruleset Active trên nhánh mặc định](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/rules/28615472) | 1.1.3, 1.1.4, 1.1.7, 1.1.9–1.1.14, 1.1.16, 1.1.17, 1.1.20 |
| [Ảnh 02](images/02-review-pr.jpg) | [PR #1 chờ hai lượt duyệt](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/pull/1) | 1.1.3, 1.1.7, 1.1.9 |
| [Ảnh 03](images/03-codeql.jpg) | [CodeQL phân tích workflow Actions và Python](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47617652287) | 1.1.18, 1.5.4 |
| [Ảnh 04](images/04-dependency.jpg) | [Kiểm tra gói Python, npm và tuổi phiên bản](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47617656559) | 2.4.2, 2.4.3, 3.1.4, 3.1.5, 3.1.7, 3.1.8, 3.2.2 |
| [Ảnh 05](images/05-build-sbom.jpg) | [Source archive, SBOM CycloneDX và trạng thái job attestation](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47617656656) | 2.3.2, 2.4.4–2.4.6, 3.1.3, 3.1.6 |
| [Ảnh 06](images/06-runner.jpg) | [Kiểm tra mạng runner và kết quả Grype](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47617656601) | 2.1.8, 2.2.4, 2.2.6 |
| [Ảnh 07](images/07-signature-demo.jpg) | [SBOM runner, bộ chữ ký demo và metadata nguồn gốc](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/46994377768) | 2.4.5, 2.4.6, 4.1.1, 4.4.1 |
| [Ảnh 08](images/08-security-pipeline.jpg) | [Gitleaks, Actionlint và Trivy](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47617656547) | 1.5.1–1.5.3, 1.5.5, 2.3.8, 5.1.5 |
| [Ảnh 09](images/09-license.jpg) | [Quét giấy phép Python và npm](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47617656536) | 1.5.6, 3.2.3 |
| [Ảnh 10](images/10-workflow-audit.jpg) | [Zizmor kiểm tra cấu hình workflow](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/actions/runs/47617656529) | 1.5.2, 2.3.6 |
| [Ảnh 11](images/11-pr-checks.jpg) | [Trạng thái kiểm tra và điều kiện merge trên PR #2](https://github.com/nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17/pull/2) | 1.1.3, 1.1.7, 1.1.9 |

### Ảnh 01 · Ruleset Active trên nhánh mặc định

![Ruleset Active trên nhánh mặc định](images/01-ruleset.jpg)

### Ảnh 02 · PR #1 chờ hai lượt duyệt

![PR #1 chờ hai lượt duyệt](images/02-review-pr.jpg)

### Ảnh 03 · CodeQL phân tích workflow Actions và Python

![CodeQL phân tích workflow Actions và Python](images/03-codeql.jpg)

### Ảnh 04 · Kiểm tra gói Python, npm và tuổi phiên bản

![Kiểm tra gói Python, npm và tuổi phiên bản](images/04-dependency.jpg)

### Ảnh 05 · Source archive, SBOM CycloneDX và trạng thái job attestation

![Source archive, SBOM CycloneDX và trạng thái job attestation](images/05-build-sbom.jpg)

### Ảnh 06 · Kiểm tra mạng runner và kết quả Grype

![Kiểm tra mạng runner và kết quả Grype](images/06-runner.jpg)

### Ảnh 07 · SBOM runner, bộ chữ ký demo và metadata nguồn gốc

![SBOM runner, bộ chữ ký demo và metadata nguồn gốc](images/07-signature-demo.jpg)

### Ảnh 08 · Gitleaks, Actionlint và Trivy

![Gitleaks, Actionlint và Trivy](images/08-security-pipeline.jpg)

### Ảnh 09 · Quét giấy phép Python và npm

![Quét giấy phép Python và npm](images/09-license.jpg)

### Ảnh 10 · Zizmor kiểm tra cấu hình workflow

![Zizmor kiểm tra cấu hình workflow](images/10-workflow-audit.jpg)

### Ảnh 11 · Trạng thái kiểm tra và điều kiện merge trên PR #2

![Trạng thái kiểm tra và điều kiện merge trên PR #2](images/11-pr-checks.jpg)
