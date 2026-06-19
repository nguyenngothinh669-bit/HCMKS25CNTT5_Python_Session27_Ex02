from abc import ABC, abstractmethod

# ==========================================
# 1. ABSTRACT BASE CLASS
# ==========================================

class BaseProduct(ABC):
    """
    Abstract Base Class: Khuôn mẫu chuẩn cho mọi hàng hóa.
    Không thể khởi tạo trực tiếp.
    """
    # Class attributes
    warehouse_name = "Amazon Logistics"
    base_storage_fee = 5000  # Phí lưu kho cơ bản/ngày

    def __init__(self, product_code: str, product_name: str, **kwargs):
        if not self.validate_product_code(product_code):
            raise ValueError("Mã sản phẩm không hợp lệ! Phải gồm đúng 10 ký tự.")
        
        self.product_code = product_code
        self.product_name = product_name  # Kích hoạt property setter
        self.__stock_quantity = 0         # Private attribute
        super().__init__(**kwargs)        # Cooperative multi-inheritance support

    @property
    def stock_quantity(self) -> float:
        """@property: Cho phép đọc số lượng tồn kho, ngăn chặn gán trực tiếp (No setter)."""
        return self.__stock_quantity

    def _update_stock(self, amount: float):
        """Protected method: Cho phép lớp con thay đổi tồn kho an toàn."""
        self.__stock_quantity += amount

    @property
    def product_name(self) -> str:
        return self._product_name

    @product_name.setter
    def product_name(self, value: str):
        """Tự động chuẩn hóa tên sản phẩm."""
        self._product_name = " ".join(value.strip().upper().split())

    @staticmethod
    def validate_product_code(product_code: str) -> bool:
        """@staticmethod: Kiểm tra logic độc lập, mã SP gồm đúng 10 ký tự, bắt đầu bằng chữ."""
        return len(product_code) == 10 and product_code[0].isalpha()

    @classmethod
    def update_warehouse_name(cls, new_name: str):
        """@classmethod: Cập nhật tên chuỗi kho hàng trên toàn hệ thống."""
        cls.warehouse_name = new_name

    @abstractmethod
    def import_stock(self, quantity: float):
        """@abstractmethod: Lớp con bắt buộc triển khai logic nhập kho."""
        pass

    @abstractmethod
    def export_stock(self, quantity: float):
        """@abstractmethod: Lớp con bắt buộc triển khai logic xuất kho."""
        pass

    def __add__(self, other):
        """Operator Overloading: Nạp chồng toán tử (+)."""
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return self.stock_quantity + other.stock_quantity

    def __lt__(self, other):
        """Operator Overloading: Nạp chồng toán tử (<)."""
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return self.stock_quantity < other.stock_quantity


# ==========================================
# 2. CONCRETE CLASSES & MULTIPLE INHERITANCE
# ==========================================

class ColdStorageProduct(BaseProduct):
    """Sản phẩm đông lạnh: Phải kiểm soát nhiệt độ, chịu hao hụt khi xuất kho."""
    
    def __init__(self, product_code: str, product_name: str, required_temperature: float, **kwargs):
        super().__init__(product_code=product_code, product_name=product_name, **kwargs)
        self.required_temperature = required_temperature

    def import_stock(self, quantity: float):
        if quantity <= 0:
            raise ValueError("Số lượng nhập phải lớn hơn 0.")
        self._update_stock(quantity)

    def export_stock(self, quantity: float):
        if quantity <= 0:
            raise ValueError("Số lượng xuất phải lớn hơn 0.")
        
        loss_penalty = quantity * 0.05
        total_deduction = quantity + loss_penalty
        
        if self.stock_quantity >= total_deduction:
            self._update_stock(-total_deduction)
            print(f"Số lượng yêu cầu xuất: {quantity} đơn vị")
            print(f"Số lượng hao hụt bảo quản (5%): {loss_penalty} đơn vị")
            print(f"Tổng số lượng khấu trừ trong kho: {total_deduction} đơn vị")
        else:
            raise ValueError("Không đủ tồn kho để xuất và chịu hao hụt.")

    def apply_cooling_cost(self):
        """Tính phí làm lạnh phát sinh."""
        cost = self.stock_quantity * abs(self.required_temperature) * 100
        return cost


