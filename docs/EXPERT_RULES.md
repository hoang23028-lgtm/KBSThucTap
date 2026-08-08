# Bộ luật chuyên gia cho hệ thống gợi ý chuyên ngành CNTT

## 1. Phạm vi

Nguồn luật mặc định nằm ở `src/default_rules.py`; dữ liệu vận hành nằm trên Supabase PostgreSQL khi
có `DATABASE_URL`, hoặc `data/rules/rules.db` trong chế độ local.

Tập mặc định có 17 luật. Database local được commit cùng repository đã hiệu chỉnh thành 7 luật bật và 10 luật tắt. Trạng thái `active` trong hàm `default_rules()` không thay thế kết quả hiệu chỉnh; nếu tạo lại database từ đầu, phải chạy `python scripts/calibrate_rules.py --apply` trước khi vận hành.

Hệ thống hỗ trợ 7 chuyên ngành, 14 môn học, hai hành động `boost` và `exclude`,
và hai phép nối điều kiện `AND`/`OR`.

## 2. Cấu trúc một luật

Mỗi luật phải có:

- `name`: tên duy nhất, theo mẫu `<MÃ_NGÀNH> - <ý nghĩa>`.
- `description`: diễn giải đúng ngưỡng và logic của `conditions`.
- `conditions`: danh sách ít nhất một điều kiện `{course, operator, value}`.
- `logic`: `AND` hoặc `OR`.
- `action_type`: `boost` hoặc `exclude`.
- `target_major`: một giá trị trong `src.config.MAJORS`.
- `weight`: số từ 0 đến 1; luật `exclude` dùng `0`.
- `active`: trạng thái kích hoạt.
- `rule_family`: nhóm các luật mô tả cùng một loại bằng chứng.
- `priority`: luật cạnh tranh dùng độ ưu tiên cao hơn luật tổng quát.

Các trường `validation_support`, `validation_precision`, `validation_lift`, `test_support`,
`test_precision`, `precision_gap`, `quality_score` và `quality_passed` do
`scripts/calibrate_rules.py` quản lý.

Tên môn lấy từ `src.config.COURSES`. Điểm và ngưỡng luôn thuộc
đoạn 0–100. Toán tử hợp lệ: `>=`, `>`, `<=`, `<`, `==`.

## 3. Nguyên tắc thiết kế tri thức

1. Luật phải có căn cứ chuyên môn và được kiểm chứng trên dữ liệu; không suy ra
   quan hệ nhân quả chỉ từ tương quan.
2. Luật một môn chỉ dùng cho tín hiệu rất mạnh. Luật 2–3 môn dùng để mô tả năng
   lực kết hợp đặc trưng của chuyên ngành.
3. Ưu tiên `AND`. Chỉ dùng `OR` khi từng điều kiện riêng lẻ đều đủ mạnh.
4. Trọng số được hiệu chỉnh trong khoảng `0.05–0.20` từ precision đã làm trơn
   và độ tin cậy theo support; không đặt trọng số chỉ theo cảm tính.
5. `exclude` chỉ dành cho điều kiện thiếu năng lực tiên quyết rõ ràng. Vì đây là
   quyết định mạnh, luật phải được hội đồng chuyên môn duyệt và kiểm thử biên.
6. Mọi chuyên ngành phải có độ phủ hợp lý; không tăng số luật chỉ để cân bằng số
   lượng nếu chất lượng bằng chứng thấp.
7. Mô tả phải khớp tuyệt đối với điều kiện thực thi. Khi đổi ngưỡng phải đổi mô
   tả trong cùng thay đổi.
8. Trong cùng một `rule_family`, chỉ luật cụ thể nhất được cộng điểm. Độ cụ thể
   xét `priority`, số điều kiện và độ chặt của ngưỡng. Trọng số hiệu lực là trọng
   số lớn nhất trong các luật cùng family đã khớp.

## 4. Ngữ nghĩa suy diễn hiện tại

- Tầng 1 kiểm tra đủ 14 môn, miền điểm hợp lệ và cảnh báo giá trị ngoài phân bố huấn luyện.
- Tầng 2 đánh giá năng lực bằng Random Forest và các luật đang bật.
- Tầng 3 chỉ cho hệ luật tham gia điểm cuối khi Top-1 của AI và chuyên gia đồng thuận; nếu bằng chứng yếu, hệ thống vẫn trả Top-3 để tham khảo thay vì khẳng định một ngành duy nhất.
- Luật `boost` cộng `weight` vào chuyên ngành đích.
- Luật `exclude` được áp dụng sau toàn bộ luật `boost`, không phụ thuộc thứ tự.
- Điểm chuyên gia được chuẩn hóa khi có bằng chứng; nếu không có luật thì trả
  toàn bộ 0 và abstain.
