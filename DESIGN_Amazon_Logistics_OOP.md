# Phân Tích & Thiết Kế Giải Pháp — Amazon Inventory Simulator Pro

> **Môn học:** Python OOP Advanced  
> **Session:** 06 — Abstract Class, Inheritance, Duck Typing, Operator Overloading  
> **Bài tập:** Hệ Thống Quản Lý Kho Hàng Thông Minh Amazon Logistics

---

## 1. Tổng Quan Kiến Trúc

Hệ thống được xây dựng theo mô hình **Layered OOP Architecture**, tổ chức thành 3 tầng:

```
┌─────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                   │
│              CLI Menu System (Functions 1–7)            │
├─────────────────────────────────────────────────────────┤
│                    BUSINESS LOGIC LAYER                 │
│  ColdStorageProduct | HazardousProduct | HybridPremium  │
├─────────────────────────────────────────────────────────┤
│                    ABSTRACTION LAYER                    │
│          BaseProduct (Abstract Base Class)              │
└─────────────────────────────────────────────────────────┘
```

---

## 2. Sơ Đồ Phân Cấp Kế Thừa

```
                  ┌───────────────────────┐
                  │      BaseProduct      │  ← Abstract Base Class (ABC)
                  │───────────────────────│
                  │ + warehouse_name      │  ← Class Attribute
                  │ + base_storage_fee    │  ← Class Attribute (5000/ngày)
                  │ - __stock_quantity    │  ← Private (Encapsulation, khởi tạo = 0)
                  │───────────────────────│
                  │ @property             │
                  │   stock_quantity      │  ← Getter only, không có setter
                  │                       │
                  │ @abstractmethod       │
                  │   import_stock()      │  ← Buộc subclass phải override
                  │   export_stock()      │
                  │                       │
                  │ @staticmethod         │
                  │   validate_product_   │
                  │   code()              │
                  │                       │
                  │ @classmethod          │
                  │   update_warehouse_   │
                  │   name()             │
                  │                       │
                  │ __add__()             │  ← Operator Overloading (+)
                  │ __lt__()              │  ← Operator Overloading (<)
                  └──────────┬────────────┘
                             │
              ┌──────────────┴──────────────┐
              │                             │
   ┌──────────▼──────────┐     ┌────────────▼────────────┐
   │  ColdStorageProduct │     │    HazardousProduct     │
   │─────────────────────│     │─────────────────────────│
   │ + required_temp     │     │ + max_safety_limit      │
   │─────────────────────│     │─────────────────────────│
   │ import_stock()      │     │ import_stock()          │
   │   (bình thường)     │     │   (chặn nếu vượt hạn)  │
   │ export_stock()      │     │ export_stock()          │
   │   (hao hụt 5%)      │     │   (xuất bình thường)    │
   │ apply_cooling_cost()│     └────────────┬────────────┘
   └──────────┬──────────┘                  │
              │                             │
              └──────────────┬──────────────┘
                             │
                ┌────────────▼────────────┐
                │  HybridPremiumProduct   │  ← Multiple Inheritance
                │─────────────────────────│
                │  Kế thừa từ:            │
                │  1. ColdStorageProduct  │
                │  2. HazardousProduct    │
                │─────────────────────────│
                │  import_stock() phải    │
                │  thỏa cả 2 ràng buộc:  │
                │  - kiểm tra nhiệt độ   │
                │  - không vượt hạn mức  │
                │  export_stock() chịu   │
                │  hao hụt 5% (cold)     │
                └─────────────────────────┘
```

---

## 3. Thiết Kế Chi Tiết Từng Lớp

### 3.1. `BaseProduct` — Abstract Base Class

| Thành phần | Loại | Mô tả |
|---|---|---|
| `warehouse_name` | Class Attribute | Tên chuỗi kho, dùng chung toàn hệ thống |
| `base_storage_fee` | Class Attribute | Phí lưu kho cơ bản: 5,000 VND/ngày |
| `__stock_quantity` | Private Instance Attribute | Số lượng tồn kho, khởi tạo = 0 |
| `product_code` | Instance Attribute | Mã sản phẩm 10 ký tự |
| `product_name` | Instance Attribute (có setter) | Tên sản phẩm — setter tự động upper + strip |
| `stock_quantity` | `@property` | Đọc tồn kho, không có setter |
| `import_stock()` | `@abstractmethod` | Buộc subclass implement |
| `export_stock()` | `@abstractmethod` | Buộc subclass implement |
| `validate_product_code()` | `@staticmethod` | Kiểm tra: bắt đầu bằng chữ, đúng 10 ký tự |
| `update_warehouse_name()` | `@classmethod` | Cập nhật `warehouse_name` toàn hệ thống |
| `__add__()` | Operator Overloading | Trả về tổng `stock_quantity` hai sản phẩm (int) |
| `__lt__()` | Operator Overloading | So sánh `stock_quantity`, trả về `True/False` |