class HazardousProduct(BaseProduct):
    """Sản phẩm nguy hiểm: Quản lý chặt chẽ giới hạn an toàn tối đa."""
    
    def __init__(self, product_code: str, product_name: str, max_safety_limit: float, **kwargs):
        super().__init__(product_code=product_code, product_name=product_name, **kwargs)
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity: float):
        if quantity <= 0:
            raise ValueError("Số lượng nhập phải lớn hơn 0.")
            
        # Bẫy 2: Chặn nhập nếu vượt mức an toàn
        if self.stock_quantity + quantity > self.max_safety_limit:
            raise ValueError(f"Giao dịch thất bại! Vượt quá hạn mức an toàn (Tối đa: {self.max_safety_limit}).")
        
        self._update_stock(quantity)

    def export_stock(self, quantity: float):
        if quantity <= 0:
            raise ValueError("Số lượng xuất phải lớn hơn 0.")
        if self.stock_quantity >= quantity:
            self._update_stock(-quantity)
            print(f"Xuất kho hàng nguy hiểm thành công: {quantity} đơn vị")
        else:
            raise ValueError("Số lượng tồn kho không đủ.")


class HybridPremiumProduct(ColdStorageProduct, HazardousProduct):
    """
    Sản phẩm Lai Cao Cấp (MRO: Hybrid -> ColdStorage -> Hazardous -> BaseProduct).
    """
    def __init__(self, product_code: str, product_name: str, required_temperature: float, max_safety_limit: float):
        super().__init__(
            product_code=product_code, 
            product_name=product_name, 
            required_temperature=required_temperature, 
            max_safety_limit=max_safety_limit
        )

    def import_stock(self, quantity: float):
        """Chạy logic nhập kho theo MRO (Sẽ đi qua bẫy an toàn của HazardousProduct)."""
        super().import_stock(quantity)

    def export_stock(self, quantity: float):
        """Chạy logic xuất kho theo MRO (Sẽ đi qua hao hụt của ColdStorageProduct)."""
        super().export_stock(quantity)


class FedExCarrier:
    def ship_package(self, product: BaseProduct, quantity: float):
        print(f"[Hệ thống FedEx]: Đang tiếp nhận mã sản phẩm {product.product_code}...")
        product.export_stock(quantity)
        print("Xác thực đối tác bằng Duck Typing thành công!")

class DHLCarrier:
    def ship_package(self, product: BaseProduct, quantity: float):
        print(f"[Hệ thống DHL]: Xác thực mã vận đơn cho {product.product_code}...")
        product.export_stock(quantity)
        print("Xác thực đối tác bằng Duck Typing thành công!")

class FakeCarrier:
    """Class dùng để test Edge Case Duck Typing."""
    pass

def dispatch_to_carrier(carrier_agent, product: BaseProduct, quantity: float):
    # Bẫy 4: Sai lệch phương thức trong Duck Typing
    try:
        carrier_agent.ship_package(product, quantity)
        print(f"Đơn vị vận chuyển đã tiếp nhận đơn hàng số lượng: {quantity} đơn vị.")
    except AttributeError:
        print("Lỗi: Đơn vị vận chuyển không hợp lệ hoặc chưa ký kết hợp đồng kỹ thuật (Thiếu hàm ship_package).")


def display_menu():
    print("\n===== AMAZON INVENTORY SIMULATOR PRO =====")
    print("1. Đăng ký mã hàng hóa mới (Chọn loại sản phẩm)")
    print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
    print("3. Giao dịch Nhập / Xuất kho (Đa hình)")
    print("4. Kiểm tra điều kiện bảo quản / Tính chi phí phụ trội")
    print("5. Kiểm tra tính năng gộp lô hàng & So sánh tồn kho (Overloading)")
    print("6. Điều phối vận chuyển qua Đối tác thứ ba (Duck Typing)")
    print("7. Thoát chương trình")
    print("==========================================")

