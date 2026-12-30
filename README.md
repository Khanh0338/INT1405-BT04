# Bài tập 04: Distributed Leader Election Simulator

## A. Thông tin chung

- **Trường:** Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh
- **Khoa:** Công nghệ Thông tin 2
- **Môn học phần:** INT1405 - Hệ thống Phân tán
- **Mã sinh viên:** N23DCCN097
- **Họ và tên:** Dương Quốc Khánh
- **Email trường:** n23dccn097@student.ptithcm.edu.vn

## B. Mô tả bài tập

Bài tập cuối **bài giảng 4** (nhóm bài tính điểm giữa kỳ).

**Ngôn ngữ / công nghệ yêu cầu:** Python, Java, or Go (Multi-threaded Sockets)

**Yêu cầu:** 5 socket processes (P1..P5) implementing Bully or Ring election with coordinator crash injection (P5 terminated).

**Sản phẩm cần nộp:** Executable simulator code, console election trace log, 2-page architectural design report.

**Tiêu chí chấm:**

- Election Protocol Logic (40%): Correct Bully Algorithm or Ring Election message state machine.
- Automated Failure Detection (30%): Timeout detection upon coordinator P5 crash and automatic re-election of P4.
- Execution Trace Output (20%): Clear console trace showing ELECTION, OK, and COORDINATOR messages.
- Design Report (10%): 2-page architectural design report covering message complexity and edge cases.

Thiết kế và giải thích chi tiết: [BAO_CAO.md](BAO_CAO.md)

## Cài đặt và chạy

Cần Python 3.10 trở lên.

Không cần cài thư viện ngoài.

```bash
python main.py
```

Chương trình không cần dữ liệu đầu vào; dữ liệu mẫu được tạo sẵn trong mã. Kết quả mẫu: [output.log](output.log).

## Ảnh chụp màn hình

![Kết quả ](images/ket-qua.png)
