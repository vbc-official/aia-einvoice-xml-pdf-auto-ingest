---
name: aia-einvoice-xml-pdf-auto-ingest
description: >-
  Kích hoạt khi: Bộ phận Kế toán mất hàng giờ mỗi ngày để tải hóa đơn điện tử từ email nhà cung cấp rồi gõ tay từng dòng vào Excel hoặc phần mềm kế toán. Xây dựng quy trình tự động thu thập hóa đơn điện tử từ email/thư mục, ưu tiên phân tích chính xác 100% từ file XML chuẩn Nghị định 123/2020/NĐ-CP và kết hợp OCR/LLM cho file PDF, đối chiếu MST/tổng tiền và đẩy vào Google Sheets hoặc ERP. Đầu ra: Luồng tự động đọc email/Drive, giải nén zip và phân tách XML/PDF.
---

# Tự động đọc, bóc tách hóa đơn điện tử XML/PDF vào Google Sheets / ERP

> **Nhóm chuyên môn:** AI Agent, Tự động hóa & BI Dữ liệu | **Repository:** `vbc-official/aia-einvoice-xml-pdf-auto-ingest`

## 1. Khi nào kích hoạt
- Bộ phận Kế toán mất hàng giờ mỗi ngày để tải hóa đơn điện tử từ email nhà cung cấp rồi gõ tay từng dòng vào Excel hoặc phần mềm kế toán.
- Doanh nghiệp nhận lẫn lộn cả hóa đơn định dạng XML gốc và bản thể hiện PDF (hoặc ảnh chụp hóa đơn) cần tự động phân loại và chuẩn hóa.
- Cần kiểm tra tự động tính hợp lệ của hóa đơn (đúng MST công ty mua, khớp tiền hàng + thuế VAT = tổng thanh toán, không trùng số hóa đơn) trước khi hạch toán.

## 2. Căn cứ pháp lý & Chuẩn nghiệp vụ
- Nghị định 123/2020/NĐ-CP và Thông tư 78/2021/TT-BTC quy định cấu trúc dữ liệu hóa đơn điện tử XML tại Việt Nam.
- Quy định kiểm soát chứng từ kế toán: hóa đơn hợp lệ phải khớp đúng Tên, Mã số thuế, Địa chỉ bên mua và có chữ ký số hợp lệ trên XML.
- Chuẩn đối soát kế toán 3 chiều (3-way matching): Hóa đơn (Invoice) - Đơn đặt hàng (PO) - Phiếu nhập kho/Biên bản nghiệm thu.

## 3. Dữ liệu đầu vào cần thu thập
| Thông tin cần có | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Nguồn nhận hóa đơn đầu vào** | Hộp thư kế toán chuyên dụng (Gmail/IMAP) hoặc thư mục Google Drive/OneDrive chứa file XML/PDF. |
| **Thông tin pháp nhân bên mua** | Tên công ty chuẩn, Mã số thuế (MST) và danh sách biến thể cho phép khi đối chiếu. |
| **Cấu trúc bảng đích (Google Sheets / ERP)** | Danh sách cột cần ghi: Ký hiệu, Số hóa đơn, Ngày lập, MST bán, Tên NCC, Tiền trước thuế, Thuế suất, Tiền thuế, Tổng tiền, Chi tiết dòng hàng. |
| **Quy tắc phân loại chi phí / Tài khoản kế toán** | Bảng ánh xạ từ khóa mặt hàng hoặc MST nhà cung cấp sang mã chi phí / bộ phận chịu phí. |

## 4. Quy trình thực hiện từng bước
### Bước 1: Thu thập tự động và ghép cặp file XML - PDF
  - Lắng nghe email mới có file đính kèm (.zip, .xml, .pdf) hoặc file tải lên thư mục đầu vào; tự động giải nén nếu là file .zip.
  - Gắn định danh file và ghép cặp file XML với file PDF đi cùng nếu cùng tên hoặc cùng số hóa đơn để ưu tiên đọc XML làm nguồn chuẩn.

