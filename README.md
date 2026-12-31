# BÀI TẬP 03 – LOGICAL CLOCK SIMULATOR

## 1. Thông tin chung

| Mục | Thông tin |
|---|---|
| Trường | Học viện Công nghệ Bưu chính Viễn thông – Phân viện Thành phố Hồ Chí Minh |
| Khoa | Công nghệ Thông tin 2 |
| Học phần | INT1405 – Hệ thống Phân tán |
| Họ và tên | Đinh Thiên Hiệu |
| Mã sinh viên | N23DCCN020 |
| Email trường | n23dccn020@student.ptithcm.edu.vn |

## 2. Mô tả bài tập

### Đề bài gốc từ bảng bài tập

> Lecture 03 – Time and Synchronization
>
> Lab Assignment Title: Logical Clock Simulator
>
> Language / Stack: Python 3, Java, or Go (Threads + Queues)
>
> Architecture & Core Technical Task:
> 3 concurrent thread processes (P0, P1, P2) communicating via thread-safe queues with Lamport & Vector clocks.
>
> Key Deliverables:
> Executable source code, event execution log showing Lamport/Vector updates & conflicts.

### Yêu cầu từ slide

> Programming Lab – Logical Clock Simulator
>
> Implementation Requirements:
> - Specification: Thread architecture diagram showing 3 worker threads with input/output queue pipes and internal clock state registers.
> - Thread synchronization MUST use message-passing queues rather than shared global memory variables to reflect distributed systems constraints.

### Diễn giải và mục tiêu

Ba luồng P0, P1 và P2 mô phỏng ba tiến trình logic. Mỗi luồng giữ hai đồng hồ riêng và chỉ biết hoạt động của luồng khác qua thông điệp đã nhận. Người dùng tạo từng sự kiện hoặc chạy bốn kịch bản để đối chiếu log với sơ đồ không gian – thời gian.

Mục tiêu là kiểm tra cách hai loại đồng hồ cập nhật khi gửi và nhận, nhận biết quan hệ nhân quả bắc cầu và tìm trường hợp hai sự kiện có Lamport khác nhau nhưng vẫn đồng thời.

## 3. Cơ sở lý thuyết

Đồng hồ vật lý trên các máy có thể lệch nhau và tốc độ chạy có thể khác nhau. Một dấu thời gian vật lý sớm hơn chưa chứng minh sự kiện đó ảnh hưởng đến sự kiện khác. Đồng hồ logic gắn nhãn cho sự kiện dựa trên thứ tự cục bộ và thông tin trao đổi.

- **Local Event** xảy ra trong một tiến trình, không trao đổi thông điệp.
- **Send Event** cập nhật đồng hồ rồi đính kèm timestamp vào thông điệp.
- **Receive Event** lấy một thông điệp khỏi hàng đợi, kết hợp timestamp nhận được với trạng thái cục bộ.
- **Message Passing** chuyển thông tin qua hàng đợi. Việc đưa thông điệp vào hàng đợi và việc lấy nó ra là hai sự kiện riêng.

### Công thức cập nhật

Tại tiến trình Pi, gọi Li là Lamport Clock và Vi là Vector Clock theo thứ tự [P0, P1, P2]. Ban đầu Li = 0 và Vi = [0, 0, 0]. Thông điệp mang Lm và Vm.

| Sự kiện | Lamport Clock | Vector Clock |
|---|---|---|
| Local | `Li ← Li + 1` | `Vi[i] ← Vi[i] + 1`, giữ nguyên các phần tử khác |
| Send | `Li ← Li + 1` | Tăng `Vi[i]` một đơn vị. Gửi bản chụp cả hai đồng hồ sau cập nhật |
| Receive | `Li ← max(Li, Lm) + 1` | Với mọi k, đặt `Vi[k] ← max(Vi[k], Vm[k])`. Sau đó tăng `Vi[i]` đúng một lần |

Truy vấn trạng thái, lệnh điều khiển, phản hồi hoàn thành và lần nhận khi Queue rỗng đều không làm đồng hồ tăng.

### Happened-Before và Concurrent Events

