import re
from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, session, flash
from markupsafe import Markup

app = Flask(__name__)
app.secret_key = "nhom3-wholesale-key"

ADMIN_ROLE = "Quản trị viên"
ROLES = ["Khách hàng", "Nhân viên bán hàng", "Nhân viên kho", "Kế toán", ADMIN_ROLE]
PRODUCT_STATUSES = ["Đang kinh doanh", "Sắp hết hàng", "Ngừng kinh doanh"]
DEFAULT_IMAGE = "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=700"

PRODUCTS = [
    {"id": 1, "name": "Áo thun cotton nam", "category": "Áo thun", "sku": "AT-COTTON", "image": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=700", "moq": 50, "stock": 500, "status": "Đang kinh doanh", "tiers": [(50, 99, 120000), (100, 299, 110000), (300, None, 100000)], "variants": ["Trắng / M", "Đen / L", "Be / XL"]},
    {"id": 2, "name": "Áo sơ mi công sở", "category": "Áo sơ mi", "sku": "SM-CONGSO", "image": "https://images.unsplash.com/photo-1598033129183-c4f50c736f10?w=700", "moq": 30, "stock": 250, "status": "Đang kinh doanh", "tiers": [(30, 99, 180000), (100, 199, 165000), (200, None, 150000)], "variants": ["Trắng / M", "Xanh nhạt / L", "Đen / XL"]},
    {"id": 3, "name": "Quần jeans nam", "category": "Quần jeans", "sku": "QJ-NAM", "image": "https://images.unsplash.com/photo-1542272604-787c3835535d?w=700", "moq": 20, "stock": 180, "status": "Đang kinh doanh", "tiers": [(20, 49, 260000), (50, 149, 245000), (150, None, 230000)], "variants": ["Xanh / 30", "Đen / 32", "Xanh đậm / 34"]},
    {"id": 4, "name": "Quần đùi thể thao", "category": "Quần đùi", "sku": "QD-TT", "image": "https://images.unsplash.com/photo-1591195853828-11db59a44f6b?w=700", "moq": 30, "stock": 300, "status": "Đang kinh doanh", "tiers": [(30, 99, 150000), (100, 199, 135000), (200, None, 125000)], "variants": ["Đen / M", "Xám / L", "Navy / XL"]},
    {"id": 5, "name": "Váy công sở thanh lịch", "category": "Váy", "sku": "VAY-CS", "image": "https://images.unsplash.com/photo-1595777457583-95e059d581b8?w=700", "moq": 20, "stock": 120, "status": "Đang kinh doanh", "tiers": [(20, 49, 220000), (50, 99, 205000), (100, None, 190000)], "variants": ["Be / S", "Đen / M", "Nâu / L"]},
    {"id": 6, "name": "Áo khoác kaki", "category": "Áo khoác", "sku": "AK-KAKI", "image": "https://images.unsplash.com/photo-1551028719-00167b16eac5?w=700", "moq": 10, "stock": 9, "status": "Sắp hết hàng", "tiers": [(10, 49, 320000), (50, 99, 300000), (100, None, 280000)], "variants": ["Nâu / M", "Đen / L", "Be / XL"]},
]
USERS = [
    {"id": "NV001", "name": "Nguyễn Minh Anh", "email": "minhanh@bansi.vn", "phone": "0901234567", "role": "Quản trị viên", "status": "Hoạt động"},
    {"id": "NV002", "name": "Trần Quốc Bảo", "email": "quocbao@bansi.vn", "phone": "0912345678", "role": "Nhân viên bán hàng", "status": "Hoạt động"},
    {"id": "KH001", "name": "Đại lý An Phát", "email": "anphat@gmail.com", "phone": "0987654321", "role": "Khách hàng", "status": "Hoạt động"},
]
ORDERS = [
    {"id": "DH202612001", "date": "02/12/2026", "amount": 6480000, "status": "Giao thành công", "payment": "Đã thanh toán"},
    {"id": "DH202612002", "date": "03/12/2026", "amount": 2880000, "status": "Chờ xác nhận", "payment": "Chưa thanh toán"},
]
TIERS = [
    {"name": "Đồng", "discount": 0, "limit": 0, "days": 0, "threshold": 0},
    {"name": "Bạc", "discount": 3, "limit": 20000000, "days": 15, "threshold": 50000000},
    {"name": "Vàng", "discount": 5, "limit": 100000000, "days": 30, "threshold": 150000000},
]
PROFILES = {}  # địa chỉ / tên cửa hàng theo tài khoản
cart = {}

# ---------------------------------------------------------------- icons
_ICONS = {
    "edit": '<path d="M12 20h9"/><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
    "trash": '<path d="M3 6h18"/><path d="M8 6V4h8v2"/><path d="M19 6l-1 14H6L5 6"/><path d="M10 11v6M14 11v6"/>',
    "lock": '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "unlock": '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 7.5-1.5"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.5 3-6 6.5-6s6.5 2.5 6.5 6"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7M18 14.5c2 .7 3.5 2.6 3.5 5.5"/>',
    "box": '<path d="M21 8 12 3 3 8l9 5 9-5Z"/><path d="M3 8v8l9 5 9-5V8"/><path d="M12 13v8"/>',
    "tag": '<path d="M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8Z"/><circle cx="7.5" cy="7.5" r="1.5"/>',
    "star": '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9Z"/>',
    "cart": '<circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M2 3h3l2.5 12.5h11L21 7H6"/>',
    "x": '<path d="M6 6l12 12M18 6 6 18"/>',
    "check": '<path d="m5 12 5 5 9-10"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-8 8-8s8 3.6 8 8"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
}


def icon(name, size=16):
    return Markup(
        f'<svg class="ico" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
        f'aria-hidden="true">{_ICONS.get(name, "")}</svg>'
    )


app.jinja_env.globals["icon"] = icon


# ---------------------------------------------------------------- helpers
def money(n):
    return f"{int(n):,}".replace(",", ".") + " đ"


def parse_amount(value, field_name="Giá trị"):
    """Đọc số nhập có dấu phân cách hàng nghìn: 50000, 50,000 hoặc 50.000."""
    raw = (value or "").strip().replace(",", "").replace(".", "").replace(" ", "")
    try:
        number = int(raw)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} phải là số nguyên hợp lệ.")
    if number < 0:
        raise ValueError(f"{field_name} không được âm.")
    return number


