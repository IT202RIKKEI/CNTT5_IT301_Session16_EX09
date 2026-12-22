"""Bảng xếp hạng shop theo điểm đánh giá trên Lazada."""


def normalize(code):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ hoa."""
    return code.strip().upper()


def is_valid_code(code):
    """Có sẵn. Mã shop hợp lệ: SL và đúng 3 chữ số, ví dụ SL101."""
    return len(code) == 5 and code[:2] == "SL" and code[2:].isdigit()


def _is_valid_rating(rating):
    """Điểm hợp lệ là số thực/nguyên (không phải bool) trong đoạn [0, 5]."""
    return isinstance(rating, (int, float)) and not isinstance(rating, bool) and 0 <= rating <= 5


def _comes_before(item_a, item_b):
    """Trả về True nếu shop A đứng trước shop B: điểm cao hơn, bằng điểm thì mã nhỏ hơn."""
    code_a, rating_a = item_a
    code_b, rating_b = item_b
    return rating_a > rating_b or (rating_a == rating_b and code_a < code_b)


class SellerRanking:
    def __init__(self):
        # _board luôn được giữ đúng thứ tự xếp hạng: điểm giảm dần, bằng điểm thì mã tăng dần.
        self._board = []
        # _ratings ánh xạ mã -> điểm để kiểm tra tồn tại / trùng lặp trong O(1).
        self._ratings = {}

    def _find_index(self, code):
        """Tìm chỉ số hiện tại của shop trong _board."""
        for idx, (shop_code, _) in enumerate(self._board):
            if shop_code == code:
                return idx
        return -1

    def add(self, code, rating):
        """Thêm shop mới với điểm rating (0 đến 5); trả về thông báo."""
        norm_code = normalize(code)
        if not is_valid_code(norm_code):
            return f"Mã không hợp lệ: {norm_code}"
        if norm_code in self._ratings:
            return f"Shop đã có: {norm_code}"
        if not _is_valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"

        new_item = (norm_code, rating)
        # Chèn đúng vị trí (kiểu Insertion Sort) để giữ _board luôn có thứ tự.
        self._board.append(new_item)
        pos = len(self._board) - 1
        while pos > 0 and _comes_before(self._board[pos], self._board[pos - 1]):
            self._board[pos], self._board[pos - 1] = self._board[pos - 1], self._board[pos]
            pos -= 1

        self._ratings[norm_code] = rating
        return f"Đã thêm {norm_code}: {rating} sao"

    def update(self, code, rating):
        """Đổi điểm của shop đã có, giữ bảng đúng thứ tự; trả về thông báo."""
        norm_code = normalize(code)
        if norm_code not in self._ratings:
            return f"Không có shop {norm_code}"
        if not _is_valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"

        old_rating = self._ratings[norm_code]
        pos = self._find_index(norm_code)
        self._board[pos] = (norm_code, rating)
        self._ratings[norm_code] = rating

        # Điểm tăng (hoặc ưu tiên hơn phần tử trước) -> dịch sang trái.
        while pos > 0 and _comes_before(self._board[pos], self._board[pos - 1]):
            self._board[pos], self._board[pos - 1] = self._board[pos - 1], self._board[pos]
            pos -= 1
        # Điểm giảm (hoặc kém ưu tiên hơn phần tử sau) -> dịch sang phải.
        while pos < len(self._board) - 1 and _comes_before(self._board[pos + 1], self._board[pos]):
            self._board[pos], self._board[pos + 1] = self._board[pos + 1], self._board[pos]
            pos += 1

        return f"Đã cập nhật {norm_code}: {old_rating} -> {rating} sao"

    def top(self, k):
        """List k dòng đầu bảng dạng "1. SL103 4.9 sao"; k <= 0 trả về []."""
        if k <= 0:
            return []
        limit = min(k, len(self._board))
        return [
            f"{i + 1}. {code} {rating} sao"
            for i, (code, rating) in enumerate(self._board[:limit])
        ]

    def rank_of(self, code):
        """Thông báo hạng của shop dạng "SL103 đứng thứ 2/4"."""
        norm_code = normalize(code)
        if norm_code not in self._ratings:
            return f"Không có shop {norm_code}"
        pos = self._find_index(norm_code)
        return f"{norm_code} đứng thứ {pos + 1}/{len(self._board)}"


if __name__ == "__main__":
    ranking = SellerRanking()
    for code, rating in (("SL101", 4.6), ("SL102", 4.9), (" sl103 ", 4.6), ("SL1A4", 4.0),
                         ("SL104", 5.3), ("SL101", 3.0), ("SL105", 3.8)):
        print(ranking.add(code, rating))
    print("\n".join(ranking.top(3)))
    print(ranking.update("SL105", 4.95))
    print(ranking.update("SL999", 4.0))
    print(ranking.rank_of("sl103"), "|", ranking.rank_of("SL105"))
    print(ranking.top(0), len(ranking.top(10)))