Quan hệ `A → B` được hình thành từ thứ tự trong cùng tiến trình, cạnh gửi đến nhận của cùng một thông điệp và tính bắc cầu. Hai sự kiện đồng thời nếu không tồn tại đường nhân quả theo cả hai hướng.

Đặt `VA ≤ VB` khi `VA[k] ≤ VB[k]` với mọi k. Chương trình xét riêng bốn trường hợp.

- `A → B` khi `VA ≤ VB` và tồn tại k thỏa `VA[k] < VB[k]`.
- `B → A` khi `VB ≤ VA` và tồn tại k thỏa `VB[k] < VA[k]`.
- `A || B` khi có thành phần của VA nhỏ hơn VB và thành phần khác lớn hơn VB. Cả hai chiều so sánh ≤ đều sai.
- `VA = VB` khi mọi thành phần bằng nhau. Ví dụ, so sánh E1 với chính E1 cho kết quả bằng nhau.

| Tiêu chí | Lamport Clock | Vector Clock |
|---|---|---|
| Dữ liệu mỗi timestamp | Một số nguyên | Ba số nguyên trong bài này |
| Khi nhận | Lấy max hai số rồi tăng | Lấy max từng cặp phần tử rồi tăng phần tử của bên nhận |
| Suy ra nhân quả | A → B kéo theo L(A) < L(B), chiều ngược lại có thể sai | Trong mô hình này, A → B khi và chỉ khi VA nhỏ hơn VB theo thứ tự thành phần |
| Phát hiện đồng thời | Hai giá trị khác nhau không đủ để kết luận | Hai vector không so sánh được cho biết hai sự kiện đồng thời |
| Chi phí cập nhật khi nhận với n tiến trình | O(1) | O(n) |

Dòng `CONFLICT DETECTED` đánh dấu hai sự kiện không có thứ tự nhân quả. Muốn kết luận có xung đột dữ liệu còn phải biết chúng truy cập tài nguyên nào và thực hiện thao tác gì.

## 4. Thiết kế kiến trúc hệ thống

### Ba worker và các hàng đợi

```mermaid
flowchart TB
    C["Main thread · Menu và Simulator"]
    C --> Q0["Commands 0"]
    C --> Q1["Commands 1"]
    C --> Q2["Commands 2"]
    Q0 --> P0["Worker P0 · L0 và V0"]
    Q1 --> P1["Worker P1 · L1 và V1"]
    Q2 --> P2["Worker P2 · L2 và V2"]
    P0 -->|Send| I1["Inbox 1"]
    P0 -->|Send| I2["Inbox 2"]
    P1 -->|Send| I0["Inbox 0"]
    P1 -->|Send| I2
    P2 -->|Send| I0
    P2 -->|Send| I1
    I0 -->|Receive| P0
    I1 -->|Receive| P1
    I2 -->|Receive| P2
    P0 --> R["Results Queue"]
    P1 --> R
    P2 --> R
    R -->|State hoặc Event| C
    C --> H["Ghi log, lịch sử và cặp đồng thời"]
    H --> D["Matplotlib · Space-Time Diagram"]
```

| Thành phần | Trách nhiệm |
|---|---|
| `Simulator` ở luồng chính | Tạo worker, cấp mã, gửi lệnh và chờ phản hồi. Không giữ quyền cập nhật đồng hồ của worker. |
| Ba Commands Queue | Mỗi luồng lấy lệnh từ hàng đợi riêng, gồm LOCAL, SEND, RECV, STATE và STOP. |
| Ba worker | Mỗi hàm `worker` tạo biến `clock` cục bộ. Chỉ worker đó gán timestamp mới cho biến này. |
| Ba Inbox | Mỗi Inbox là một `queue.Queue` FIFO. Worker gửi ghi vào Inbox đích, chỉ bên nhận lấy thông điệp ra. |
| Results Queue | Chuyển Event, State hoặc phản hồi rỗng về luồng chính. Event vừa xác nhận hoàn thành vừa cung cấp dữ liệu ghi log. |
| Nhật ký và Matplotlib | Luồng chính lưu lịch sử, in kết quả theo thứ tự nhận và giao lịch sử cho hàm vẽ. |

### Một lần gửi và nhận M1

