# Phân tích và thiết kế: gợi ý combo dùng hết voucher

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `find_combo_brute(prices, voucher)` | `prices`: `list[int]` giá dịch vụ theo **thứ tự hiển thị** (không xếp lại); `voucher`: `int` giá trị voucher | `(i, j)` đầu tiên với `0 <= i < j < len(prices)`, `prices[i] > 0`, `prices[j] > 0`, `prices[i] + prices[j] == voucher` | Bẫy 1: `[480], 960` → `None` (không ghép chính nó); `[250, 250], 500` → `(0, 1)`. Bẫy 2: `PRICES, 150` → `None` (bỏ qua giá `0`/âm). Bẫy 3: `prices=[]` → `None`. Bẫy 4: có thể trả cặp khác `find_combo_hash` nhưng vẫn hợp lệ. Bẫy 5: không chạy với `n = 100.000` (quá chậm) |
| `find_combo_hash(prices, voucher)` | `prices`: `list[int]` không xếp lại; `voucher`: `int` | `(i, j)` với `i < j`, hai giá `> 0`, tổng bằng `voucher`; khi trùng giá thì dùng **vị trí đầu tiên** của giá đó | Bẫy 1: `[480], 960` → `None`; `[250, 250], 500` → `(0, 1)`. Bẫy 2: `PRICES, 150` → `None`; `[0, 0], 0` → `None`; `[-50, 300, 250], 250` → `None`. Bẫy 3: `prices=[]` → `None`. Bẫy 4: `None` **đúng khi** brute `None`. Bẫy 5: chạy 1 lượt `O(n)` |
| `suggest(services, voucher)` | `services`: `list[tuple[str, int]]` gồm `(tên, giá)` theo thứ tự hiển thị; `voucher`: `int` | `"Voucher <v>: <tên_i> + <tên_j> (<giá_i> + <giá_j>)"`, `i < j` (tên theo vị trí nhỏ trước), lấy cặp từ `find_combo_hash` | Không có combo hoặc `services=[]`: `"Voucher <v>: chưa có combo phù hợp"` |
| `suggest_all(services, vouchers)` | `services`: `list[tuple[str, int]]`; `vouchers`: `list[int]` theo thứ tự cần hiển thị | `list[str]`: một dòng cho mỗi voucher theo đúng thứ tự, cuối cùng là `"Có combo: <số voucher có combo>/<tổng số voucher> voucher"` | `services=[]`, `vouchers=[500]` → `["Voucher 500: chưa có combo phù hợp", "Có combo: 0/1 voucher"]`; `vouchers=[]` → `["Có combo: 0/0 voucher"]` |

Hàm `clean_prices(services)` có sẵn trả `list[int]` giá theo đúng thứ tự `services`, không sắp xếp. Trong `suggest_all` chỉ gọi `clean_prices` **một lần** cho toàn bộ danh sách voucher để không lặp lại công việc `O(n)` khi có 30 voucher.

**Bẫy 3 — Rỗng:** `suggest_all([], [500])` chỉ có dòng tổng `0/1`; `suggest_all(SERVICES, [])` chỉ có `Có combo: 0/0 voucher`.
**Bẫy 4 — Hai hàm cùng kết luận:** trên mọi dữ liệu `(find_combo_hash(...) is None) == (find_combo_brute(...) is None)`; khi có cặp thì cả hai đều hợp lệ (`i < j`, hai giá `> 0`, tổng đúng voucher), có thể là hai cặp khác nhau.

## 2. Quy trình bốn bước của Lesson 01

**(1) Lời giải vét cạn (`find_combo_brute`)**
Duyệt `i` từ `0` đến `n-1`, bỏ qua `prices[i] <= 0`; với mỗi `i` duyệt `j` từ `i+1` đến `n-1`, nếu `prices[j] > 0` và `prices[i] + prices[j] == voucher` thì trả `(i, j)` đầu tiên. Đúng vì xét đủ mọi cặp `i < j` theo thứ tự hai vòng lặp; bộ nhớ phụ `O(1)`.

