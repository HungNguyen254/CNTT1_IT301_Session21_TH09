"""Gợi ý combo hai dịch vụ dùng hết voucher trên iVIVU: vét cạn để đối chiếu, bảng băm để chạy thật."""


def clean_prices(services):
    """Có sẵn. Trả list giá theo đúng thứ tự của services (mỗi phần tử là bộ (tên, giá))."""
    return [price for name, price in services]


def find_combo_brute(prices, voucher):
    """Vét cạn: trả (i, j) đầu tiên với i < j, hai giá đều lớn hơn 0 và tổng bằng voucher; không có thì None."""
    n = len(prices)
    for i in range(n):
        first_price = prices[i]
        if first_price <= 0:
            continue
        for j in range(i + 1, n):
            second_price = prices[j]
            if second_price > 0 and first_price + second_price == voucher:
                return (i, j)
    return None


def find_combo_hash(prices, voucher):
    """Duyệt một lượt với từ điển: trả (i, j) với i < j, hai giá đều lớn hơn 0 và tổng bằng voucher; không có thì None."""
    seen_prices = {}
    for j, price in enumerate(prices):
        # Skip services with missing or invalid price (0 or negative).
        if price <= 0:
            continue
        needed = voucher - price
        # Lookup before insert: the partner must be at an earlier position (i < j).
        if needed in seen_prices:
            return (seen_prices[needed], j)
        # Keep the first position of each price, never overwrite it.
        if price not in seen_prices:
            seen_prices[price] = j
    return None


def suggest(services, voucher):
    """Dòng gợi ý cho một voucher: "Voucher 730: Spa + Tour nửa ngày (480 + 250)" hoặc "Voucher 960: chưa có combo phù hợp"."""
    prices = clean_prices(services)
    pair = find_combo_hash(prices, voucher)
    if pair is None:
        return f"Voucher {voucher}: chưa có combo phù hợp"
    first_index, second_index = pair
    first_name, first_price = services[first_index]
    second_name, second_price = services[second_index]
    return f"Voucher {voucher}: {first_name} + {second_name} ({first_price} + {second_price})"


def suggest_all(services, vouchers):
    """List dòng gợi ý cho từng voucher, thêm một dòng tổng "Có combo: <a>/<b> voucher"."""
    prices = clean_prices(services)
    lines = []
    matched_count = 0
    for voucher in vouchers:
        pair = find_combo_hash(prices, voucher)
        if pair is None:
            lines.append(f"Voucher {voucher}: chưa có combo phù hợp")
        else:
            matched_count += 1
            first_index, second_index = pair
            first_name, first_price = services[first_index]
            second_name, second_price = services[second_index]
            lines.append(f"Voucher {voucher}: {first_name} + {second_name} ({first_price} + {second_price})")
    lines.append(f"Có combo: {matched_count}/{len(vouchers)} voucher")
    return lines


if __name__ == "__main__":
    services = [("Đưa đón sân bay", 150), ("Bữa tối", 320), ("Spa", 480), ("Thuê xe máy", 0),
                ("Tour nửa ngày", 250), ("Bữa tối trên du thuyền", 600), ("Massage chân", 410), ("Tour đêm", 250)]
    for line in suggest_all(services, [730, 500, 960, 150, 1080]):
        print(line)
    print(suggest_all([], [500]))