```mermaid
sequenceDiagram
    participant C as Simulator
    participant A as Commands 0
    participant P as P0
    participant I as Inbox 1
    participant B as Commands 1
    participant Q as P1
    participant R as Results Queue
    C->>A: SEND M1 đến P1
    A->>P: Lấy lệnh E2
    P->>P: Tăng L0 và V0 tại vị trí 0
    P->>I: Đưa M1 cùng timestamp vào FIFO
    P->>R: Event E2
    R-->>C: Ghi log E2
    C->>B: RECV
    B->>Q: Lấy lệnh E3
    I->>Q: Lấy M1
    Q->>Q: Lấy max, merge vector và tăng tại P1
    Q->>R: Event E3
    R-->>C: Ghi log E3 và kiểm tra đồng thời
```

Ba worker cùng tồn tại và chờ lệnh độc lập. Với kịch bản có thứ tự, bộ điều khiển chỉ gửi bước kế tiếp sau khi nhận Event của bước trước. Khi xem trạng thái, nó gửi cả ba truy vấn rồi thu ba phản hồi và sắp theo PID. Giao tiếp điều khiển nằm ngoài đồ thị nhân quả của hệ được mô phỏng. Chỉ thứ tự nội bộ và thông điệp nghiệp vụ tạo ra các cạnh nhân quả.

## 5. Thiết kế và triển khai thuật toán

### Dữ liệu và vòng đời worker

- `Timestamp` chứa `lamport` và `vector` dạng tuple ba số nguyên. `tick` tính trên bản sao cục bộ rồi trả một Timestamp mới.
- `Message` chứa `mid`, `sender`, `receiver`, `stamp` và `content`. `Event` chứa `eid`, `pid`, `kind`, `stamp` và `message` nếu có. Các bản ghi dùng `dataclass(frozen=True)`. Send và Receive tham chiếu cùng thông điệp bất biến.
- `State` trả về PID, timestamp, bản chụp FIFO và mã luồng. `Inbox.snapshot` giữ khóa nội bộ của Queue trong lúc sao chép, không đảo thứ tự thư.
- `get_nowait` trả về ngay hoặc phát sinh `Empty`. Khi rỗng, worker trả `None` trước khi gọi `tick`. Mã sự kiện kế tiếp vẫn được giữ lại.
- Khi reset, bộ điều khiển gửi STOP và `join` cả ba worker trước khi thay Queue, xóa lịch sử, danh sách cặp, đặt lại bộ đếm và tạo worker mới. Khi thoát chỉ thực hiện phần dừng.

### Kiểm tra hai vector

Hàm `compare` xét từng cặp phần tử và ghi nhận có phần tử nhỏ hơn, lớn hơn hay cả hai. Khi nhận Event mới, `Simulator.execute` chỉ duyệt các sự kiện đã ghi của PID khác. Nếu nhận kết quả `||`, chương trình lưu cặp cũ–mới và in mã, PID, vector của hai bên. Sau đó mới thêm Event vào lịch sử nên không có cặp đảo chiều. Với m sự kiện, cách quét này có thể cần O(m²) lần so sánh.

### Tính từng bước theo slide

| Event | Process | Type | Lamport | Vector Clock |
|---|---|---|---:|---|
| E1 | P0 | Local | 1 | [1, 0, 0] |
| E2 | P0 | Send M1 đến P1 | 2 | [2, 0, 0] |
| E3 | P1 | Receive M1 từ P0 | 3 | [2, 1, 0] |
| E4 | P2 | Local | 1 | [0, 0, 1] |

1. E1 tăng L0 và V0[0] từ 0 lên 1.
2. E2 tăng cả hai lên 2. M1 mang Lm = 2 và Vm = [2, 0, 0].
3. E3 đặt L1 = max(0, 2) + 1 = 3. Merge [0, 0, 0] với [2, 0, 0] được [2, 0, 0]. Tăng V1[1] được [2, 1, 0].
4. E4 là sự kiện đầu tiên của P2. P2 chưa nhận thông điệp nên chỉ tăng L2 và V2[2] lên 1.

## 6. Công nghệ sử dụng