**(2) Phần việc lặp thừa của vét cạn**
Với mỗi vị trí `j` (vai trò "dịch vụ thứ hai"), vét cạn lại quét từ đầu mảng để tìm một `i < j` sao cho `prices[i] == voucher - prices[j]`. Mỗi giá đã gặp bị tra cứu lặp lại nhiều lần ở các `j` sau; tổng cộng `n(n-1)/2` phép cộng. Ta không cần quét lại mảng: chỉ cần nhớ **giá đã gặp → vị trí đầu tiên của giá đó**, rồi mỗi `j` tra một lần `voucher - prices[j]` trong `O(1)`.

**(3) Kỹ thuật được chọn và lý do không chọn hai con trỏ**
Chọn **bảng băm duyệt một lượt** (Lesson 03): `seen_prices` ánh xạ `giá → vị trí đầu tiên`, **tra trước ghi sau** trong một vòng `for` duy nhất.

Không chọn hai con trỏ (`lo = 0, hi = n-1`) vì:
- Danh sách dịch vụ theo **thứ tự hiển thị/quảng bá do khách sạn tự chọn, không được xếp lại**, nên không tăng dần theo giá; bất biến "tổng nhỏ thì tăng `lo`, tổng lớn thì giảm `hi`" của hai con trỏ **sai** trên dữ liệu chưa xếp. Ví dụ `[100, 500, 200, 400]` với voucher 600: hai con trỏ xét `100 + 400 = 500 < 600` → bỏ `100`, rồi `500 + 400 = 900 > 600` → bỏ `400`, rồi `500 + 200 = 700 > 600` → bỏ `200` và trả `None`, dù tồn tại hai cặp đúng `(0, 1) = 100 + 500` và `(2, 3) = 200 + 400`.
- Muốn dùng hai con trỏ phải xếp một bản sao `(giá, vị trí gốc)` tốn `O(n log n)` thời gian + `O(n)` bộ nhớ cho **mỗi voucher**, rồi phải ánh xạ ngược về vị trí gốc; với 100.000 dịch vụ và 30 voucher điều này vượt xa ngân sách 2 giây, trong khi bảng băm chỉ `O(n)` mỗi voucher và giữ nguyên vị trí gốc.
- Bảng băm cũng xử lý tự nhiên bẫy "hai dịch vụ cùng giá" nhờ lưu **vị trí đầu tiên** và tra trước ghi sau (nên `i < j` luôn đúng, không ghép một dịch vụ với chính nó).

**(4) Cách đối chiếu**
Giữ `find_combo_brute` làm bản chuẩn để kiểm thử chéo: sinh 400 bộ dữ liệu ngẫu nhiên (có cả `0`, giá âm, giá trùng, voucher `0`),assert `(brute is None) == (hash is None)` và với mọi cặp hash trả về thì kiểm tra `0 <= i < j < len(prices)`, `prices[i] > 0`, `prices[j] > 0`, `prices[i] + prices[j] == voucher`. Thêm kiểm tra kịch bản mẫu in đúng 7 dòng và đo thời gian `suggest_all` trên 100.000 dịch vụ × 30 voucher.

## 3. Giải thuật `find_combo_hash` từng bước và lưu đồ

- **B1.** `seen_prices = {}` (từ điển `giá → vị trí đầu tiên`).
- **B2.** Duyệt `j, price` theo `enumerate(prices)`, **một lượt duy nhất**, không đổi thứ tự `prices`.
- **B3.** *Bỏ qua dịch vụ chưa có giá:* nếu `price <= 0` thì `continue` (cả `0` và âm đều không được vào combo, cũng không được ghi vào từ điển).
- **B4.** *Tra trước:* `needed = voucher - price`; nếu `needed in seen_prices` → trả `(seen_prices[needed], j)`. Vì chỉ tra trong các vị trí đã duyệt trước đó nên `i < j` luôn đúng, một dịch vụ không thể ghép với chính nó.
- **B5.** *Ghi sau:* nếu `price not in seen_prices` thì `seen_prices[price] = j`; nếu giá đã có thì **không ghi đè**, giữ vị trí đầu tiên.
- **B6.** Hết vòng mà chưa trả → `None`.

