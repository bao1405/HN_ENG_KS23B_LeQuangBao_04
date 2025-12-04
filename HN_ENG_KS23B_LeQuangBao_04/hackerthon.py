import json
import csv
import os
import sys
from typing import List, Dict, Any, Optional
import matplotlib.pyplot as plt

DATA_JSON = "data.json"
DATA_CSV = "data.csv"
PRICE_PER_UNIT = 3000

# Hàm load dữ liệu khi chạy chương trình
def load_data(filename: str = DATA_JSON) -> List[Dict[str, Any]]:
    if not os.path.exists(filename):
        return []
    try:
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            else:
                print("File data không đúng định dạng (không phải list). Bỏ qua nội dung và tạo mới.")
                return []
    except (json.JSONDecodeError, IOError) as e:
        print(f"Lỗi khi đọc file {filename}: {e}")
        return []

# Lưu dữ liệu vào file Json
def save_data(data: List[Dict[str, Any]], filename: str = DATA_JSON) -> None:
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except IOError as e:
        print(f"Lỗi khi lưu file {filename}: {e}")

# lữu dữ liệu vào file csv
def save_to_csv(data: List[Dict[str, Any]], filename: str = DATA_CSV) -> None:
    try:
        with open(filename, "w", newline='', encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["ma_cong_to","ten_chu_ho","so_cu","so_moi","tieu_thu","thanh_tien","muc_ap_dung"])
            for item in data:
                writer.writerow([
                    item.get("ma_cong_to",""),
                    item.get("ten_chu_ho",""),
                    item.get("so_cu",""),
                    item.get("so_moi",""),
                    item.get("tieu_thu",""),
                    item.get("thanh_tien",""),
                    item.get("muc_ap_dung","")
                ])
        print(f"Đã lưu danh sách vào {filename}")
    except IOError as e:
        print(f"Lỗi khi ghi CSV: {e}")

#Hàm kiểm tra mức tiêu thụ
def calculate_fields(record: Dict[str, Any]) -> None:
    """Tính tieu_thu, thanh_tien, muc cho record (in-place)."""
    try:
        so_cu = int(record.get("so_cu", 0))
        so_moi = int(record.get("so_moi", 0))
    except (TypeError, ValueError):
        raise ValueError("Số cũ hoặc số mới không hợp lệ (phải là số nguyên).")

    if so_moi < so_cu:
        raise ValueError("Số mới phải lớn hơn hoặc bằng số cũ.")

    tieu_thu = so_moi - so_cu
    thanh_tien = tieu_thu * PRICE_PER_UNIT

    if tieu_thu < 100:
        muc = "Mức 1"
    elif tieu_thu < 200:
        muc = "Mức 2"
    else:
        muc = "Mức 3 (Cao)"

    record["so_cu"] = so_cu
    record["so_moi"] = so_moi
    record["tieu_thu"] = tieu_thu
    record["thanh_tien"] = thanh_tien
    record["muc_ap_dung"] = muc

#danh sách 
def pretty_print_list(data: List[Dict[str, Any]]) -> None:
    if not data:
        print("Danh sách rỗng.")
        return
    print("+===========================================================================================================+")
    header = f"{'| STT':>3}| {'Mã công tơ':<12} | {'Tên chủ hộ':<25} | {'Số cũ':>7} | {'Số mới':>7} | {'Tiêu thụ':>8} | {'Thành tiền':>12} | {'Mức áp dung |':<12}"
    print(header)
    print("-" * len(header))
    for idx, item in enumerate(data, start=1):
        print(f"|{idx:>3} | {item.get('ma_cong_to',''):<12} | {item.get('ten_chu_ho',''):<25} | "
              f"{item.get('so_cu',0):>7} | {item.get('so_moi',0):>7} | "
              f"{item.get('tieu_thu',0):>8} | {item.get('thanh_tien',0):>12} | {item.get('muc_ap_dung',''):<12}|")
    print("+===========================================================================================================+")
    print(f"\nTổng: {len(data)} hóa đơn.")
# Hàm tìm mã Công tơ 
def find_by_ma(data: List[Dict[str, Any]], ma: str) -> Optional[Dict[str, Any]]:
    for item in data:
        if item.get("ma_cong_to", "") == ma:
            return item
    return None

