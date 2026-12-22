# Phân tích và thiết kế: bảng xếp hạng shop

## 1. Input / Output

| Phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add` | `code: str`, `rating: int \| float` | `"Đã thêm <MÃ>: <rating> sao"` | • Mã sai dạng: `"Mã không hợp lệ: <MÃ>"`<br>• Trùng mã (sau chuẩn hóa): `"Shop đã có: <MÃ>"`<br>• Điểm ngoài `[0, 5]`: `"Điểm không hợp lệ: <rating>"` |
| `update` | `code: str`, `rating: int \| float` | `"Đã cập nhật <MÃ>: <cũ> -> <mới> sao"` | • Chưa có shop: `"Không có shop <MÃ>"`<br>• Điểm ngoài `[0, 5]`: `"Điểm không hợp lệ: <rating>"` |
| `top` | `k: int` | List tối đa `k` chuỗi dạng `"1. <MÃ> <rating> sao"` | • `k <= 0` hoặc bảng rỗng: `[]`<br>• `k > len(_board)`: trả về toàn bộ shop hiện có |
| `rank_of` | `code: str` | `"<MÃ> đứng thứ <hạng>/<tổng>"` | • Chưa có shop: `"Không có shop <MÃ>"` |

## 2. Thiết kế dữ liệu và hàm so sánh

- **Cấu trúc lưu trữ trong `SellerRanking`:**
  - `self._board: list[tuple[str, float]]` lưu các cặp `(code, rating)` luôn được duy trì đúng thứ tự xếp hạng để `top(k)` chỉ cần cắt `k` phần tử đầu.
  - `self._ratings: dict[str, float]` ánh xạ `code -> rating` để kiểm tra trùng mã/tồn tại trong `O(1)` và lấy nhanh điểm cũ khi cập nhật.
- **Hàm so sánh `_comes_before(item_a, item_b)`:**
  - `rating_a > rating_b` → shop A đứng trước (điểm cao hơn).
  - `rating_a == rating_b and code_a < code_b` → shop A đứng trước (cùng điểm thì mã nhỏ hơn theo thứ tự từ điển).

## 3. Giải thuật update từng bước và lưu đồ

1. Chuẩn hóa `norm_code = normalize(code)`.
2. Nếu `norm_code not in self._ratings`: trả về `"Không có shop <norm_code>"`.
3. Nếu không hợp lệ `0 <= rating <= 5`: trả về `"Điểm không hợp lệ: <rating>"`.
4. Lưu `old_rating = self._ratings[norm_code]`.
5. Tìm vị trí hiện tại `pos` của `norm_code` trong `self._board`.
6. Gán điểm mới vào `self._board[pos]` và `self._ratings[norm_code]`.
7. Nếu phần tử mới ưu tiên hơn phần tử đứng trước (`pos > 0` và `_comes_before(_board[pos], _board[pos - 1])`), hoán đổi dịch sang trái cho tới khi đúng vị trí.
8. Ngược lại, nếu phần tử đứng sau ưu tiên hơn phần tử mới (`pos < n - 1` và `_comes_before(_board[pos + 1], _board[pos])`), hoán đổi dịch sang phải cho tới khi đúng vị trí.
9. Trả về `"Đã cập nhật <norm_code>: <old_rating> -> <rating> sao"`.

```text
[Bắt đầu update(code, rating)]
       │
       ▼
  norm_code = normalize(code)
       │
       ▼
  Có trong _ratings? ──Không──▶ Trả "Không có shop <norm_code>"
       │ Có
       ▼
  Điểm thuộc [0, 5]? ──Không──▶ Trả "Điểm không hợp lệ: <rating>"
       │ Có
       ▼
  Tìm pos; cập nhật điểm mới ở _board[pos] và _ratings
       │
       ▼
  Dịch trái nếu đứng trước _board[pos - 1]
  hoặc dịch phải nếu đứng sau _board[pos + 1]
       │
       ▼
  Trả "Đã cập nhật <norm_code>: <old> -> <new> sao"