| Công nghệ | Vai trò |
|---|---|
| Python 3.11 trên Windows | Môi trường chạy thử chương trình Terminal, hỗ trợ Python 3.10 trở lên |
| `threading.Thread`, `get_ident` | Tạo ba luồng và xác minh danh tính luồng |
| `queue.Queue`, `Empty` | Lệnh, thông điệp FIFO, phản hồi và xử lý nhận rỗng |
| `dataclasses`, tuple | Biểu diễn các bản ghi bất biến |
| `sys`, `pathlib` | Nhập xuất UTF-8 và đường dẫn ảnh |
| Matplotlib | Vẽ lịch sử, xem cửa sổ và xuất PNG |
| `unittest`, `unittest.mock` | Kiểm thử thuật toán và quan sát ba worker khi chạy đồng thời |

## 7. Cấu trúc thư mục

```text
INT1405-Lab03/
├── main.py                  # Menu, nhập lệnh, xem bảng và so sánh
├── logical_clock.py         # Timestamp, tick và compare
├── process.py               # Worker, Inbox, Message, Event và State
├── simulator.py             # Điều phối, ghi log và phát hiện đồng thời
├── scenarios.py             # Bốn chuỗi lệnh, không gán timestamp
├── diagram.py               # Vẽ sơ đồ từ lịch sử
├── screenshots/             # 10 ảnh console và 4 sơ đồ PNG
├── tests/
│   └── test_simulator.py    # TC01 đến TC22
├── requirements.txt         # Phụ thuộc Matplotlib
├── start.bat                # Khởi chạy trên Windows
├── README.md                # Báo cáo thực hành
└── .gitignore               # Bỏ qua môi trường ảo và cache
```

## 8. Hướng dẫn cài đặt

Cài Python 3.10 trở lên trên Windows, gồm pip, venv và hỗ trợ Tcl/Tk để xem sơ đồ trong cửa sổ khi dùng TkAgg. Mở Command Prompt trong thư mục `INT1405-Lab03`. Nếu cài thủ công, chạy lần lượt