**Lý do dùng ABC:** Ngăn khởi tạo trực tiếp `BaseProduct()`, đảm bảo mọi loại hàng hóa đều implement `import_stock()` và `export_stock()` với nghiệp vụ riêng phù hợp từng loại.

---

### 3.2. `ColdStorageProduct` — Hàng Đông Lạnh

**Kế thừa:** `BaseProduct`

| Thành phần | Mô tả |
|---|---|
| `required_temperature` | Nhiệt độ bảo quản yêu cầu, ví dụ `-18` hoặc `-70` (°C) |
| `import_stock(quantity)` | Nhập kho bình thường — tăng `__stock_quantity` |
| `export_stock(quantity)` | Xuất kho + **hao hụt bảo quản 5%** trên số lượng xuất |
| `apply_cooling_cost()` | Tính chi phí vận hành làm lạnh dựa trên tồn kho hiện tại |

**Quy tắc nghiệp vụ đặc thù — `export_stock`:**
```
Số lượng khấu trừ thực tế = quantity + quantity * 5%
                          = quantity * 1.05
```
Ví dụ: Yêu cầu xuất 50 đơn vị → kho bị trừ 52.5 đơn vị.

**Cơ chế `super().__init__()`:** Gọi constructor cha để khởi tạo `__stock_quantity`, `product_code`, `product_name` trước, sau đó bổ sung `required_temperature`.

---

### 3.3. `HazardousProduct` — Hàng Nguy Hiểm

**Kế thừa:** `BaseProduct`

| Thành phần | Mô tả |
|---|---|
| `max_safety_limit` | Hạn mức tối đa được phép lưu trong một phân khu, ví dụ `500` đơn vị |
| `import_stock(quantity)` | Kiểm tra: nếu `stock_quantity + quantity > max_safety_limit` → từ chối |
| `export_stock(quantity)` | Xuất kho bình thường theo quy trình an toàn |

**Quy tắc nghiệp vụ đặc thù — `import_stock`:**
```
if stock_quantity + quantity > max_safety_limit:
    → Từ chối giao dịch, ném ValueError
else:
    → Tăng __stock_quantity bình thường
```

---

### 3.4. `HybridPremiumProduct` — Hàng Lai Cao Cấp

**Kế thừa:** `ColdStorageProduct`, `HazardousProduct`

```python
class HybridPremiumProduct(ColdStorageProduct, HazardousProduct):
    ...
```

Đây là lớp phức tạp nhất vì phải **thỏa đồng thời hai ràng buộc nghiệp vụ** từ cả hai lớp cha.

**MRO (Method Resolution Order):**

```
HybridPremiumProduct
    → ColdStorageProduct
        → HazardousProduct
            → BaseProduct
                → object
```

Python dùng thuật toán **C3 Linearization** để xác định thứ tự tìm kiếm phương thức, đảm bảo không lớp nào bị bỏ qua và tránh diamond problem.

**Xử lý xung đột phương thức:**

Cả `ColdStorageProduct` và `HazardousProduct` đều định nghĩa `import_stock()` và `export_stock()`. Theo MRO, Python ưu tiên `ColdStorageProduct` trước. Tuy nhiên, `HybridPremiumProduct` cần **override lại cả hai** để gộp logic từ hai cha:

| Phương thức | Logic gộp |
|---|---|
| `import_stock(quantity)` | Kiểm tra giới hạn an toàn (HazardousProduct) **TRƯỚC**, nếu hợp lệ mới nhập kho bình thường |
| `export_stock(quantity)` | Xuất kho với hao hụt 5% (ColdStorageProduct) |
| `apply_cooling_cost()` | Kế thừa từ `ColdStorageProduct`, dùng trực tiếp |

---

### 3.5. `@staticmethod` và `@classmethod`