def build_tiers(froms, prices):
    """Ghép danh sách mốc số lượng + đơn giá thành các bậc (từ, đến, giá)."""
    tiers = []
    for i, (start, price) in enumerate(zip(froms, prices)):
        end = froms[i + 1] - 1 if i + 1 < len(froms) else None
        tiers.append((start, end, price))
    return tiers


def unit_price(product, qty):
    """Đơn giá theo tổng số lượng của sản phẩm trong đơn."""
    chosen = product["tiers"][0][2]
    for start, end, price in product["tiers"]:
        if qty >= start:
            chosen = price
    return chosen


def cart_rows():
    rows, total = [], 0
    for pid, qty in list(cart.items()):
        p = next((x for x in PRODUCTS if x["id"] == pid), None)
        if p:
            price = unit_price(p, qty)
            rows.append({"p": p, "qty": qty, "price": price, "subtotal": price * qty})
            total += price * qty
    return rows, total


def next_user_id(role):
    prefix = "KH" if role == "Khách hàng" else "NV"
    nums = [int(u["id"][2:]) for u in USERS if u["id"].startswith(prefix) and u["id"][2:].isdigit()]
    return prefix + str((max(nums) if nums else 0) + 1).zfill(3)


def clean_phone(value):
    phone = re.sub(r"[\s.\-]", "", value or "")
    if not re.fullmatch(r"\+?\d{9,12}", phone):
        raise ValueError("Số điện thoại không hợp lệ.")
    return phone


def is_last_active_admin(user):
    if user["role"] != ADMIN_ROLE or user["status"] != "Hoạt động":
        return False
    return not any(u is not user and u["role"] == ADMIN_ROLE and u["status"] == "Hoạt động" for u in USERS)


def find_user(uid):
    return next((u for u in USERS if u["id"] == uid), None)


def find_product(pid):
    return next((p for p in PRODUCTS if p["id"] == pid), None)


@app.context_processor
def inject():
    return {"money": money, "cart_count": sum(cart.values()), "active_role": session.get("role", "Khách hàng")}


CUSTOMER_ONLY = ("/gio-hang", "/don-hang", "/dat-hang", "/thanh-toan")