# hàm nhập k được để trống
def input_nonempty(prompt: str) -> str:
    while True:
        s = input(prompt).strip()
        if s:
            return s
        print("Không được để trống.")

# Hiện thị danh sách
def show_list(data: List[Dict[str, Any]]) -> None:
    print("\n=== DANH SÁCH HÓA ĐƠN ===")
    pretty_print_list(data)

# Thêm mới hóa đơn
def add_record(data: List[Dict[str, Any]]) -> None:
    print("\n=== THÊM CHỈ SỐ ĐIỆN ===")
    ma = input_nonempty("Nhập mã công tơ: ")
    if find_by_ma(data, ma):
        print("Mã công tơ đã tồn tại. Hủy thao tác thêm.")
        return
    ten = input_nonempty("Nhập tên chủ hộ: ")
    try:
        so_cu = int(input_nonempty("Nhập số cũ (số nguyên): "))
        so_moi = int(input_nonempty("Nhập số mới (số nguyên, >= số cũ): "))
    except ValueError:
        print("Số nhập không hợp lệ (phải là số nguyên). Hủy.")
        return

    record = {
        "ma_cong_to": ma,
        "ten_chu_ho": ten,
        "so_cu": so_cu,
        "so_moi": so_moi
    }
    try:
        calculate_fields(record)
    except ValueError as e:
        print(f"Lỗi: {e}")
        return

    data.append(record)
    print("Thêm thành công.")
    pretty_print_list([record])

# Cập nhật dữ liệu hóa đơn
def update_record(data: List[Dict[str, Any]]) -> None:
    print("\n=== CẬP NHẬT CHỈ SỐ ===")
    ma = input_nonempty("Nhập mã công tơ cần cập nhật: ")
    rec = find_by_ma(data, ma)
    if not rec:
        print("Không tìm thấy mã công tơ.")
        return
    print("Bản ghi hiện tại:")
    pretty_print_list([rec])
    try:
        so_moi = int(input_nonempty("Nhập số mới (số nguyên, >= số cũ): "))
    except ValueError:
        print("Số mới không hợp lệ.")
        return

    rec["so_moi"] = so_moi
    try:
        calculate_fields(rec)
    except ValueError as e:
        print(f"Lỗi: {e}")
        return
    print("Cập nhật thành công.")
    pretty_print_list([rec])

#  Xóa Hóa đơn
def delete_record(data: List[Dict[str, Any]]) -> None:
    print("\n=== XÓA HÓA ĐƠN ===")
    ma = input_nonempty("Nhập mã công tơ cần xóa: ")
    rec = find_by_ma(data, ma)
    if not rec:
        print("Không tìm thấy mã công tơ.")
        return
    print("Bản ghi tìm thấy:")
    pretty_print_list([rec])
    confirm = input("Bạn có chắc muốn xóa? (y/N): ").strip().lower()
    if confirm == "y":
        data.remove(rec)
        print("Đã xóa.")
    else:
        print("Hủy xóa.")

# Tìm kiếm hóa đơn
def search_records(data: List[Dict[str, Any]]) -> None:
    print("\n=== TÌM KIẾM HÓA ĐƠN ===")
    print("1. Tìm theo mã công tơ (chính xác)")
    print("2. Tìm theo tên chủ hộ (gần đúng, không phân biệt hoa thường)")
    choice = input("Chọn (1/2): ").strip()
    if choice == "1":
        ma = input_nonempty("Nhập mã công tơ: ")
        rec = find_by_ma(data, ma)
        if rec:
            pretty_print_list([rec])
        else:
            print("Không tìm thấy.")
    elif choice == "2":
        q = input_nonempty("Nhập từ (tên, phần tên): ").lower()
        results = [r for r in data if q in r.get("ten_chu_ho", "").lower()]
        if results:
            pretty_print_list(results)
        else:
            print("Không tìm thấy kết quả.")
    else:
        print("Lựa chọn không hợp lệ.")