#### `validate_product_code(product_code)` — Static Method

- Không cần instance hay class để gọi
- Kiểm tra: ký tự đầu tiên phải là chữ cái (`isalpha()`), tổng độ dài đúng 10 ký tự
- Ví dụ hợp lệ: `"AMZ1234567"`, `"AMZ0012345"`
- Ví dụ không hợp lệ: `"123"`, `"1234567890"`, `"AMZ123"`

#### `update_warehouse_name(cls, new_name)` — Class Method

- Nhận `cls` thay vì `self` — tác động lên class attribute `warehouse_name`
- Thay đổi tên kho áp dụng ngay cho toàn bộ các đối tượng hiện có và tương lai

---

## 4. Thiết Kế Duck Typing — Đơn Vị Vận Chuyển

### Hàm trung gian toàn cục

```
dispatch_to_carrier(carrier_agent, product, quantity)
    └── gọi: carrier_agent.ship_package(product, quantity)
```

Hàm `dispatch_to_carrier` **không quan tâm** `carrier_agent` là lớp gì, chỉ cần đối tượng đó có phương thức `ship_package()`.

### Hai lớp đối tác vận chuyển

| Lớp | Phương thức bắt buộc | Hành vi |
|---|---|---|
| `FedExCarrier` | `ship_package(product, quantity)` | Tiếp nhận hàng, gọi `export_stock()` trên product |
| `DHLCarrier` | `ship_package(product, quantity)` | Tiếp nhận hàng, gọi `export_stock()` trên product |

### Tại sao Duck Typing mạnh hơn kế thừa ở đây?

> Nếu thiết kế bằng kế thừa, mỗi đối tác vận chuyển mới (GHN, GHTK, Ninja Van, J&T...) phải kế thừa từ một `BaseCarrier` chung → tạo sự phụ thuộc cứng, buộc các đối tác phải tuân thủ cấu trúc lớp của Amazon.
>
> Với Duck Typing, bất kỳ đối tác nào chỉ cần cung cấp lớp có phương thức `ship_package()` là tích hợp ngay được — **không cần sửa một dòng code nào** ở `BaseProduct` hay các lớp sản phẩm. Đây là nguyên tắc **Open/Closed**: mở để mở rộng, đóng để sửa đổi.

---

## 5. Operator Overloading

| Toán tử | Phương thức | Input | Output |
|---|---|---|---|
| `prod_a + prod_b` | `__add__(self, other)` | Hai đối tượng `BaseProduct` | Tổng `stock_quantity` (int) |
| `prod_a < prod_b` | `__lt__(self, other)` | Hai đối tượng `BaseProduct` | `True` hoặc `False` |

**Edge Case quan trọng:** Nếu `other` không phải instance của `BaseProduct` (ví dụ là `int`, `str`), phải trả về `NotImplemented` để Python xử lý tự nhiên, tránh crash không kiểm soát.

---

## 6. Xử Lý Edge Cases

| # | Tình huống | Cơ chế xử lý | Thông báo |
|---|---|---|---|
| 1 | Khởi tạo `BaseProduct()` trực tiếp | `@abstractmethod` tự động ném `TypeError` | Python tự raise |
| 2 | Nhập kho vượt hạn mức an toàn | `if stock + qty > max_safety_limit` → raise `ValueError` | `"Giao dịch thất bại! Tồn kho vượt hạn mức an toàn (Tối đa: X)"` |
| 3 | Overloading với kiểu dữ liệu sai | `isinstance(other, BaseProduct)` → return `NotImplemented` | Python tự raise `TypeError` |
| 4 | Đối tác vận chuyển không có `ship_package` | `try/except AttributeError` bao quanh lời gọi | `"Đơn vị vận chuyển không hợp lệ hoặc chưa ký kết hợp đồng kỹ thuật"` |
| 5 | Mã sản phẩm sai định dạng | `@staticmethod validate_product_code()` kiểm tra độ dài + ký tự đầu | `"Mã sản phẩm không hợp lệ! Phải gồm đúng 10 ký tự."` |
| 6 | Chức năng 2–7 khi chưa có sản phẩm | Kiểm tra `current_product is None` | `"Hệ thống chưa có sản phẩm. Vui lòng đăng ký ở Chức năng 1 trước."` |
| 7 | Xuất kho nhiều hơn tồn kho hiện có | Kiểm tra `stock_quantity >= quantity * 1.05` trước khi trừ | `"Số lượng xuất vượt quá tồn kho hiện tại"` |