```bat
py -3 -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

Nếu không có lệnh `py`, thay `py -3` bằng `python`. Trong PowerShell, kích hoạt bằng `.\.venv\Scripts\Activate.ps1` hoặc gọi trực tiếp `.\.venv\Scripts\python.exe`. File requirements cài Matplotlib cùng các phụ thuộc. Sau lần cài đầu, chương trình hoạt động ngoại tuyến.

## 9. Hướng dẫn chạy chương trình

**Tự động.** Nhấp đúp `start.bat`. Tập lệnh kiểm tra Python, tạo môi trường ảo nếu cần, cài Matplotlib nếu thiếu rồi mở menu.

**Thủ công.** Trong Terminal đã kích hoạt môi trường ảo, chạy `python main.py`.

| Phím | Cách sử dụng |
|---|---|
| 1 | Chọn kịch bản 1–4. Mỗi lần chạy bắt đầu lại từ ba đồng hồ bằng 0 và thay lịch sử hiện có. |
| 2 | Chế độ thủ công. Chọn 1 để tạo Local, 2 để chọn người gửi, người nhận và nội dung, 3 để nhận thư kế tiếp, 4 xem trạng thái, 5 xem thư đang chờ, 0 quay lại. PID nhập dạng P0, P1, P2 hoặc 0, 1, 2. |
| 3 và 4 | Xem ba đồng hồ cùng số thư chờ hoặc xem toàn bộ lịch sử theo Event ID. |
| 5 | Nhập hai mã, ví dụ E3 và E4 sau kịch bản 1. |
| 6 | Liệt kê các cặp đồng thời đã phát hiện. |
| 7 | Chọn 1 để lưu PNG hoặc 2 để lưu và mở cửa sổ Matplotlib. Đóng cửa sổ để trở lại menu. |
| 8 | Dừng worker cũ, khởi tạo lại cả hệ thống. |
| 0 | Thoát và chờ ba worker kết thúc. |

Để tái hiện hình 6 và 7, nhấn 8 rồi 2, tạo Local ở P0, gửi từ P0 đến P1, xem hàng đợi rồi mới chọn Receive ở P1. Để lưu từng sơ đồ tự động, thực hiện 1 → số kịch bản → 7 → 1 trước khi chọn kịch bản khác. Mỗi kịch bản có tên PNG riêng trong `screenshots/`. Sau khi thêm sự kiện thủ công, sơ đồ lưu thành `space-time-manual.png`. Lưu lại cùng tên sẽ cập nhật ảnh.

Chạy kiểm thử từ thư mục dự án

```bat
python -m unittest discover -s tests -v
```

## 10. Kết quả thực nghiệm

Các ảnh Terminal được chụp từ console Windows khi chạy chương trình với lựa chọn nhập qua đầu vào chuẩn. Bốn PNG sơ đồ được xuất từ lịch sử thực thi. Trục ngang biểu diễn thứ tự quan sát từ trái sang phải. Hai điểm ở các hàng khác nhau cần được đối chiếu bằng vector hoặc đường nhân quả. Đường nối chỉ xuất hiện khi lịch sử có đủ Send và Receive cùng Message ID.

### Hình 1. Menu chính

![Menu chính](screenshots/01-main-menu.png)

Menu cho phép chuyển giữa kịch bản tự động, nhập lệnh và xem lại kết quả.

### Hình 2. Trạng thái ban đầu

![Trạng thái ba worker](screenshots/02-initial-state.png)

P0, P1 và P2 đều có L = 0, V = [0, 0, 0] và không có thông điệp chờ.

### Các thao tác trên Terminal

**Hình 3. Kịch bản mẫu**

![Kịch bản mẫu](screenshots/03-lecture-scenario.png)

Bốn sự kiện và ba cặp đồng thời xuất hiện cùng bảng trạng thái cuối.

**Hình 4. Cập nhật Lamport và Vector**

![Cập nhật Lamport và Vector](screenshots/04-lamport-vector.png)

Hai lần nhận tại P2 cho kết quả L = 2 rồi L = 3. P2 giữ cả hai nguồn thông tin.

**Hình 5. Các sự kiện đồng thời**

![Các sự kiện đồng thời](screenshots/05-concurrent-events.png)

Mục 6 liệt kê ba cặp của kịch bản 3 với PID và vector ở cả hai đầu.

**Hình 6. Thực hiện thủ công**

![Thực hiện thủ công](screenshots/06-manual-simulation.png)

P0 tạo Local và Send. Chỉ khi người dùng yêu cầu nhận, P1 mới tạo E3 và hiển thị nội dung M1.

**Hình 7. M1 đang chờ**

![M1 đang chờ](screenshots/07-message-queue.png)

Ảnh ghi lại thời điểm trước lần nhận ở hình 6. M1 vẫn mang L = 2 và [2, 0, 0].

**Hình 8. Lịch sử sự kiện**

![Lịch sử sự kiện](screenshots/08-event-history.png)

Cùng mã M1 xuất hiện ở hai dòng E2 và E3, tương ứng hai bước gửi và nhận.

**Hình 9. So sánh E3 và E4**

![So sánh E3 và E4](screenshots/09-event-comparison.png)

Trong kịch bản 1, phần tử thứ ba của hai vector cho thấy P1 chưa biết sự kiện tại P2. Hai vector không so sánh được.

### Kịch bản 1. Mẫu bài giảng

**Mục tiêu.** Đối chiếu kết quả với slide và tìm tất cả các cặp đồng thời với E4.

| Event | Process | Thao tác | Lamport | Vector Clock |
|---|---|---|---:|---|
| E1 | P0 | LOCAL EVENT | 1 | [1, 0, 0] |
| E2 | P0 | SEND M1 to P1 | 2 | [2, 0, 0] |
| E3 | P1 | RECV M1 from P0 | 3 | [2, 1, 0] |
| E4 | P2 | LOCAL EVENT | 1 | [0, 0, 1] |

**Log thực thi**

```text
KỊCH BẢN 1 | Mẫu bài giảng
[E1][P0] LOCAL EVENT      | Lamport: 1 | Vector: [1, 0, 0]
[E2][P0] SEND M1 to P1    | Lamport: 2 | Vector: [2, 0, 0]
[E3][P1] RECV M1 from P0  | Lamport: 3 | Vector: [2, 1, 0]
[E4][P2] LOCAL EVENT      | Lamport: 1 | Vector: [0, 0, 1]
[CONFLICT DETECTED] E1 (P0) || E4 (P2)    [1, 0, 0] || [0, 0, 1]
[CONFLICT DETECTED] E2 (P0) || E4 (P2)    [2, 0, 0] || [0, 0, 1]
[CONFLICT DETECTED] E3 (P1) || E4 (P2)    [2, 1, 0] || [0, 0, 1]
Tổng: 4 sự kiện, 3 cặp đồng thời.
```

**Hình 10. Space-Time Diagram – Mẫu bài giảng**

![Mẫu bài giảng](screenshots/10-space-time-lecture.png)

E1 → E2 → E3. Với E3 và E4, thành phần P0 của [2, 1, 0] lớn hơn của [0, 0, 1], nhưng thành phần P2 lại nhỏ hơn. Do đó `E3 || E4` dù L(E3) = 3 và L(E4) = 1. E1 và E2 cũng chưa truyền thông tin cho P2 nên cả hai đều đồng thời với E4. Tổng cộng có ba cặp, mỗi cặp chỉ được ghi một lần.

### Kịch bản 2. Nhân quả bắc cầu

**Mục tiêu.** Kiểm tra liệu P2 có biết hoạt động của P0 khi chỉ nhận thư từ P1.

| Event | Process | Thao tác | Lamport | Vector Clock |
|---|---|---|---:|---|
| E1 | P0 | LOCAL EVENT | 1 | [1, 0, 0] |
| E2 | P0 | SEND M1 to P1 | 2 | [2, 0, 0] |
| E3 | P1 | RECV M1 from P0 | 3 | [2, 1, 0] |
| E4 | P1 | SEND M2 to P2 | 4 | [2, 2, 0] |
| E5 | P2 | RECV M2 from P1 | 5 | [2, 2, 1] |

**Log thực thi**

```text
KỊCH BẢN 2 | Nhân quả bắc cầu
[E1][P0] LOCAL EVENT      | Lamport: 1 | Vector: [1, 0, 0]
[E2][P0] SEND M1 to P1    | Lamport: 2 | Vector: [2, 0, 0]
[E3][P1] RECV M1 from P0  | Lamport: 3 | Vector: [2, 1, 0]
[E4][P1] SEND M2 to P2    | Lamport: 4 | Vector: [2, 2, 0]
[E5][P2] RECV M2 from P1  | Lamport: 5 | Vector: [2, 2, 1]
Tổng: 5 sự kiện, 0 cặp đồng thời.
```

**Hình 11. Space-Time Diagram – Nhân quả bắc cầu**

![Nhân quả bắc cầu](screenshots/11-space-time-causality.png)

E1 → E2 → E3 → E4 → E5. Vector cuối của P2 là [2, 2, 1], gồm hai sự kiện của P0 được P1 chuyển tiếp. Không có cặp đồng thời. P0 dừng ở L = 2, P1 ở L = 4 và P2 ở L = 5.

### Kịch bản 3. Các sự kiện đồng thời

**Mục tiêu.** Xác định quan hệ giữa ba sự kiện cục bộ không trao đổi thông điệp.

| Event | Process | Thao tác | Lamport | Vector Clock |
|---|---|---|---:|---|
| E1 | P0 | LOCAL EVENT | 1 | [1, 0, 0] |
| E2 | P1 | LOCAL EVENT | 1 | [0, 1, 0] |
| E3 | P2 | LOCAL EVENT | 1 | [0, 0, 1] |

**Log thực thi**

```text
KỊCH BẢN 3 | Các sự kiện đồng thời
[E1][P0] LOCAL EVENT      | Lamport: 1 | Vector: [1, 0, 0]
[E2][P1] LOCAL EVENT      | Lamport: 1 | Vector: [0, 1, 0]
[CONFLICT DETECTED] E1 (P0) || E2 (P1)    [1, 0, 0] || [0, 1, 0]
[E3][P2] LOCAL EVENT      | Lamport: 1 | Vector: [0, 0, 1]
[CONFLICT DETECTED] E1 (P0) || E3 (P2)    [1, 0, 0] || [0, 0, 1]
[CONFLICT DETECTED] E2 (P1) || E3 (P2)    [0, 1, 0] || [0, 0, 1]
Tổng: 3 sự kiện, 3 cặp đồng thời.
```

**Hình 12. Space-Time Diagram – Các sự kiện đồng thời**

![Các sự kiện đồng thời](screenshots/12-space-time-concurrency.png)

Ba vector đơn vị không so sánh được từng đôi một. Thứ tự in E1, E2, E3 không tạo quan hệ nhân quả giữa các luồng. Có đúng ba cặp đồng thời.

### Kịch bản 4. Vector Clock Merge

**Mục tiêu.** Kiểm tra P2 có giữ thông tin từ P0 khi nhận thêm thông điệp của P1.

| Event | Process | Thao tác | Lamport | Vector Clock |
|---|---|---|---:|---|
| E1 | P0 | SEND M1 to P2 | 1 | [1, 0, 0] |
| E2 | P1 | LOCAL EVENT | 1 | [0, 1, 0] |
| E3 | P1 | SEND M2 to P2 | 2 | [0, 2, 0] |
| E4 | P2 | RECV M1 from P0 | 2 | [1, 0, 1] |
| E5 | P2 | RECV M2 from P1 | 3 | [1, 2, 2] |

**Log thực thi**

```text
KỊCH BẢN 4 | Vector Clock Merge
[E1][P0] SEND M1 to P2    | Lamport: 1 | Vector: [1, 0, 0]
[E2][P1] LOCAL EVENT      | Lamport: 1 | Vector: [0, 1, 0]
[CONFLICT DETECTED] E1 (P0) || E2 (P1)    [1, 0, 0] || [0, 1, 0]
[E3][P1] SEND M2 to P2    | Lamport: 2 | Vector: [0, 2, 0]
[CONFLICT DETECTED] E1 (P0) || E3 (P1)    [1, 0, 0] || [0, 2, 0]
[E4][P2] RECV M1 from P0  | Lamport: 2 | Vector: [1, 0, 1]
[CONFLICT DETECTED] E2 (P1) || E4 (P2)    [0, 1, 0] || [1, 0, 1]
[CONFLICT DETECTED] E3 (P1) || E4 (P2)    [0, 2, 0] || [1, 0, 1]
[E5][P2] RECV M2 from P1  | Lamport: 3 | Vector: [1, 2, 2]
Tổng: 5 sự kiện, 4 cặp đồng thời.
```

**Hình 13. Space-Time Diagram – Vector Clock Merge**

![Vector Clock Merge](screenshots/13-space-time-merge.png)

Sau M1, P2 có [1, 0, 1]. M2 mang [0, 2, 0]. Lấy max từng thành phần cho [1, 2, 1], rồi tăng phần tử P2 thành [1, 2, 2]. L2 = max(2, 2) + 1 = 3. E5 đã biết cả hai nguồn, còn E4 chưa nhận M2 nên E3 và E4 vẫn đồng thời.

## 11. Kiểm thử và xử lý ngoại lệ

**Hình 14. Kết quả unittest**

![Kết quả 22 kiểm thử](screenshots/14-test-results.png)

Trong lần chạy được chụp, 22 kiểm thử hoàn tất sau 0,102 giây với kết quả OK. Các kiểm thử tích hợp khởi tạo worker thật. TC22 dùng hai Queue kiểm thử, ghi nhận từng worker tại điểm vào `tick` và chỉ cho phép tiếp tục sau khi cả ba đã đến.

| Mã | Nội dung | Mong đợi | Thực tế | Trạng thái |
|---|---|---|---|---|
| TC01 | Khởi tạo | Ba trạng thái 0, FIFO rỗng | Cả ba bằng 0, chưa có Event | Đạt |
| TC02 | Local từng PID | Tăng đúng thành phần | L = 1, ba vector đơn vị | Đạt |
| TC03 | Send P1 sang P2 | Chỉ P1 tăng | L = 1, [0,1,0], P2 có một thư | Đạt |
| TC04 | Bên gửi lớn hơn | max(0,2)+1 | L = 3, [2,1,0] | Đạt |
| TC05 | Bên nhận lớn hơn | max(3,1)+1 | L = 4, [1,4,0] | Đạt |
| TC06 | Merge [0,2,1] và [3,1,2] tại P1 | [3,3,2] | L = 6, [3,3,2] | Đạt |
| TC07 | Vector nhỏ hơn | A → B | A → B | Đạt |
| TC08 | Vector lớn hơn | B → A | B → A | Đạt |
| TC09 | Hai chiều đều có phần tử lớn hơn | Đồng thời | Đồng thời | Đạt |
| TC10 | Hai vector trùng | Bằng nhau | Dấu = | Đạt |
| TC11 | Mẫu bài giảng | Ba cặp có E4 | E1, E2, E3 đều đồng thời với E4, ba dòng log | Đạt |
| TC12 | Nhân quả bắc cầu | Mọi cặp có thứ tự | E1 → E5 và không có cặp đồng thời | Đạt |
| TC13 | Ba sự kiện độc lập | Đúng ba cặp | E1–E2, E1–E3, E2–E3 | Đạt |
| TC14 | Nhận từ Queue rỗng | Trạng thái không đổi | Không có Event, Local kế tiếp là E1 | Đạt |
| TC15 | P0 tăng sau gửi | M1 giữ timestamp cũ | M1 vẫn là L = 1, [1,0,0] | Đạt |
| TC16 | Ba thư chờ | FIFO | Nhận M1, M2, M3 đúng thứ tự | Đạt |
| TC17 | Reset | Dừng worker cũ và xóa dữ liệu | Đồng hồ 0, danh sách rỗng, bắt đầu lại E1 và M1 | Đạt |
| TC18 | Thoát khi còn thư | Join hết worker | Không còn worker hoạt động | Đạt |
| TC19 | Sơ đồ rỗng, hai thư đã nhận, một thư chờ | Chặn lịch sử rỗng, chỉ nối hai thư đã nhận | 6 điểm, M1 nối E1–E4, M2 nối E3–E5, không vẽ M3, hai đường cắt nhau có vị trí nhãn riêng khi thử thêm | Đạt |
| TC20 | Lamport khác nhau | Vẫn có thể đồng thời | E3 và E4 đồng thời dù 3 khác 1 | Đạt |
| TC21 | Bốn kịch bản | Khớp 17 timestamp dự kiến | Khớp cả 17, kịch bản 4 có bốn cặp | Đạt |
| TC22 | Ba worker cùng vào tick | Ba luồng và ba đồng hồ khác nhau | Ba mã luồng, ba đối tượng riêng, ba vector đơn vị | Đạt |

Kiểm tra thêm trên Terminal với menu sai, PID ngoài phạm vi, gửi cho chính mình, nội dung trống, nhận khi rỗng và vẽ trước khi có sự kiện. Chương trình báo lỗi hoặc nhắc người dùng, cả ba đồng hồ vẫn bằng 0. Việc xuất PNG và mở cửa sổ Matplotlib được thử riêng ngoài bộ unittest.

## 12. Kết luận

Trong kịch bản mẫu, M1 đưa Lamport của P1 từ 0 lên 3 sau khi nhận timestamp 2. Quy tắc max rồi tăng giữ đúng thứ tự gửi trước nhận. Tuy nhiên, E4 có Lamport nhỏ hơn E3 mà hai sự kiện vẫn đồng thời. Vector Clock cho thấy nguyên nhân vì P2 chưa trao đổi thông điệp với P0 hoặc P1.

Kịch bản bắc cầu cho thấy thông tin của P0 đến được P2 qua P1. Kịch bản Merge cho thấy P2 giữ được cả hai nguồn nhờ lấy max theo từng thành phần. Hàng đợi FIFO tách thời điểm gửi khỏi thời điểm nhận, còn timestamp bất biến giữ nguyên thông tin của thư đang chờ.

Ba luồng chạy trên cùng máy và dùng chung môi trường Python. Bộ điều khiển chủ động sắp thứ tự các bước để dễ lặp lại thí nghiệm. Mô hình chưa tái hiện mất gói, lỗi máy, độ trễ mạng hoặc sự khác biệt giữa các đồng hồ vật lý trên nhiều máy.