@app.before_request
def guard_admin():
    if request.path.startswith(CUSTOMER_ONLY) and session.get("role") == ADMIN_ROLE:
        return redirect(url_for("admin_users"))
    if request.path.startswith("/noi-bo") and session.get("role") != ADMIN_ROLE:
        flash("Vui lòng đăng nhập bằng tài khoản quản trị viên.", "warning")
        return redirect(url_for("login", next=request.path))


# ---------------------------------------------------------------- khách hàng
@app.route("/")
def index():
    return redirect(url_for("products"))


@app.route("/dang-nhap", methods=["GET", "POST"])
def login():
    next_url = request.args.get("next", "") or request.form.get("next", "")
    if request.method == "POST":
        ident = request.form.get("username", "").strip()
        low = ident.lower()
        user = next((u for u in USERS if low in (u["email"].lower(), u["phone"], u["id"].lower())), None)
        if user and user["status"] == "Đã khóa":
            flash("Tài khoản đã bị khóa. Vui lòng liên hệ quản trị viên.", "warning")
            return render_template("login.html", next_url=next_url)
        if user:
            role, name = user["role"], user["name"]
        elif low in ("admin", "quantri") or low.startswith("admin@"):
            role, name = ADMIN_ROLE, "Quản trị viên"
        else:
            role, name = "Khách hàng", ident
        session["role"] = role
        session["user"] = name
        session["uid"] = user["id"] if user else "guest:" + low
        if not user:
            PROFILES.setdefault(session["uid"], {})
            PROFILES[session["uid"]].setdefault("email", ident if "@" in ident else "")
            PROFILES[session["uid"]].setdefault("phone", ident if ident.isdigit() else "")
        flash("Đăng nhập thành công.", "success")
        if next_url.startswith("/") and not next_url.startswith("//"):
            if not next_url.startswith("/noi-bo") or role == ADMIN_ROLE:
                return redirect(next_url)
        return redirect(url_for("admin_users" if role == ADMIN_ROLE else "products"))
    return render_template("login.html", next_url=next_url)