---

## 7. Quy Ước Code

| Quy tắc | Áp dụng |
|---|---|
| `PascalCase` | Tên lớp: `BaseProduct`, `ColdStorageProduct`, `HybridPremiumProduct` |
| `snake_case` | Biến, hàm: `stock_quantity`, `import_stock`, `max_safety_limit` |
| `__double_underscore` | Thuộc tính private: `__stock_quantity` |
| Tiếng Anh | Toàn bộ tên biến, hàm, lớp |
| Comment | Giải thích mọi decorator: `@abstractmethod`, `@property`, `@classmethod`, `@staticmethod` |

---

## 8. Luồng Dữ Liệu Hệ Thống Menu

```
products = []            ← Danh sách lưu tất cả sản phẩm đã đăng ký
current_product = None   ← Sản phẩm đang được chọn để thao tác

Chức năng 1 → Tạo sản phẩm → validate mã → thêm vào products[], gán current_product
Chức năng 2 → Đọc current_product, in MRO của type(current_product)
Chức năng 3 → Gọi current_product.import_stock() hoặc .export_stock() (đa hình)
Chức năng 4 → isinstance(current_product, ColdStorageProduct) → apply_cooling_cost()
              Nếu chỉ là HazardousProduct → báo không hỗ trợ
Chức năng 5 → Chọn sản phẩm thứ hai từ products[] → dùng __add__ và __lt__
Chức năng 6 → Tạo carrier object → gọi dispatch_to_carrier(carrier, current_product, qty)
Chức năng 7 → Thoát vòng lặp while
```

---

## 9. So Sánh Hai Bài (VCB vs Amazon) — Điểm Tương Đồng & Khác Biệt

| Tiêu chí | VCB Digibank | Amazon Logistics |
|---|---|---|
| ABC | `BaseAccount` | `BaseProduct` |
| Private attribute | `__balance` (số dư) | `__stock_quantity` (tồn kho) |
| Subclass đặc thù 1 | `SavingsAccount` (phạt 2% rút) | `ColdStorageProduct` (hao hụt 5% xuất) |
| Subclass đặc thù 2 | `CreditAccount` (cho âm trong hạn mức) | `HazardousProduct` (chặn vượt hạn mức) |
| Mixin / Đa kế thừa | `DigitalPremiumMixin` + `HybridAccount` | Không có Mixin riêng — `HybridPremiumProduct` gộp trực tiếp hai cha |
| Duck Typing | Cổng thanh toán (`execute_pay`) | Đối tác vận chuyển (`ship_package`) |
| Operator Overloading | Cộng số dư, so sánh số dư | Cộng tồn kho, so sánh tồn kho |
| Điểm phức tạp hơn | Mixin tách biệt rõ ràng | `HybridPremiumProduct` phải override lại để gộp logic từ 2 cha có xung đột |

---

## 10. Tóm Tắt Kỹ Thuật OOP Sử Dụng

| Kỹ thuật | Áp dụng tại |
|---|---|
| **Abstract Base Class** | `BaseProduct` — định nghĩa khung chuẩn |
| **Encapsulation** | `__stock_quantity` private, chỉ đọc qua `@property` |
| **Inheritance** | `ColdStorageProduct`, `HazardousProduct` kế thừa `BaseProduct` |
| **Multiple Inheritance** | `HybridPremiumProduct` kế thừa hai lớp có xung đột phương thức |
| **MRO (C3 Linearization)** | Giải quyết xung đột `import_stock()`, `export_stock()` trong Hybrid |
| **Method Overriding** | Mỗi subclass override `import_stock()`, `export_stock()` theo nghiệp vụ riêng |
| **Duck Typing** | `dispatch_to_carrier()` — chỉ cần có `ship_package()` là đủ |
| **Operator Overloading** | `__add__`, `__lt__` trong `BaseProduct` |
| **@staticmethod** | `validate_product_code()` — không cần instance hay class |
| **@classmethod** | `update_warehouse_name()` — thay đổi trạng thái class toàn hệ thống |
| **Polymorphism** | Cùng gọi `import_stock()` / `export_stock()` nhưng hành vi khác nhau theo loại hàng |
