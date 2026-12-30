# Lab 4: Báo cáo thiết kế - Bầu cử leader bằng thuật toán Bully

## 1. Yêu cầu
5 tiến trình P1..P5 liên lạc qua socket, P5 là coordinator. Kết thúc P5, các tiến trình còn lại phải tự phát
hiện bằng timeout và bầu P4. Chạy bằng `python main.py`; log ở `output.log`.

## 2. Giả thiết hệ thống
- Mỗi tiến trình có ID duy nhất và biết ID, cổng của tất cả tiến trình khác.
- Lỗi kiểu dừng (crash-stop): tiến trình hỏng thì ngừng trả lời, không gửi dữ liệu sai.
- Liên lạc gần đồng bộ: tiến trình còn sống trả lời trong thời hạn. Nhờ đó timeout mới kết luận được là đã chết.

## 3. Kiến trúc
    P1 (:9401)  P2 (:9402)  P3 (:9403)  P4 (:9404)  P5 (:9405, leader)
         \__________\__________|__________/__________/
                   TCP, mỗi thông điệp một kết nối, một dòng JSON
Mỗi tiến trình là một tiến trình hệ điều hành riêng, gồm:
- **TCP server đa luồng**: nhận và trả lời thông điệp.
- **Luồng monitor**: định kỳ PING leader.
- **Luồng bầu cử**: cờ `electing` (có khoá) bảo đảm mỗi tiến trình chỉ chạy một cuộc bầu cử tại một thời điểm.

Khác với slide ghi "kill thread": ở đây kill cả tiến trình, gần với lỗi thật hơn.

## 4. Giao thức
| Thông điệp | Phản hồi | Ý nghĩa |
|---|---|---|
| PING | PONG | Kiểm tra leader còn sống |
| ELECTION | OK | "Tôi còn sống và ID cao hơn, để tôi lo" |
| COORDINATOR | ACK | Công bố leader mới |

Khi tiến trình Pi bầu cử:
1. Gửi ELECTION cho mọi Pj có j > i.
2. Không ai trả OK: Pi là leader, phát COORDINATOR cho tất cả.
3. Có OK: chờ COORDINATOR. Quá hạn thì bầu lại.

Pi nhận ELECTION thì trả OK và tự mở cuộc bầu cử (nếu chưa mở). Tiến trình vừa khởi động lại cũng mở bầu cử,
nên P5 giành lại quyền ("bully").

## 5. Phát hiện lỗi
P2 ping mỗi 0,3 giây, các tiến trình khác mỗi 1,2 giây, để P2 thường phát hiện trước như log mẫu. Kết nối bị
từ chối hoặc không có PONG trong 0,3 giây được coi là leader đã chết. Đánh đổi: timeout ngắn phát hiện nhanh
nhưng dễ nghi oan khi mạng chậm; timeout dài thì hệ thống không có leader lâu hơn.

## 6. Diễn biến khi giết P5
1. P2 phát hiện, gửi ELECTION cho P3, P4, P5.
2. P3, P4 trả OK; P3 gửi tiếp cho P4, P5; P4 gửi cho P5.
3. P4 không nhận được trả lời từ P5, tự nhận làm leader và phát COORDINATOR cho P1, P2, P3.
4. Khởi động lại P5: P5 không thấy ai cao hơn, phát COORDINATOR và trở lại làm leader.

## 7. Độ phức tạp
Trường hợp tốt nhất, tiến trình cao thứ hai phát hiện: N-2 thông điệp COORDINATOR cộng một ELECTION.
Trường hợp xấu nhất, tiến trình thấp nhất phát hiện: O(N^2) thông điệp. Ring cần cỡ 2N thông điệp nhưng
phải chờ đi hết vòng; Bully hội tụ nhanh khi các ID cao còn sống.

## 8. Giới hạn
- Phân vùng mạng có thể tạo hai leader (split-brain). Muốn tránh cần bầu theo đa số (Raft, Paxos).
- Không đánh số nhiệm kỳ nên COORDINATOR cũ đến trễ có thể bị chấp nhận.
- Danh sách thành viên cố định.