@app.route("/dang-ky", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        if not all([name, email, phone, password]):
            flash("Vui lòng điền đầy đủ thông tin đăng ký.", "warning")
            return render_template("register.html")
        if password != confirm:
            flash("Mật khẩu xác nhận chưa khớp.", "warning")
            return render_template("register.html")
        if any(u.get("email", "").lower() == email.lower() for u in USERS):
            flash("Email này đã được sử dụng.", "warning")
            return render_template("register.html")
        new_id = next_user_id("Khách hàng")
        USERS.append({"id": new_id, "name": name, "email": email, "phone": phone,
                      "role": "Khách hàng", "status": "Hoạt động"})
        session["role"] = "Khách hàng"
        session["user"] = name
        session["uid"] = new_id
        flash("Tạo tài khoản thành công. Chào mừng bạn đến với NHÓM 3.", "success")
        return redirect(url_for("products"))
    return render_template("register.html")


@app.route("/dang-xuat")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/san-pham")
def products():
    q = request.args.get("q", "").lower()
    category = request.args.get("category", "")
    rows = [p for p in PRODUCTS if (q in p["name"].lower() or q in p["sku"].lower()) and (not category or p["category"] == category)]
    return render_template("products.html", products=rows, categories=sorted({p["category"] for p in PRODUCTS}), q=q, category=category)


@app.route("/san-pham/<int:pid>")
def product_detail(pid):
    p = find_product(pid)
    if not p:
        return redirect(url_for("products"))
    return render_template("product_detail.html", p=p)


@app.route("/gio-hang", methods=["GET", "POST"])
def cart_page():
    if not session.get("user"):
        return redirect(url_for("login", next=request.path))
    if request.method == "POST":
        pid = int(request.form["product_id"])
        qty = max(1, int(request.form.get("quantity", 1)))
        if find_product(pid):
            cart[pid] = cart.get(pid, 0) + qty
            flash("Đã thêm sản phẩm vào giỏ hàng.", "success")
        return redirect(url_for("cart_page"))
    rows, total = cart_rows()
    return render_template("cart.html", rows=rows, total=total)


@app.route("/gio-hang/xoa/<int:pid>", methods=["POST"])
def remove_cart(pid):
    cart.pop(pid, None)
    return redirect(url_for("cart_page"))


@app.route("/dat-hang", methods=["GET", "POST"])
def checkout():
    _, total = cart_rows()
    if request.method == "POST":
        if not cart:
            flash("Giỏ hàng đang trống.", "warning")
            return redirect(url_for("cart_page"))
        session["checkout_total"] = total
        session["checkout_id"] = "DH" + datetime.now().strftime("%Y%m%d%H%M%S")
        return redirect(url_for("payment"))
    if session.get("user"):
        profile = get_profile()[3]
    else:
        profile = {"name": "", "phone": "", "address": ""}
    return render_template("checkout.html", total=total, p=profile)


@app.route("/thanh-toan", methods=["GET", "POST"])
def payment():
    total = session.get("checkout_total", 0)
    if request.method == "POST":
        ORDERS.insert(0, {"id": session.get("checkout_id", "DH-NEW"), "date": datetime.now().strftime("%d/%m/%Y"), "amount": total, "status": "Chờ xác nhận", "payment": "Đã thanh toán"})
        cart.clear()
        flash("Thanh toán thành công. Đơn hàng đã được tạo.", "success")
        return redirect(url_for("orders"))
    return render_template("payment.html", total=total, order_id=session.get("checkout_id", "—"))


@app.route("/don-hang")
def orders():
    if not session.get("user"):
        return redirect(url_for("login", next=request.path))
    return render_template("orders.html", orders=ORDERS)


@app.route("/don-hang/<order_id>")
def order_detail(order_id):
    if not session.get("user"):
        return redirect(url_for("login", next=request.path))
    order = next((o for o in ORDERS if o["id"] == order_id), None)
    return render_template("order_detail.html", order=order)


# ---------------------------------------------------------------- tài khoản cá nhân
def get_profile():
    uid = session.get("uid")
    user = find_user(uid) if uid else None
    extra = PROFILES.setdefault(uid, {})
    profile = {
        "id": user["id"] if user else "—",
        "name": user["name"] if user else session.get("user", ""),
        "email": user["email"] if user else extra.get("email", ""),
        "phone": user["phone"] if user else extra.get("phone", ""),
        "role": session.get("role", "Khách hàng"),
        "address": extra.get("address", ""),
        "shop": extra.get("shop", ""),
    }
    return uid, user, extra, profile


@app.route("/tai-khoan", methods=["GET", "POST"])
def account():
    if not session.get("user"):
        return redirect(url_for("login", next=request.path))
    uid, user, extra, profile = get_profile()
    if request.method == "POST":
        try:
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip()
            if not name:
                raise ValueError("Vui lòng nhập họ và tên.")
            if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                raise ValueError("Email không hợp lệ.")
            phone = clean_phone(request.form.get("phone", ""))
            if any(u is not user and u["email"].lower() == email.lower() for u in USERS):
                raise ValueError("Email này đã được sử dụng.")
            extra["address"] = request.form.get("address", "").strip()
            extra["shop"] = request.form.get("shop", "").strip()
            if user:
                user.update(name=name, email=email, phone=phone)
            else:
                extra.update(email=email, phone=phone)
            session["user"] = name
            flash("Đã cập nhật thông tin cá nhân.", "success")
        except ValueError as exc:
            flash(str(exc), "warning")
        return redirect(url_for("account"))
    return render_template("account.html", p=profile, tier=TIERS[0])


@app.route("/tai-khoan/doi-mat-khau", methods=["POST"])
def change_password():
    if not session.get("user"):
        return redirect(url_for("login", next=url_for("account")))
    current = request.form.get("current_password", "")
    new = request.form.get("new_password", "")
    confirm = request.form.get("confirm_password", "")
    if not current or not new:
        flash("Vui lòng nhập đầy đủ mật khẩu.", "warning")
    elif len(new) < 6:
        flash("Mật khẩu mới cần tối thiểu 6 ký tự.", "warning")
    elif new != confirm:
        flash("Mật khẩu xác nhận chưa khớp.", "warning")
    elif new == current:
        flash("Mật khẩu mới phải khác mật khẩu hiện tại.", "warning")
    else:
        flash("Đã đổi mật khẩu thành công.", "success")
    return redirect(url_for("account"))


# ---------------------------------------------------------------- quản trị: người dùng
@app.route("/noi-bo")
def admin_home():
    return redirect(url_for("admin_users"))


def read_user_form(current=None):
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    role = request.form.get("role", "")
    if not name or not email:
        raise ValueError("Vui lòng nhập đầy đủ họ tên và email.")
    if role not in ROLES:
        raise ValueError("Vai trò không hợp lệ.")
    phone = clean_phone(request.form.get("phone", ""))
    if any(u is not current and u["email"].lower() == email.lower() for u in USERS):
        raise ValueError("Email này đã được sử dụng.")
    return name, email, phone, role


@app.route("/noi-bo/quan-tri/nguoi-dung", methods=["GET", "POST"])
def admin_users():
    if request.method == "POST":
        try:
            name, email, phone, role = read_user_form()
            USERS.append({"id": next_user_id(role), "name": name, "email": email, "phone": phone, "role": role, "status": "Hoạt động"})
            flash("Đã thêm tài khoản mới.", "success")
        except ValueError as exc:
            flash(str(exc), "warning")
        return redirect(url_for("admin_users"))
    return render_template("admin_users.html", users=USERS, roles=ROLES)


@app.route("/noi-bo/quan-tri/nguoi-dung/sua/<uid>", methods=["POST"])
def edit_user(uid):
    u = find_user(uid)
    if not u:
        return redirect(url_for("admin_users"))
    try:
        name, email, phone, role = read_user_form(u)
        if role != ADMIN_ROLE and is_last_active_admin(u):
            raise ValueError("Cần giữ lại ít nhất một quản trị viên đang hoạt động.")
        u.update(name=name, email=email, phone=phone, role=role)
        flash("Đã cập nhật thông tin tài khoản.", "success")
    except ValueError as exc:
        flash(str(exc), "warning")
    return redirect(url_for("admin_users"))


@app.route("/noi-bo/quan-tri/nguoi-dung/khoa/<uid>", methods=["POST"])
def lock_user(uid):
    u = find_user(uid)
    if u:
        if u["status"] == "Hoạt động":
            if is_last_active_admin(u):
                flash("Cần giữ lại ít nhất một quản trị viên đang hoạt động.", "warning")
            else:
                u["status"] = "Đã khóa"
                flash(f"Đã khóa tài khoản {u['name']}.", "success")
        else:
            u["status"] = "Hoạt động"
            flash(f"Đã mở khóa tài khoản {u['name']}.", "success")
    return redirect(url_for("admin_users"))


@app.route("/noi-bo/quan-tri/nguoi-dung/xoa/<uid>", methods=["POST"])
def delete_user(uid):
    u = find_user(uid)
    if u:
        if is_last_active_admin(u):
            flash("Cần giữ lại ít nhất một quản trị viên đang hoạt động.", "warning")
        else:
            USERS.remove(u)
            flash(f"Đã xóa tài khoản {u['name']}.", "success")
    return redirect(url_for("admin_users"))


# ---------------------------------------------------------------- quản trị: sản phẩm
def read_product_form(current=None):
    name = request.form.get("name", "").strip()
    sku = request.form.get("sku", "").strip()
    category = request.form.get("category", "").strip()
    if not name or not sku or not category:
        raise ValueError("Vui lòng nhập tên, mã SKU và danh mục.")
    if any(p is not current and p["sku"].lower() == sku.lower() for p in PRODUCTS):
        raise ValueError("Mã SKU đã tồn tại.")
    moq = parse_amount(request.form.get("moq"), "MOQ")
    stock = parse_amount(request.form.get("stock"), "Tồn kho")
    if moq < 1:
        raise ValueError("MOQ phải lớn hơn 0.")
    image = request.form.get("image", "").strip() or (current["image"] if current else DEFAULT_IMAGE)
    return name, sku, category, moq, stock, image


@app.route("/noi-bo/quan-tri/san-pham", methods=["GET", "POST"])
def admin_products():
    if request.method == "POST":
        try:
            name, sku, category, moq, stock, image = read_product_form()
            price = parse_amount(request.form.get("price"), "Giá bán")
            if price < 1:
                raise ValueError("Giá bán phải lớn hơn 0.")
            PRODUCTS.append({"id": max([p["id"] for p in PRODUCTS] or [0]) + 1, "name": name, "category": category, "sku": sku,
                             "image": image, "moq": moq, "stock": stock,
                             "status": "Đang kinh doanh" if stock >= moq else "Sắp hết hàng",
                             "tiers": [(moq, None, price)], "variants": ["Màu mặc định / M"]})
            flash("Thêm sản phẩm thành công.", "success")
        except ValueError as exc:
            flash(str(exc), "warning")
        return redirect(url_for("admin_products"))
    return render_template("admin_products.html", products=PRODUCTS, statuses=PRODUCT_STATUSES)


@app.route("/noi-bo/quan-tri/san-pham/sua/<int:pid>", methods=["POST"])
def edit_product(pid):
    p = find_product(pid)
    if not p:
        return redirect(url_for("admin_products"))
    try:
        name, sku, category, moq, stock, image = read_product_form(p)
        status = request.form.get("status", p["status"])
        if status not in PRODUCT_STATUSES:
            status = p["status"]
        if len(p["tiers"]) > 1 and p["tiers"][1][0] <= moq:
            raise ValueError("MOQ phải nhỏ hơn mốc số lượng của bậc giá tiếp theo.")
        froms = [moq] + [t[0] for t in p["tiers"][1:]]
        p["tiers"] = build_tiers(froms, [t[2] for t in p["tiers"]])
        p.update(name=name, sku=sku, category=category, moq=moq, stock=stock, image=image, status=status)
        flash("Đã cập nhật sản phẩm.", "success")
    except ValueError as exc:
        flash(str(exc), "warning")
    return redirect(url_for("admin_products"))


@app.route("/noi-bo/quan-tri/san-pham/xoa/<int:pid>", methods=["POST"])
def delete_product(pid):
    p = find_product(pid)
    if p:
        PRODUCTS.remove(p)
        cart.pop(pid, None)
        flash(f"Đã xóa sản phẩm {p['name']}.", "success")
    return redirect(url_for("admin_products"))


# ---------------------------------------------------------------- quản trị: bảng giá sỉ
@app.route("/noi-bo/quan-tri/bang-gia")
def admin_prices():
    return render_template("admin_prices.html", products=PRODUCTS)


@app.route("/noi-bo/quan-tri/bang-gia/sua/<int:pid>", methods=["POST"])
def edit_prices(pid):
    p = find_product(pid)
    if not p:
        return redirect(url_for("admin_prices"))
    try:
        moq = parse_amount(request.form.get("moq"), "MOQ")
        if moq < 1:
            raise ValueError("MOQ phải lớn hơn 0.")
        raw_from = request.form.getlist("from")
        raw_price = request.form.getlist("price")
        if not raw_price:
            raise ValueError("Cần ít nhất một bậc giá.")
        froms = [moq] + [parse_amount(v, "Mốc số lượng") for v in raw_from[1:]]
        prices = [parse_amount(v, "Đơn giá") for v in raw_price]
        if len(froms) != len(prices):
            raise ValueError("Dữ liệu bậc giá không hợp lệ.")
        if any(price < 1 for price in prices):
            raise ValueError("Đơn giá phải lớn hơn 0.")
        if any(b <= a for a, b in zip(froms, froms[1:])):
            raise ValueError("Mốc số lượng của các bậc phải tăng dần và không trùng nhau.")
        p["moq"] = moq
        p["tiers"] = build_tiers(froms, prices)
        flash(f"Đã cập nhật bảng giá sỉ của {p['name']}.", "success")
    except ValueError as exc:
        flash(str(exc), "warning")
    return redirect(url_for("admin_prices"))


# ---------------------------------------------------------------- quản trị: chính sách hạng
@app.route("/noi-bo/quan-tri/chinh-sach-hang", methods=["GET", "POST"])
def admin_tiers():
    if request.method == "POST":
        tier = next((t for t in TIERS if t["name"] == request.form.get("name")), None)
        try:
            if not tier:
                raise ValueError("Không tìm thấy hạng khách hàng.")
            discount = float(request.form.get("discount", "").replace(",", "."))
            if not 0 <= discount <= 100:
                raise ValueError("Chiết khấu phải nằm trong khoảng 0 – 100%.")
            tier.update(discount=int(discount) if discount == int(discount) else discount,
                        limit=parse_amount(request.form.get("limit"), "Hạn mức công nợ"),
                        days=parse_amount(request.form.get("days"), "Thời hạn nợ"),
                        threshold=parse_amount(request.form.get("threshold"), "Doanh số xét hạng"))
            flash("Đã cập nhật chính sách hạng.", "success")
        except ValueError as exc:
            msg = str(exc)
            flash("Chiết khấu phải là số hợp lệ." if msg.startswith("could not convert") else msg, "warning")
        return redirect(url_for("admin_tiers"))
    return render_template("admin_tiers.html", tiers=TIERS)


if __name__ == "__main__":
    app.run(debug=True)