def handle_register(products, current_product):
    print("\n--- CHỌN LOẠI SẢN PHẨM KHỞI TẠO ---")
    print("1. Cold Storage Product (Hàng Đông Lạnh)")
    print("2. Hazardous Product (Hàng Nguy Hiểm)")
    print("3. Hybrid Premium Product (Hàng Lai Cao Cấp)")
    
    choice = input("Chọn loại sản phẩm (1-3): ").strip()
    code = input("Nhập mã sản phẩm 10 ký tự: ")
    name = input("Nhập tên sản phẩm: ")
    
    try:
        new_prod = None
        if choice == '1':
            temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): ").strip())
            new_prod = ColdStorageProduct(code, name, temp)
            print(f"Đăng ký sản phẩm Đông Lạnh thành công!\nTên sản phẩm: {new_prod.product_name}")
        elif choice == '2':
            limit = float(input("Nhập hạn mức lưu trữ an toàn: "))
            new_prod = HazardousProduct(code, name, limit)
            print(f"Đăng ký sản phẩm Nguy Hiểm thành công!\nTên sản phẩm: {new_prod.product_name}")
        elif choice == '3':
            temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): "))
            limit = float(input("Nhập hạn mức lưu trữ an toàn: "))
            new_prod = HybridPremiumProduct(code, name, temp, limit)
            print(f"Đăng ký sản phẩm Lai Cao Cấp thành công!\nTên sản phẩm: {new_prod.product_name}")
        else:
            print("Lựa chọn không hợp lệ.")
            return current_product
        
        products.append(new_prod)
        return new_prod
    except ValueError as e:
        print(f"Lỗi: {e}")
        return current_product

def handle_info(current_product):
    if not current_product:
        print("Hệ thống chưa có sản phẩm. Vui lòng đăng ký ở Chức năng 1.")
        return
    
    print("\n--- THÔNG TIN SẢN PHẨM HIỆN TẠI ---")
    print(f"Loại sản phẩm: {current_product.__class__.__name__}")
    print(f"Chuỗi kho: {current_product.warehouse_name}")
    print(f"Mã sản phẩm: {current_product.product_code}")
    print(f"Tên sản phẩm: {current_product.product_name}")
    print(f"Số lượng tồn kho: {current_product.stock_quantity} đơn vị")
    
    if isinstance(current_product, ColdStorageProduct):
        print(f"Nhiệt độ yêu cầu: {current_product.required_temperature} độ C")
    if isinstance(current_product, HazardousProduct):
        print(f"Hạn mức an toàn tối đa: {current_product.max_safety_limit} đơn vị")
        
    print("\n[MRO - Method Resolution Order]:")
    for cls in current_product.__class__.__mro__:
        print(f" -> {cls.__name__}")

def handle_transaction(current_product):
    if not current_product:
        print("Vui lòng đăng ký sản phẩm trước!")
        return
    print("\n--- GIAO DỊCH NHẬP / XUẤT KHO ---")
    print("1. Nhập kho\n2. Xuất kho")
    action = input("Chọn giao dịch (1-2): ")
    try:
        qty = float(input("Nhập số lượng: "))
        if action == '1':
            current_product.import_stock(qty)
            print(f"Nhập kho thành công!\nSố lượng hiện tại: {current_product.stock_quantity} đơn vị")
        elif action == '2':
            current_product.export_stock(qty)
            print(f"Số lượng còn lại: {current_product.stock_quantity} đơn vị")
    except ValueError as e:
        print(f"Lỗi giao dịch: {e}")