# Sắp xếp danh sách hóa đơn
def sort_records(data: List[Dict[str, Any]]) -> None:
    print("\n=== SẮP XẾP DANH SÁCH ===")
    print("1. Theo tiêu thụ giảm dần")
    print("2. Theo tên chủ hộ A-Z")
    choice = input("Chọn (1/2): ").strip()
    if choice == "1":
        data.sort(key=lambda x: x.get("tieu_thu", 0), reverse=True)
        print("Đã sắp xếp theo tiêu thụ giảm dần.")
    elif choice == "2":
        data.sort(key=lambda x: x.get("ten_chu_ho","").lower())
        print("Đã sắp xếp theo tên A-Z.")
    else:
        print("Lựa chọn không hợp lệ.")

# Thông kê mức tiêu thụ
def statistics(data: List[Dict[str, Any]]) -> Dict[str, int]:
    print("\n=== THỐNG KÊ TIÊU THỤ ===")
    muc1 = sum(1 for r in data if r.get("muc_ap_dung","") == "Mức 1")
    muc2 = sum(1 for r in data if r.get("muc_ap_dung","") == "Mức 2")
    muc3 = sum(1 for r in data if r.get("muc_ap_dung","") == "Mức 3 (Cao)")
    total = len(data)
    print(f"Tổng hộ: {total}")
    print(f"Mức 1: {muc1}")
    print(f"Mức 2: {muc2}")
    print(f"Mức 3 (Cao): {muc3}")
    return {"Mức 1": muc1, "Mức 2": muc2, "Mức 3 (Cao)": muc3}

# vẽ Biểu đồ
def plot_pie(data: List[Dict[str, Any]]) -> None:
    stats = statistics(data)
    labels = []
    sizes = []
    for k, v in stats.items():
        labels.append(f"{k} ({v})")
        sizes.append(v)
    if sum(sizes) == 0:
        print("Không có dữ liệu để vẽ biểu đồ.")
        return
    plt.figure(figsize=(6,6))
    plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
    plt.title("Tỷ lệ mức tiêu thụ điện")
    plt.axis('equal')
    plt.show()
#Dùng khi load dữ liệu cũ, đảm bảo mọi trường tính đúng
def auto_calculate_all(data: List[Dict[str, Any]]) -> None:
    for rec in data:
        try:
            calculate_fields(rec)
        except Exception:
            # Nếu dữ liệu cũ không hợp lệ, giữ nguyên nhưng báo lỗi
            print(f"Cảnh báo: bản ghi {rec.get('ma_cong_to','?')} có dữ liệu không hợp lệ. Bỏ qua tính toán.")

# ---------------------------
# Main loop
# ---------------------------

def menu():
    data = load_data()
    auto_calculate_all(data)

    while True:
        print("+-----QUẢN LÝ HÓA ĐƠN ĐIỆN - MENU-----+")
        print("| 1. Hiển thị danh sách hóa đơn       |")
        print("| 2. Thêm chỉ số điện                 |")
        print("| 3. Cập nhật thông tin hóa đơn       |")
        print("| 4. Xóa hóa đơn                      |")
        print("| 5. Tìm kiếm hóa đơn                 |")
        print("| 6. Sắp xếp danh sách hóa đơn        |")
        print("| 7. Thống kê doanh thu / tiêu thụ    |")
        print("| 8. Vẽ biểu đồ thống kê mức tiêu thụ |")
        print("| 9. Lưu vào file CSV                 |")
        print("| 0. Thoát (tự động lưu data.json)    |")
        print("+-------------------------------------+")
        choice = input("Chọn chức năng (0-9): ").strip()

        if choice == "1":
            show_list(data)
        elif choice == "2":
            add_record(data)
        elif choice == "3":
            update_record(data)
        elif choice == "4":
            delete_record(data)
        elif choice == "5":
            search_records(data)
        elif choice == "6":
            sort_records(data)
        elif choice == "7":
            statistics(data)
        elif choice == "8":
            plot_pie(data)
        elif choice == "9":
            save_to_csv(data)
        elif choice == "0":
            print("Lưu dữ liệu vào", DATA_JSON)
            save_data(data)
            print("Thoát chương trình.")
            break
        else:
            print("Lựa chọn không hợp lệ. Thử lại.")

if __name__ == "__main__":
    try:
        menu()
    except KeyboardInterrupt:
        print("\nNhận tín hiệu dừng (Ctrl+C). Lưu dữ liệu trước khi thoát.")
        try:
            data = load_data()
            save_data(data)
        except Exception:
            pass
        sys.exit(0)
