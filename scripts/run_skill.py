#!/usr/bin/env python3
"""Python runner and input validator for aia-einvoice-xml-pdf-auto-ingest."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "452",
  "slug": "aia-einvoice-xml-pdf-auto-ingest",
  "title": "Tự động đọc, bóc tách hóa đơn điện tử XML/PDF vào Google Sheets / ERP",
  "description": "Xây dựng quy trình tự động thu thập hóa đơn điện tử từ email/thư mục, ưu tiên phân tích chính xác 100% từ file XML chuẩn Nghị định 123/2020/NĐ-CP và kết hợp OCR/LLM cho file PDF, đối chiếu MST/tổng tiền và đẩy vào Google Sheets hoặc ERP.",
  "category": "AI Agent, Tự động hóa & BI Dữ liệu",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Nguồn nhận hóa đơn đầu vào",
      "detail": "Hộp thư kế toán chuyên dụng (Gmail/IMAP) hoặc thư mục Google Drive/OneDrive chứa file XML/PDF."
    },
    {
      "field": "Thông tin pháp nhân bên mua",
      "detail": "Tên công ty chuẩn, Mã số thuế (MST) và danh sách biến thể cho phép khi đối chiếu."
    },
    {
      "field": "Cấu trúc bảng đích (Google Sheets / ERP)",
      "detail": "Danh sách cột cần ghi: Ký hiệu, Số hóa đơn, Ngày lập, MST bán, Tên NCC, Tiền trước thuế, Thuế suất, Tiền thuế, Tổng tiền, Chi tiết dòng hàng."
    },
    {
      "field": "Quy tắc phân loại chi phí / Tài khoản kế toán",
      "detail": "Bảng ánh xạ từ khóa mặt hàng hoặc MST nhà cung cấp sang mã chi phí / bộ phận chịu phí."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Thu thập tự động và ghép cặp file XML - PDF",
      "actions": [
        "Lắng nghe email mới có file đính kèm (.zip, .xml, .pdf) hoặc file tải lên thư mục đầu vào; tự động giải nén nếu là file .zip.",
        "Gắn định danh file và ghép cặp file XML với file PDF đi cùng nếu cùng tên hoặc cùng số hóa đơn để ưu tiên đọc XML làm nguồn chuẩn."
      ]
    },
    {
      "stepTitle": "Bóc tách dữ liệu chuẩn xác từ XML và dự phòng OCR/LLM cho PDF",
      "actions": [
        "Với file XML: parse trực tiếp các thẻ chuẩn (KHMSHDon, KHHDon, SHDon, NLap, NBan/MST, NMua/MST, TToan/TgTCThue, TgTThue, TgTTTBSo và danh sách HHDVu).",
        "Với file chỉ có PDF (không kèm XML): chạy trích xuất text hoặc Vision OCR/LLM theo JSON Schema cố định và đánh dấu cờ 'Needs_XML_Verify' để kế toán lưu ý."
      ]
    },
    {
      "stepTitle": "Kiểm tra logic toán học, MST bên mua và chống trùng lặp",
      "actions": [
        "Kiểm tra MST bên mua trên hóa đơn có khớp MST công ty không; nếu sai MST bên mua thì đưa vào hàng đợi cảnh báo ngay.",
        "Kiểm tra công thức cộng ngang/dọc và kiểm tra khóa chống trùng (MST_Ban + KHHDon + SHDon) trước khi ghi."
      ]
    },
    {
      "stepTitle": "Ánh xạ mã chi phí và ghi vào Google Sheets / ERP",
      "actions": [
        "Tra cứu MST nhà cung cấp hoặc tên hàng hóa qua bảng quy tắc để gợi ý mã tài khoản/bộ phận chi phí.",
        "Ghi đồng thời 1 dòng tổng hợp vào sheet 'HoaDon_TongHop' và N dòng chi tiết vào sheet 'HoaDon_ChiTiet' (hoặc gọi API tạo chứng từ nháp vào ERP), kèm link file gốc."
      ]
    },
    {
      "stepTitle": "Báo cáo ngoại lệ và lưu trữ chứng từ có cấu trúc",
      "actions": [
        "Di chuyển file gốc vào thư mục lưu trữ theo cấu trúc Năm/Tháng/MST_NCC để phục vụ quyết toán thuế.",
        "Gửi thông báo tổng hợp cuối ngày cho kế toán gồm: số hóa đơn xử lý thành công, hóa đơn bị lệch tiền hoặc sai MST cần kiểm tra tay."
      ]
    }
  ],
  "rules": [
    "Kiểm tra khớp toán học: |(TgTCThue + TgTThue) - TgTTTBSo| <= 10 VND (cho phép sai số làm tròn tối đa 10 đồng).",
    "Khóa duy nhất chống trùng hóa đơn: Unique_Key = Normalize(MST_Ban) + '_' + Normalize(KHHDon) + '_' + Normalize(SHDon).",
    "Thứ tự ưu tiên nguồn dữ liệu: XML (độ tin cậy 100%) > PDF Text Layer > PDF Scan/Ảnh OCR (bắt buộc qua bước kiểm tra sai số)."
  ],
  "pitfalls": [
    "Dùng AI/OCR đọc cả file PDF trong khi đã có sẵn file XML đính kèm, vừa tốn chi phí token vừa có nguy cơ đọc nhầm số 0 thành chữ O hoặc lệch dấu chấm/phẩy.",
    "Không kiểm tra MST bên mua khiến hóa đơn xuất nhầm cho công ty khác hoặc hóa đơn cá nhân vẫn được đẩy vào bảng chi phí.",
    "Ghi đè hoặc bỏ qua kiểm tra trùng lặp khi nhà cung cấp gửi lại email hóa đơn điều chỉnh hoặc nhắc thanh toán."
  ],
  "checklist": [
    "Luồng tự động đọc email/Drive, giải nén zip và phân tách XML/PDF.",
    "Bộ parser XML chuẩn Nghị định 123 và JSON Schema trích xuất dự phòng cho PDF.",
    "Template Google Sheets 2 lớp (Tổng hợp + Chi tiết) có cột trạng thái kiểm tra MST và sai số.",
    "Kịch bản kiểm thử với ít nhất 10 mẫu hóa đơn từ các nhà cung cấp khác nhau (VNPT, Viettel, MISA, Bkav)."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