def handle_cooling_cost(current_product):
    if not current_product:
        return
    if hasattr(current_product, 'apply_cooling_cost'):
        print("\n--- TÍNH PHÍ BẢO QUẢN ĐÔNG LẠNH ---")
        print(f"Số lượng tồn kho hiện tại: {current_product.stock_quantity} đơn vị")
        print(f"Nhiệt độ yêu cầu: {current_product.required_temperature} độ C")
        cost = current_product.apply_cooling_cost()
        print(f"Chi phí làm lạnh phát sinh trong ngày: +{cost:,.0f} VND")
    else:
        print("Sản phẩm hiện tại không yêu cầu bảo quản đông lạnh.")

def handle_overloading(products, current_product):
    if len(products) < 2:
        print("Cần ít nhất 2 mã hàng trong hệ thống để thực hiện tính năng này.")
        return
    
    print("\n--- ĐỒNG BỘ & SO SÁNH TỒN KHO (OPERATOR OVERLOADING) ---")
    print(f"Sản phẩm hiện tại (A): {current_product.product_name} (Tồn kho: {current_product.stock_quantity})")
    
    for idx, prod in enumerate(products):
        print(f"{idx}. {prod.product_code} ({prod.product_name} - Tồn kho: {prod.stock_quantity})")
    
    try:
        target_idx = int(input("Chọn ID sản phẩm đối ứng (B): "))
        target_prod = products[target_idx]
        
        # Bẫy 3: Xử lý ngoại lệ kiểu dữ liệu
        if target_prod.__class__ not in [ColdStorageProduct, HazardousProduct, HybridPremiumProduct]:
            pass # (Internal check)
            
        if current_product < target_prod:
            print("[Kết quả So sánh (__lt__)]: Tồn kho sản phẩm A ÍT HƠN tồn kho sản phẩm B.")
        else:
            print("[Kết quả So sánh (__lt__)]: Tồn kho sản phẩm A LỚN HƠN HOẶC BẰNG B.")
            
        total = current_product + target_prod
        print(f"[Kết quả Tổng hợp (__add__)]: Tổng số lượng tồn kho của cả 2 mã là: {total} đơn vị.")
        
    except (ValueError, IndexError):
        print("Lựa chọn không hợp lệ.")
    except TypeError as e:
        print(f"Lỗi dữ liệu: {e}")

def handle_dispatch(current_product):
    if not current_product:
        return
    print("\n--- ĐIỀU PHỐI ĐƠN VỊ VẬN CHUYỂN NGOÀI ---")
    print("1. Vận chuyển qua đối tác FedEx")
    print("2. Vận chuyển qua đối tác DHL")
    print("3. Cổng lỗi giả định (Fake Carrier - Test Bẫy 4)")
    choice = input("Chọn đối tác (1-3): ")
    
    carrier = None
    if choice == '1': carrier = FedExCarrier()
    elif choice == '2': carrier = DHLCarrier()
    elif choice == '3': carrier = FakeCarrier()
    
    if carrier:
        try:
            qty = float(input("Nhập số lượng hàng hóa bàn giao: "))
            dispatch_to_carrier(carrier, current_product, qty)
            print(f"Số lượng tồn kho cập nhật: {current_product.stock_quantity} đơn vị.")
        except ValueError as e:
            print(f"Lỗi xuất hàng: {e}")
    else:
        print("Lựa chọn không hợp lệ.")

def main():
    products = []
    current_product = None

    try:
        _ = BaseProduct("AMZ0000000", "Lỗi Cố Tình")
    except TypeError:
        pass 
    
    while True:
        display_menu()
        choice = input("Chọn chức năng (1-7): ")
        
        if choice == '1':
            current_product = handle_register(products, current_product)
        elif choice == '2':
            handle_info(current_product)
        elif choice == '3':
            handle_transaction(current_product)
        elif choice == '4':
            handle_cooling_cost(current_product)
        elif choice == '5':
            handle_overloading(products, current_product)
        elif choice == '6':
            handle_dispatch(current_product)
        elif choice == '7':
            print("Cảm ơn đã sử dụng hệ thống Amazon Inventory Simulator Pro!")
            break
        else:
            print("Lựa chọn không hợp lệ!")

if __name__ == "__main__":
    main()