### Bước 2: Bóc tách dữ liệu chuẩn xác từ XML và dự phòng OCR/LLM cho PDF
  - Với file XML: parse trực tiếp các thẻ chuẩn (KHMSHDon, KHHDon, SHDon, NLap, NBan/MST, NMua/MST, TToan/TgTCThue, TgTThue, TgTTTBSo và danh sách HHDVu).
  - Với file chỉ có PDF (không kèm XML): chạy trích xuất text hoặc Vision OCR/LLM theo JSON Schema cố định và đánh dấu cờ 'Needs_XML_Verify' để kế toán lưu ý.

### Bước 3: Kiểm tra logic toán học, MST bên mua và chống trùng lặp
  - Kiểm tra MST bên mua trên hóa đơn có khớp MST công ty không; nếu sai MST bên mua thì đưa vào hàng đợi cảnh báo ngay.
  - Kiểm tra công thức cộng ngang/dọc và kiểm tra khóa chống trùng (MST_Ban + KHHDon + SHDon) trước khi ghi.

### Bước 4: Ánh xạ mã chi phí và ghi vào Google Sheets / ERP
  - Tra cứu MST nhà cung cấp hoặc tên hàng hóa qua bảng quy tắc để gợi ý mã tài khoản/bộ phận chi phí.
  - Ghi đồng thời 1 dòng tổng hợp vào sheet 'HoaDon_TongHop' và N dòng chi tiết vào sheet 'HoaDon_ChiTiet' (hoặc gọi API tạo chứng từ nháp vào ERP), kèm link file gốc.

### Bước 5: Báo cáo ngoại lệ và lưu trữ chứng từ có cấu trúc
  - Di chuyển file gốc vào thư mục lưu trữ theo cấu trúc Năm/Tháng/MST_NCC để phục vụ quyết toán thuế.
  - Gửi thông báo tổng hợp cuối ngày cho kế toán gồm: số hóa đơn xử lý thành công, hóa đơn bị lệch tiền hoặc sai MST cần kiểm tra tay.

## 5. Công thức & Quy tắc kiểm soát
- Kiểm tra khớp toán học: |(TgTCThue + TgTThue) - TgTTTBSo| <= 10 VND (cho phép sai số làm tròn tối đa 10 đồng).
- Khóa duy nhất chống trùng hóa đơn: Unique_Key = Normalize(MST_Ban) + '_' + Normalize(KHHDon) + '_' + Normalize(SHDon).
- Thứ tự ưu tiên nguồn dữ liệu: XML (độ tin cậy 100%) > PDF Text Layer > PDF Scan/Ảnh OCR (bắt buộc qua bước kiểm tra sai số).

## 6. Lỗi thường gặp & Checklist nghiệm thu
### Lỗi thực tế cần tránh
- [!] Dùng AI/OCR đọc cả file PDF trong khi đã có sẵn file XML đính kèm, vừa tốn chi phí token vừa có nguy cơ đọc nhầm số 0 thành chữ O hoặc lệch dấu chấm/phẩy.
- [!] Không kiểm tra MST bên mua khiến hóa đơn xuất nhầm cho công ty khác hoặc hóa đơn cá nhân vẫn được đẩy vào bảng chi phí.
- [!] Ghi đè hoặc bỏ qua kiểm tra trùng lặp khi nhà cung cấp gửi lại email hóa đơn điều chỉnh hoặc nhắc thanh toán.

### Checklist đầu ra bắt buộc
- [ ] Luồng tự động đọc email/Drive, giải nén zip và phân tách XML/PDF.
- [ ] Bộ parser XML chuẩn Nghị định 123 và JSON Schema trích xuất dự phòng cho PDF.
- [ ] Template Google Sheets 2 lớp (Tổng hợp + Chi tiết) có cột trạng thái kiểm tra MST và sai số.
- [ ] Kịch bản kiểm thử với ít nhất 10 mẫu hóa đơn từ các nhà cung cấp khác nhau (VNPT, Viettel, MISA, Bkav).