```mermaid
flowchart TD
    A[B1: seen_prices = {}, j = 0] --> B{j < len(prices)?}
    B -- Không --> G[B6: trả None]
    B -- Có --> C[B3: price = prices[j]<br/>price &lt;= 0?]
    C -- Có (bỏ qua chưa có giá) --> E
    C -- Không --> D[B4: needed = voucher - price<br/>needed in seen_prices?]
    D -- Có --> H[trả (seen_prices[needed], j)]
    D -- Không --> F[B5: price chưa có trong seen_prices?<br/>ghi seen_prices[price] = j, không ghi đè]
    F --> E[j = j + 1]
    E --> B
```

Lưu đồ dạng mũi tên: `B1 → [j < n?] → (price <= 0? → bỏ qua) → (needed ∈ seen_prices? → trả (i, j)) → (giữ vị trí đầu tiên của price) → j+1 → lặp; hết vòng → None`.

## 4. Chạy tay voucher 730 và 500

Kịch bản: `PRICES = [150, 320, 480, 0, 250, 600, 410, 250]`. `seen_prices` ghi **sau** khi tra ở mỗi `j`.

**Voucher 730** (kết quả hash `(2, 4)` = `Spa + Tour nửa ngày`; brute `(1, 6)` = `Bữa tối + Massage chân`):

| j | Giá | need = 730 − Giá | `seen_prices` **trước khi tra** | Kết quả |
|---:|---:|---:|---|---|
| 0 | 150 | 580 | `{}` | Không có 580 → ghi `150: 0` |
| 1 | 320 | 410 | `{150: 0}` | Không có 410 → ghi `320: 1` |
| 2 | 480 | 250 | `{150: 0, 320: 1}` | Không có 250 → ghi `480: 2` |
| 3 | 0 | — | `{150: 0, 320: 1, 480: 2}` | `price <= 0`: bỏ qua, không ghi |
| 4 | 250 | 480 | `{150: 0, 320: 1, 480: 2}` | **Có 480: 2** → trả `(2, 4)` |

**Voucher 500** (kết quả hash `(4, 7)` = `Tour nửa ngày + Tour đêm`; brute cũng `(4, 7)`):

| j | Giá | need = 500 − Giá | `seen_prices` **trước khi tra** | Kết quả |
|---:|---:|---:|---|---|
| 0 | 150 | 350 | `{}` | Không có 350 → ghi `150: 0` |
| 1 | 320 | 180 | `{150: 0}` | Không có 180 → ghi `320: 1` |
| 2 | 480 | 20 | `{150: 0, 320: 1}` | Không có 20 → ghi `480: 2` |
| 3 | 0 | — | `{150: 0, 320: 1, 480: 2}` | `price <= 0`: bỏ qua |
| 4 | 250 | 250 | `{150: 0, 320: 1, 480: 2}` | Chưa có 250 (tra trước!) → ghi `250: 4` |
| 5 | 600 | −100 | `{150: 0, 320: 1, 480: 2, 250: 4}` | Không có −100 → ghi `600: 5` |
| 6 | 410 | 90 | `{..., 600: 5}` | Không có 90 → ghi `410: 6` |
| 7 | 250 | 250 | `{150: 0, 320: 1, 480: 2, 250: 4, 600: 5, 410: 6}` | **Có 250: 4** (vị trí đầu tiên) → trả `(4, 7)` |

Nhận xét: nếu ghi trước tra, voucher 960 với `[480]` hoặc `[480, 480]` đã có thể tự ghép `(0, 0)`; nhờ **tra trước ghi sau** nên không bao giờ ghép dịch vụ với chính nó.

## 5. Bộ dữ liệu thử

Ký hiệu `PRICES = [150, 320, 480, 0, 250, 600, 410, 250]`, `SERVICES` tương ứng trong README.

