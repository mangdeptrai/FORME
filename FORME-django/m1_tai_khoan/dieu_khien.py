"""Điều khiển xác thực theo UC02, Hình 3.1."""
import logging
import re
import secrets

from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import connection, IntegrityError, transaction

from apigateway.quyen import TRANG_CHU, vai_tro_cua
from .models import NguoiDung, KhachHang, NhanVien
from .du_lieu import DuLieuDangKy, DuLieuNguoiDung, DuLieuLocNguoiDung
from .choices import VaiTroNhanVien
from m2_san_pham_gia_si.models import HangKhachHang


class LoiDangNhap(Exception):
    def __init__(self, thong_bao, so_lan_con_lai=None):
        super().__init__(thong_bao)
        self.so_lan_con_lai = so_lan_con_lai


class LoiTaiKhoan(Exception):
    def __init__(self, loi, goi_y_dang_nhap=False):
        super().__init__('Thông tin tài khoản chưa hợp lệ.')
        self.loi = loi
        self.goi_y_dang_nhap = goi_y_dang_nhap


class XacThucCtrl:
    def __init__(self, request):
        self.request = request

    def dangNhap(self, ten_dang_nhap, mat_khau):
        # UC02 b3–4, Hình 3.1 tt 4–8: khóa dòng gốc trong toàn bộ kiểm tra.
        loi = None
        so_lan_con_lai = None
        with transaction.atomic():
            nguoi_dung = NguoiDung.timTheoTen(ten_dang_nhap)
            if nguoi_dung is not None and nguoi_dung.kiemTraKhoa():
                # UC02 A2, tt 9–10: không so mật khẩu, không tăng đếm.
                loi = 'Tài khoản đang bị khóa, vui lòng liên hệ quản trị viên'
            elif nguoi_dung is None or not nguoi_dung.soKhopMatKhau(mat_khau):
                # UC02 A1, tt 11–13: commit bộ đếm trước khi báo lỗi ra view.
                loi = 'Thông tin đăng nhập không đúng.'
                if nguoi_dung is not None:
                    nguoi_dung.tangSoLanSai()
                    # Hình 6.1: số lần còn lại do Ctrl tính, không đặt trong view.
                    # Hình 3.1: lần sai thứ năm vẫn A1, kèm ghi chú khóa 15 phút.
                    # tangSoLanSai đưa đếm về 0 khi vừa áp dụng khóa tạm.
                    if nguoi_dung.so_lan_sai == 0:
                        so_lan_con_lai = 0
                        loi += ' Tài khoản bị khóa tạm 15 phút.'
                    else:
                        so_lan_con_lai = 5 - nguoi_dung.so_lan_sai
                        loi += (f' Bạn còn {so_lan_con_lai} lần thử trước khi tài khoản bị '
                                'khóa tạm 15 phút.')
            else:
                # UC02 b4–5, tt 14–16: đặt lại đếm, tạo phiên, ghi nhật ký.
                if vai_tro_cua(nguoi_dung) not in TRANG_CHU:
                    loi = 'Thông tin đăng nhập không đúng.'
                else:
                    nguoi_dung.so_lan_sai = 0
                    nguoi_dung.khoa_den = None
                    nguoi_dung.save(update_fields=['so_lan_sai', 'khoa_den', 'updated_at'])
                    self.taoPhien(nguoi_dung)
                    transaction.on_commit(lambda: self.ghiNhatKy(nguoi_dung))
        if loi:
            raise LoiDangNhap(loi, so_lan_con_lai)
        return nguoi_dung

    def taoPhien(self, nguoi_dung):
        # Hình 3.1 tt 14: login của Django; xoay id cả khi đăng nhập lại.
        self.request.session.cycle_key()
        login(self.request, nguoi_dung, backend='m1_tai_khoan.xac_thuc.XacThucTenEmailSdt')

    def ghiNhatKy(self, nguoi_dung):
        # UC02 b4, tt 14: không ghi dữ liệu nhập, mật khẩu hay hash.
        logging.getLogger('forme').info(
            'UC02 dang_nhap_thanh_cong nguoi_dung_id=%s vai_tro=%s',
            nguoi_dung.pk, vai_tro_cua(nguoi_dung),
        )

    def dangXuat(self):
        logout(self.request)

    def layFormDoiMatKhau(self):
        if not self.request.user.is_authenticated:
            raise PermissionDenied
        role = vai_tro_cua(self.request.user)
        return {'layout_tai_khoan': 'congkhachhang/layout.html' if role == 'KHACH_HANG' else 'trangquantri/layout.html',
                'trang_chu_tai_khoan': TRANG_CHU.get(role, '/'), 'man_hinh': 'Đổi mật khẩu'}

    def doiMatKhau(self, cu, moi, nhap_lai):
        # UC03 Bảng 2.4 b3–4 / A1: toàn bộ kiểm tra và lưu tại Ctrl.
        if not self.request.user.is_authenticated:
            raise PermissionDenied
        with transaction.atomic():
            user = NguoiDung.objects.select_for_update().get(pk=self.request.user.pk)
            if not user.soKhopMatKhau(cu):
                raise LoiTaiKhoan({'cu': ['Mật khẩu cũ không đúng.']})
            errors = {}
            if moi == cu:
                errors['moi'] = ['Mật khẩu mới phải khác mật khẩu cũ.']
            try:
                validate_password(moi, user=user)
            except ValidationError as exc:
                errors.setdefault('moi', []).extend(exc.messages)
            if moi != nhap_lai:
                errors['nhap_lai'] = ['Nhập lại mật khẩu mới chưa khớp.']
            if errors:
                raise LoiTaiKhoan(errors)
            user.set_password(moi)
            user.phai_doi_mat_khau = False
            user.save(update_fields=['password', 'phai_doi_mat_khau', 'updated_at'])
            # Django xoay session id, giữ hash phiên hiện tại; phiên khác sai hash sẽ bị hủy.
            update_session_auth_hash(self.request, user)
            return self.layFormDoiMatKhau()['trang_chu_tai_khoan']


