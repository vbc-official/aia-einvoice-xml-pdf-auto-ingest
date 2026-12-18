#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="452"
SKILL_SLUG="aia-einvoice-xml-pdf-auto-ingest"
REPO_URL="https://github.com/vbc-official/aia-einvoice-xml-pdf-auto-ingest.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Nguồn nhận hóa đơn đầu vào" "Hộp thư kế toán chuyên dụng (Gmail/IMAP) hoặc thư mục Google Drive/OneDrive chứa file XML/PDF."
  printf '  - %s: %s\n' "Thông tin pháp nhân bên mua" "Tên công ty chuẩn, Mã số thuế (MST) và danh sách biến thể cho phép khi đối chiếu."
  printf '  - %s: %s\n' "Cấu trúc bảng đích (Google Sheets / ERP)" "Danh sách cột cần ghi: Ký hiệu, Số hóa đơn, Ngày lập, MST bán, Tên NCC, Tiền trước thuế, Thuế suất, Tiền thuế, Tổng tiền, Chi tiết dòng hàng."
  printf '  - %s: %s\n' "Quy tắc phân loại chi phí / Tài khoản kế toán" "Bảng ánh xạ từ khóa mặt hàng hoặc MST nhà cung cấp sang mã chi phí / bộ phận chịu phí."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Luồng tự động đọc email/Drive, giải nén zip và phân tách XML/PDF."
  printf '%s\n' "2. [ ] Bộ parser XML chuẩn Nghị định 123 và JSON Schema trích xuất dự phòng cho PDF."
  printf '%s\n' "3. [ ] Template Google Sheets 2 lớp (Tổng hợp + Chi tiết) có cột trạng thái kiểm tra MST và sai số."
  printf '%s\n' "4. [ ] Kịch bản kiểm thử với ít nhất 10 mẫu hóa đơn từ các nhà cung cấp khác nhau (VNPT, Viettel, MISA, Bkav)."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