| # | Đầu vào (phủ bẫy) | Mong đợi (tính tay) | `find_combo_brute` | `find_combo_hash` |
|---|---|---|---|---|
| 1 | `PRICES`, `730` (kịch bản, nhiều combo) | Có combo; brute `(1, 6)` (320+410), hash `(2, 4)` (480+250) | `(1, 6)` | `(2, 4)` → `Voucher 730: Spa + Tour nửa ngày (480 + 250)` |
| 2 | `[480]`, `960` (Bẫy 1: ghép chính nó) | `None`, `suggest` → `Voucher 960: chưa có combo phù hợp` | `None` | `None` |
| 3 | `[250, 250]`, `500`; `[250, 100, 250, 250]`, `500` (Bẫy 1: hai dịch vụ cùng giá, giữ vị trí đầu) | `(0, 1)`; `(0, 2)` | `(0, 1)`; `(0, 2)` | `(0, 1)`; `(0, 2)` |
| 4 | `PRICES`, `150`; `[0, 0]`, `0`; `[-50, 300, 250]`, `250` (Bẫy 2: giá 0/âm bị bỏ qua) | `None` cả ba | `None`, `None`, `None` | `None`, `None`, `None` |
| 5 | `services=[]`, `vouchers=[500]`; `services=SERVICES`, `vouchers=[]` (Bẫy 3: rỗng) | `["Voucher 500: chưa có combo phù hợp", "Có combo: 0/1 voucher"]`; `["Có combo: 0/0 voucher"]` | `None` với `prices=[]` | `None` với `prices=[]` |
| 6 | `[320, 480, 250, 410]`, `730` (Bẫy 4: nhiều cặp, hai hàm cùng kết luận nhưng khác cặp) | Đều có combo, đều hợp lệ; brute `(0, 3)`, hash `(1, 2)` | `(0, 3)` | `(1, 2)` |
| 7 | `PRICES`, `500` và `1080` (kịch bản) | `(4, 7)`; `(2, 5)` | `(4, 7)`; `(2, 5)` | `(4, 7)`; `(2, 5)` |
| 8 | 100.000 dịch vụ `(DVk, k+1)`, 30 voucher `10**9 × 29 + [199999]` (Bẫy 5) | Dòng áp cuối `Voucher 199999: DV99998 + DV99999 (99999 + 100000)`, dòng cuối `Có combo: 1/30 voucher`, < 2 giây | Không chạy (≈ 5×10⁹ cặp/voucher) | `suggest_all` xong trong ≈ 0,87 giây (đo trên Python 3.14.11) |

Chạy `python combo_voucher.py` in đúng 7 dòng của kịch bản trong README; `python -m pytest -q test_combo_voucher.py` xanh cả 6 test.

## 6. Độ phức tạp

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `find_combo_brute` | `O(n²)` (mỗi voucher xét tối đa `n(n-1)/2` cặp) | `O(1)` |
| `find_combo_hash` | `O(n)` trung bình (một vòng, mỗi bước 1 tra + tối đa 1 ghi `O(1)`) | `O(n)` cho `seen_prices` (tối đa số giá dương khác nhau) |
| `suggest` | `O(n)` (gọi `clean_prices` + `find_combo_hash`) | `O(n)` |
| `suggest_all` với `V` voucher | `O(n + V·n)` vì `clean_prices` chỉ gọi một lần | `O(n + V)` (từ điển `O(n)` + danh sách `V + 1` dòng) |

**Ước lượng số cặp vét cạn với `n = 100.000`:**
- Một voucher: `n(n-1)/2 = 100.000 × 99.999 / 2 = 4.999.950.000 ≈ 5×10⁹` cặp.
- 30 voucher: `30 × 4.999.950.000 = 149.998.500.000 ≈ 1,5×10¹¹` cặp → không thể xong trong 2 giây.
- Bảng băm: `30 × 100.000 = 3.000.000` lượt tra/ghi → ≈ 0,87 giây trên máy đo, đúng yêu cầu `< 2 giây`.