class TaiKhoanCtrl:
    def __init__(self, nguoi_dung=None):
        self.nguoi_dung = nguoi_dung

    def _kiemQuyenQuanTri(self):
        if self.nguoi_dung is None or vai_tro_cua(self.nguoi_dung) != 'QUAN_TRI':
            raise PermissionDenied

    def dangKy(self, du_lieu):
        # UC01 Bảng 2.2 b3: kiểm nhập ở cả đầu vào Ctrl, không tin chỉ riêng form của view.
        form = DuLieuDangKy(du_lieu)
        if not form.is_valid():
            raise LoiTaiKhoan(dict(form.errors))
        values = dict(form.cleaned_data)
        password = values.pop('mat_khau')
        user = KhachHang(**values, trang_thai='HOAT_DONG', so_lan_sai=0,
                         phai_doi_mat_khau=False, khoa_den=None, ngay_xet_hang=None)
        try:
            validate_password(password, user=user)
        except ValidationError as exc:
            raise LoiTaiKhoan({'mat_khau': exc.messages}) from None
        try:
            with transaction.atomic():
                # UC01 b4: khóa cấp mã KH, không thêm sequence/bảng/cột ngoài lược đồ RPN3.
                with connection.cursor() as cursor:
                    cursor.execute('SELECT pg_advisory_xact_lock(%s)', [110001])
                errors = {}
                for field, label in [('ten_dang_nhap', 'Tên đăng nhập'), ('email', 'Email'), ('so_dien_thoai', 'Số điện thoại')]:
                    if NguoiDung.objects.filter(**{field: values[field]}).exists():
                        errors[field] = [f'{label} đã được sử dụng.' + (' Bạn có thể đăng nhập.' if field != 'ten_dang_nhap' else '')]
                if errors:
                    raise LoiTaiKhoan(errors, any(key in errors for key in ('email', 'so_dien_thoai')))
                try:
                    user.hang_khach_hang = HangKhachHang.objects.get(ma_hang='DONG')
                except HangKhachHang.DoesNotExist:
                    raise LoiTaiKhoan({'__all__': ['Chưa có hạng Đồng; cần cấu hình hạng trước khi đăng ký.']}) from None
                numbers = [int(ma[3:]) for ma in KhachHang.objects.values_list('ma_khach_hang', flat=True)
                           if re.fullmatch(r'KH-[0-9]+', ma)]
                user.ma_khach_hang = f'KH-{max(numbers, default=0) + 1:05d}'
                user.ma_so_thue = user.ma_so_thue or None
                user.set_password(password)
                # Kế thừa nhiều bảng: cùng transaction tạo NguoiDung và KhachHang.
                user.save()
                return user
        except IntegrityError as exc:
            name = getattr(getattr(exc.__cause__, 'diag', None), 'constraint_name', '')
            field = {'uq_nguoi_dung_ten_dang_nhap': 'ten_dang_nhap',
                     'uq_nguoi_dung_email': 'email', 'uq_nguoi_dung_so_dien_thoai': 'so_dien_thoai'}.get(name)
            if field:
                raise LoiTaiKhoan({field: ['Thông tin này đã được sử dụng.']}, field in ('email', 'so_dien_thoai')) from None
            raise LoiTaiKhoan({'__all__': ['Không tạo được tài khoản; dữ liệu đã được hoàn tác. Vui lòng thử lại.']}) from None

    def layDanhSachNguoiDung(self, bo_loc):
        # UC28 b1: chỉ hai bộ lọc vai trò/trạng thái.
        self._kiemQuyenQuanTri()
        form = DuLieuLocNguoiDung(bo_loc)
        if not form.is_valid():
            raise LoiTaiKhoan(dict(form.errors))
        role, state = form.cleaned_data['vai_tro'], form.cleaned_data['trang_thai']
        users = NguoiDung.objects.select_related('nhan_vien', 'khach_hang').order_by('pk')
        if role == 'KHACH_HANG':
            users = users.filter(khach_hang__isnull=False)
        elif role:
            users = users.filter(nhan_vien__vai_tro=role)
        if state:
            users = users.filter(trang_thai=state)
        labels = dict(VaiTroNhanVien.choices)
        return [{'nguoi_dung': user, 'vai_tro': labels.get(vai_tro_cua(user), 'Khách hàng')}
                for user in users]

    def layFormNguoiDung(self, nguoi_dung_id=None):
        self._kiemQuyenQuanTri()
        if nguoi_dung_id is None:
            return {'doi_tuong': None, 'la_nhan_vien': True, 'initial': {'trang_thai': 'HOAT_DONG'}}
        user = NguoiDung.objects.select_related('nhan_vien', 'khach_hang').get(pk=nguoi_dung_id)
        staff = hasattr(user, 'nhan_vien')
        values = {name: getattr(user, name) for name in ('ten_dang_nhap', 'ho_ten', 'email', 'so_dien_thoai', 'trang_thai')}
        if staff:
            values['vai_tro'] = user.nhan_vien.vai_tro
        return {'doi_tuong': user, 'la_nhan_vien': staff, 'initial': values}

    @staticmethod
    def _kiemTachNhiem(vai_tro):
        # UC28 b4/A1: UC21 BAN_HANG lập/KE_TOAN duyệt; UC18 KHO lập/KE_TOAN duyệt.
        # Một enum không thể có cả hai quyền; vẫn giữ guard cho dữ liệu đầu vào sai/đa vai trò.
        roles = set(vai_tro) if isinstance(vai_tro, (list, tuple, set)) else {vai_tro}
        if 'KE_TOAN' in roles and roles.intersection({'BAN_HANG', 'KHO'}):
            raise LoiTaiKhoan({'vai_tro': ['Không được đồng thời có quyền lập và duyệt hoàn tiền hoặc kiểm kê.']})
        if not isinstance(vai_tro, str) or vai_tro not in VaiTroNhanVien.values:
            raise LoiTaiKhoan({'vai_tro': ['Chỉ chọn một vai trò nhân viên hợp lệ.']})

    def luuNhanVien(self, du_lieu, nguoi_dung_id=None):
        return self._luuNguoiDung(du_lieu, nguoi_dung_id)

    def khoaTaiKhoan(self, nguoi_dung_id, khoa=True):
        return self._luuNguoiDung({'trang_thai': 'BI_KHOA' if khoa else 'HOAT_DONG'}, nguoi_dung_id, chi_trang_thai=True)

    def _luuNguoiDung(self, du_lieu, nguoi_dung_id, chi_trang_thai=False):
        self._kiemQuyenQuanTri()
        try:
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute('SELECT pg_advisory_xact_lock(%s)', [120001])
                # Kiểm lại quyền trong khóa, kể cả khi quyền bị đổi từ một yêu cầu khác.
                if not NhanVien.objects.filter(pk=self.nguoi_dung.pk, vai_tro='QUAN_TRI', trang_thai='HOAT_DONG').exists():
                    raise PermissionDenied
                if nguoi_dung_id is None:
                    user, staff, old_role, old_state = None, True, '', ''
                else:
                    user = NguoiDung.objects.select_for_update().get(pk=nguoi_dung_id)
                    staff = NhanVien.objects.filter(pk=user.pk).exists()
                    old_role = NhanVien.objects.get(pk=user.pk).vai_tro if staff else 'KHACH_HANG'
                    old_state = user.trang_thai
                if chi_trang_thai:
                    values = {field: getattr(user, field) for field in ('ten_dang_nhap', 'ho_ten', 'email', 'so_dien_thoai')}
                    values.update(vai_tro=old_role if staff else '', trang_thai=du_lieu['trang_thai'])
                else:
                    values = dict(du_lieu)
                if staff:
                    self._kiemTachNhiem(values.get('vai_tro'))
                elif values.get('vai_tro'):
                    raise LoiTaiKhoan({'vai_tro': ['Tài khoản khách hàng giữ hồ sơ KhachHang; không gán vai trò nhân viên.']})
                form = DuLieuNguoiDung(values)
                if not form.is_valid():
                    raise LoiTaiKhoan(dict(form.errors))
                values = form.cleaned_data
                new_role = values['vai_tro'] if staff else 'KHACH_HANG'
                new_state = values['trang_thai']
                # UC28 A2: tự khóa hoặc bỏ QTV cuối cùng còn hoạt động đều bị chặn.
                if user and user.pk == self.nguoi_dung.pk and new_state == 'BI_KHOA':
                    raise LoiTaiKhoan({'trang_thai': ['Không được tự khóa tài khoản của mình.']})
                if user and old_role == 'QUAN_TRI' and old_state == 'HOAT_DONG' and (new_role != 'QUAN_TRI' or new_state != 'HOAT_DONG'):
                    if not NhanVien.objects.filter(vai_tro='QUAN_TRI', trang_thai='HOAT_DONG').exclude(pk=user.pk).exists():
                        raise LoiTaiKhoan({'vai_tro': ['Không được gỡ hoặc khóa Quản trị viên cuối cùng còn hoạt động.']})
                errors = {}
                for field in ('ten_dang_nhap', 'email', 'so_dien_thoai'):
                    if values[field] and NguoiDung.objects.filter(**{field: values[field]}).exclude(pk=user.pk if user else None).exists():
                        errors[field] = ['Thông tin này đã được sử dụng.']
                if errors:
                    raise LoiTaiKhoan(errors)
                temporary = None
                if user is None:
                    numbers = [int(ma[3:]) for ma in NhanVien.objects.values_list('ma_nhan_vien', flat=True)
                               if re.fullmatch(r'NV-[0-9]+', ma)]
                    user = NhanVien(ma_nhan_vien=f'NV-{max(numbers, default=0)+1:05d}',
                                    vai_tro=new_role, so_lan_sai=0, khoa_den=None, phai_doi_mat_khau=True)
                    # Sinh trong bộ nhớ, chỉ trả về đúng response tạo; không session/messages/log.
                    while True:
                        temporary = secrets.token_urlsafe(18)
                        try:
                            validate_password(temporary, user=user)
                            break
                        except ValidationError:
                            continue
                    user.set_password(temporary)
                for field in ('ten_dang_nhap', 'ho_ten', 'email', 'so_dien_thoai', 'trang_thai'):
                    setattr(user, field, values[field] or None if field in ('email', 'so_dien_thoai') else values[field])
                user.save()
                if staff and not isinstance(user, NhanVien):
                    NhanVien.objects.filter(pk=user.pk).update(vai_tro=new_role)
                actor_id, user_id = self.nguoi_dung.pk, user.pk
                transaction.on_commit(lambda: logging.getLogger('forme').info(
                    'UC28 nguoi_thuc_hien_id=%s doi_tuong_id=%s vai_tro=%s -> %s trang_thai=%s -> %s',
                    actor_id, user_id, old_role, new_role, old_state, new_state))
                return {'nguoi_dung_id': user_id, 'mat_khau_tam': temporary,
                        'trang_chu': TRANG_CHU.get(new_role, '/') if actor_id == user_id else None}
        except IntegrityError:
            raise LoiTaiKhoan({'__all__': ['Thông tin tài khoản bị trùng hoặc không hợp lệ; đã hoàn tác.']}) from None