- Chỉ trộn 40% AI + 60% chuyên gia khi hai tầng đồng thuận; nếu không, giữ kết
  quả AI và dùng luật như thông tin tham khảo.

## 5. Quy trình thêm hoặc sửa luật

1. Đề xuất căn cứ nghiệp vụ, nhóm sinh viên mục tiêu và tác động mong muốn.
2. Thêm/sửa luật mặc định hoặc dùng trang quản trị; không sửa database bằng tay.
3. Chạy `python scripts/calibrate_rules.py` để xem chất lượng mà chưa ghi database.
4. Ghi nhận tối thiểu: số mẫu khớp, precision của ngành đích, độ phủ và các ngành
   cạnh tranh. Không kích hoạt luật khi không có mẫu khớp hoặc mẫu quá ít để kết
   luận mà chưa được chuyên gia duyệt.
5. Kiểm thử điểm ngay dưới, đúng bằng và ngay trên mỗi ngưỡng.
6. So sánh AI-only, expert-only và hybrid trên tập đánh giá trước khi phát hành.
7. Sao lưu bảng `rules` hoặc `rules.db` trước thao tác seed vì seed sẽ thay toàn bộ tập luật.
8. Chạy `python scripts/calibrate_rules.py --apply` sau khi thay điều kiện. Lệnh ghi vào database đang được `DATABASE_URL` trỏ tới, hoặc SQLite local nếu biến này không tồn tại. Trọng số được tính trên validation; test dùng để chặn luật thiếu ổn định trước khi kích hoạt.

Trang quản trị hỗ trợ tìm kiếm, thêm, sửa, xóa và bật/tắt luật. Luật mới hoặc luật
thay đổi điều kiện tự chuyển về trạng thái chờ kiểm định. Phân tích chất lượng và
hiệu chỉnh trọng số được thực hiện bằng script CLI.

## 6. Tiêu chí hoàn thành

- Luật vượt qua `ExpertSystem.validate_rule`.
- Validation và test support đều từ 20 sinh viên.
- Validation và test precision đều từ 60%.
- Validation lift từ 1,5 và chênh lệch precision validation/test không quá 15 điểm phần trăm.
- Luật mới hoặc luật vừa sửa luôn ở trạng thái chờ; chỉ script hiệu chỉnh mới có thể xác nhận chất lượng.
- Giao diện không cho bật luật chưa đạt chuẩn và hệ suy diễn từ chối thao tác bật từ mã nguồn.
- Điều kiện đọc lại từ PostgreSQL/SQLite giống dữ liệu đầu vào, không bị JSON hóa hai lần.
- Luật kích hoạt đúng với `AND`/`OR` và các toán tử biên.
- Không làm giảm chất lượng xếp hạng của hệ lai ngoài ngưỡng đã thống nhất; báo cáo chính dùng NDCG@3, đồng thời theo dõi F1-macro, Top-3, Brier, log loss và ECE.
- Lời giải thích hiển thị đúng luật, ngành, hành động và trọng số.
- Cache luật được vô hiệu hóa sau mọi thao tác thêm, sửa, xóa hoặc bật/tắt.

## 7. Quy ước phát triển liên quan

- `src/config.py` là nguồn chuẩn cho môn học, chuyên ngành và trọng số lai.
- `src/default_rules.py` là nguồn chuẩn cho luật khởi tạo, không phải bản sao của
  trạng thái quản trị hiện tại.
- `src/expert_system.py` chịu trách nhiệm validation và suy diễn.
- `src/rule_utils.py` chịu trách nhiệm tương thích định dạng dữ liệu cũ.
- Mọi thay đổi schema hoặc serialization phải đọc được dữ liệu cũ hoặc có script
  migration rõ ràng.
- Không commit mật khẩu quản trị, lịch sử sinh viên hoặc dữ liệu nhận dạng mới.
- Không huấn luyện model từ trang quản trị hoặc Dashboard; khi cần tái tạo artifact,
  dùng `python scripts/train.py` và đánh giá lại trước khi phát hành.
