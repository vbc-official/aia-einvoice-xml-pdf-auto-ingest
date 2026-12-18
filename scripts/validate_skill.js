#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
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
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
