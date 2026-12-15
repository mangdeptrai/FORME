"""UC25 Bảng 2.6 (không có biểu đồ tuần tự); các phương thức bổ sung docs/07."""
import logging
import re
import shutil
import unicodedata
import uuid
import warnings
from io import BytesIO
from pathlib import Path

from PIL import Image, UnidentifiedImageError
from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from apigateway.quyen import vai_tro_cua
from m4_kho_giao_hang.models import TonKho
from m1_tai_khoan.models import KhachHang, LichSuHang
from .models import DanhMuc, SanPham, BienThe, BacGiaSi, HangKhachHang, ChinhSachHang

log = logging.getLogger('forme')


class LoiDuLieuSanPham(Exception):
    def __init__(self, loi=None, bien_the=None):
        super().__init__('Dữ liệu chưa hợp lệ.')
        self.loi = loi or {}
        self.bien_the = bien_the or {}


class LoiBangGia(Exception):
    def __init__(self, loi=None, bac_gia=None):
        super().__init__('Bảng giá chưa hợp lệ.')
        self.loi = loi or {}
        self.bac_gia = bac_gia or {}


class CanhBaoGiaTang(Exception):
    def __init__(self, cac_dong):
        super().__init__('Đơn giá bậc cao lớn hơn bậc thấp; cần QTV xác nhận nếu có chủ đích.')
        self.cac_dong = cac_dong


class SanPhamGiaSiCtrl:
    def __init__(self, nguoi_dung):
        self.nguoi_dung = nguoi_dung

    def _kiemQuyen(self):
        # UC25 tiên quyết / Bảng 6.1: kiểm cả tại Ctrl, độc lập mixin.
        if vai_tro_cua(self.nguoi_dung) != 'QUAN_TRI':
            raise PermissionDenied

    @staticmethod
    def _kiemModel(obj):
        try:
            obj.full_clean(validate_unique=False, validate_constraints=False)
        except ValidationError as exc:
            raise LoiDuLieuSanPham(exc.message_dict) from None

    @staticmethod
    def _coPhatSinh(bien_the):
        # UC25 A2: đơn/phiếu kho, và mọi tham chiếu PROTECT khác; tồn 0 không là phát sinh.
        return any(rel.related_model._default_manager.filter(**{rel.field.name: bien_the}).exists()
                   for rel in BienThe._meta.related_objects if rel.related_model is not TonKho)

    @classmethod
    def _xoaDuoc(cls, bien_the):
        if cls._coPhatSinh(bien_the):
            return False
        ton = TonKho.objects.filter(bien_the=bien_the).first()
        return ton is None or (ton.ton_thuc_te == 0 and ton.ton_da_giu == 0 and ton.gia_von_binh_quan == 0)

    def layTrangSanPham(self):
        # UC25 b1: chỉ danh sách, không tìm kiếm/lọc thêm.
        self._kiemQuyen()
        return {
            'cac_san_pham': list(SanPham.objects.select_related('danh_muc').order_by('ma_san_pham')),
            'cac_danh_muc': [{'doi_tuong': dm, 'co_the_xoa': not SanPham.objects.filter(danh_muc=dm).exists()}
                             for dm in DanhMuc.objects.order_by('ma_danh_muc')],
        }

    def layFormSanPham(self, san_pham_id=None):
        self._kiemQuyen()
        if san_pham_id is None:
            return {'san_pham': None, 'cac_bien_the': [], 'co_the_xoa': False,
                    'co_bang_gia': False, 'cac_anh': []}
        sp = SanPham.objects.select_related('danh_muc').get(pk=san_pham_id)
        variants = list(BienThe.objects.filter(san_pham=sp).order_by('pk'))
        for bt in variants:
            bt.co_the_xoa = self._xoaDuoc(bt)
        folder = self._thuMuc(sp.duong_dan_anh) if sp.duong_dan_anh else None
        photos = [p.relative_to(Path(settings.MEDIA_ROOT)).as_posix() for p in sorted(folder.iterdir())
                  if p.is_file() and p.suffix.lower() in {'.jpg', '.png', '.webp'}] if folder and folder.exists() else []
        return {'san_pham': sp, 'cac_bien_the': variants,
                'co_the_xoa': all(bt.co_the_xoa for bt in variants),
                'co_bang_gia': BacGiaSi.objects.filter(san_pham=sp, ngay_hieu_luc__lte=timezone.localdate()).exists(),
                'cac_anh': photos, 'media_url': settings.MEDIA_URL}

    def luuDanhMuc(self, du_lieu, danh_muc_id=None):
        # UC25 b1, b4–5 / A1: khóa, kiểm mã rồi lưu một transaction.
        self._kiemQuyen()
        with transaction.atomic():
            dm = DanhMuc.objects.select_for_update().get(pk=danh_muc_id) if danh_muc_id else DanhMuc()
            for key in ('ma_danh_muc', 'ten_danh_muc', 'trang_thai'):
                setattr(dm, key, du_lieu.get(key, ''))
            self._kiemModel(dm)
            if DanhMuc.objects.filter(ma_danh_muc=dm.ma_danh_muc).exclude(pk=dm.pk).exists():
                raise LoiDuLieuSanPham({'ma_danh_muc': ['Mã danh mục đã tồn tại.']})
            try:
                with transaction.atomic():
                    dm.save()
            except IntegrityError:
                raise LoiDuLieuSanPham({'ma_danh_muc': ['Mã danh mục đã tồn tại.']}) from None
            return dm

    def goiYSku(self, ma_san_pham, mau_sac, kich_thuoc):
        # UC25 b3: gợi ý, QTV được sửa; không gọi là quy tắc mã bắt buộc của RPN3.
        self._kiemQuyen()
        def ascii_code(value):
            value = unicodedata.normalize('NFKD', value.replace('Đ', 'D').replace('đ', 'd'))
            value = value.encode('ascii', 'ignore').decode().upper()
            return re.sub(r'[^A-Z0-9]+', '-', value).strip('-')
        return '-'.join(ascii_code(v) for v in (ma_san_pham, mau_sac, kich_thuoc))[:30]

    def _luuBienThe(self, sp, rows):
        errors, prepared, skus, combos, ids = {}, [], {}, {}, set()
        for i, row in enumerate(rows):
            if not row:
                continue
            if row.get('id') is not None and row['id'] in ids:
                raise LoiDuLieuSanPham(bien_the={i: {'__all__': ['Biến thể xuất hiện hai lần trong biểu mẫu.']}})
            if row.get('id') is not None:
                ids.add(row['id'])
            bt = BienThe.objects.select_for_update().get(pk=row['id'], san_pham=sp) if row.get('id') else BienThe(san_pham=sp)
            bt.mau_sac = row.get('mau_sac', '').strip()
            bt.kich_thuoc = row.get('kich_thuoc', '').strip()
            bt.sku = row.get('sku', '').strip() or self.goiYSku(sp.ma_san_pham, bt.mau_sac, bt.kich_thuoc)
            bt.trang_thai = row.get('trang_thai', '')
            field_errors = {}
            try:
                self._kiemModel(bt)
            except LoiDuLieuSanPham as exc:
                field_errors.update(exc.loi)
            if bt.sku in skus or BienThe.objects.filter(sku=bt.sku).exclude(pk=bt.pk).exists():
                field_errors['sku'] = ['SKU đã tồn tại.']
            combo = (bt.mau_sac, bt.kich_thuoc)
            if combo in combos or BienThe.objects.filter(san_pham=sp, mau_sac=bt.mau_sac, kich_thuoc=bt.kich_thuoc).exclude(pk=bt.pk).exists():
                field_errors['mau_sac'] = ['Tổ hợp màu – kích thước đã tồn tại trong sản phẩm.']
                field_errors['kich_thuoc'] = field_errors['mau_sac']
            skus[bt.sku], combos[combo] = i, i
            if field_errors:
                errors[i] = field_errors
            prepared.append((i, bt))
        if errors:
            raise LoiDuLieuSanPham(bien_the=errors)
        for i, bt in prepared:
            moi = bt.pk is None
            try:
                with transaction.atomic():
                    bt.save()
                    if moi:
                        # UC25 b5, BR01: mỗi biến thể mới có tồn 0/0, giá vốn 0.
                        TonKho.objects.create(bien_the=bt, ton_thuc_te=0, ton_da_giu=0, gia_von_binh_quan=0)
            except IntegrityError as exc:
                name = getattr(getattr(exc.__cause__, 'diag', None), 'constraint_name', '')
                field = 'sku' if name == 'uq_bien_the_sku' else 'mau_sac'
                raise LoiDuLieuSanPham(bien_the={i: {field: ['SKU hoặc tổ hợp màu – kích thước đã tồn tại.']}}) from None
        return [bt for _, bt in prepared]

    @staticmethod
    def _thuMuc(relative):
        root = Path(settings.MEDIA_ROOT).resolve()
        folder = (root / relative).resolve()
        if not folder.is_relative_to(root / 'san_pham') or folder == root / 'san_pham':
            raise LoiDuLieuSanPham({'anh': ['Đường dẫn thư mục ảnh không hợp lệ.']})
        return folder

    @staticmethod
    def _kiemAnh(anh):
        if anh is None:
            return None
        if anh.size > settings.GIOI_HAN_ANH_SAN_PHAM:
            raise LoiDuLieuSanPham({'anh': ['Ảnh vượt quá 5 MiB.']})
        try:
            with warnings.catch_warnings():
                warnings.simplefilter('error', Image.DecompressionBombWarning)
                anh.seek(0)
                with Image.open(anh) as img:
                    fmt = img.format
                    if fmt not in {'JPEG', 'PNG', 'WEBP'}:
                        raise ValueError
                    img.verify()
                anh.seek(0)
                with Image.open(anh) as img:
                    img.load()
                    output = BytesIO()
                    img.save(output, format=fmt)
            data = output.getvalue()
            if len(data) > settings.GIOI_HAN_ANH_SAN_PHAM:
                raise LoiDuLieuSanPham({'anh': ['Ảnh sau kiểm định vượt quá 5 MiB.']})
            return data, {'JPEG': '.jpg', 'PNG': '.png', 'WEBP': '.webp'}[fmt]
        except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning):
            raise LoiDuLieuSanPham({'anh': ['Ảnh không hợp lệ. Chỉ nhận ảnh JPEG, PNG hoặc WebP.']}) from None

    @classmethod
    def _donThuMucAnh(cls, relative):
        # Đường dẫn được resolve/kiểm trong MEDIA_ROOT/san_pham trước mọi xóa.
        # Chỉ xóa file ảnh trong đúng thư mục sản phẩm, không xóa đệ quy.
        folder = cls._thuMuc(relative)
        if folder.exists():
            for path in folder.iterdir():
                if path.is_file() and path.suffix.lower() in {'.jpg', '.png', '.webp'}:
                    path.unlink()
            if not any(folder.iterdir()):
                folder.rmdir()

    def luuSanPham(self, du_lieu, cac_bien_the=(), san_pham_id=None, anh=None):
        # UC25 b2–5 / A1: sản phẩm + các biến thể + tồn mới cùng một transaction.
        self._kiemQuyen()
        image_data = self._kiemAnh(anh)
        written = []
        try:
            with transaction.atomic():
                sp = SanPham.objects.select_for_update().get(pk=san_pham_id) if san_pham_id else SanPham(moq=None)
                old_dir = sp.duong_dan_anh
                for key in ('ma_san_pham', 'ten_san_pham', 'danh_muc', 'mo_ta', 'trang_thai'):
                    setattr(sp, key, du_lieu.get(key))
                if not sp.ma_san_pham or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,19}', sp.ma_san_pham):
                    raise LoiDuLieuSanPham({'ma_san_pham': ['Mã chỉ gồm chữ Latin, số, dấu - hoặc _; tối đa 20 ký tự.']})
                self._kiemModel(sp)
                if SanPham.objects.filter(ma_san_pham=sp.ma_san_pham).exclude(pk=sp.pk).exists():
                    raise LoiDuLieuSanPham({'ma_san_pham': ['Mã sản phẩm đã tồn tại.']})
                try:
                    with transaction.atomic():
                        sp.save()
                except IntegrityError:
                    raise LoiDuLieuSanPham({'ma_san_pham': ['Mã sản phẩm đã tồn tại.']}) from None
                self._luuBienThe(sp, cac_bien_the)
                target_relative = f'san_pham/{sp.ma_san_pham}/'
                if image_data or (old_dir and old_dir != target_relative):
                    folder = self._thuMuc(target_relative)
                    folder.mkdir(parents=True, exist_ok=True)
                    if old_dir and old_dir != target_relative:
                        old_folder = self._thuMuc(old_dir)
                        if old_folder.exists():
                            for source in old_folder.iterdir():
                                if source.is_file() and source.suffix.lower() in {'.jpg', '.png', '.webp'}:
                                    target = folder / (uuid.uuid4().hex + source.suffix.lower())
                                    written.append(target)
                                    shutil.copyfile(source, target)
                    if image_data:
                        target = folder / (uuid.uuid4().hex + image_data[1])
                        written.append(target)
                        target.write_bytes(image_data[0])
                    sp.duong_dan_anh = target_relative
                    sp.save(update_fields=['duong_dan_anh'])
                    if old_dir and old_dir != target_relative:
                        transaction.on_commit(lambda: self._donThuMucAnh(old_dir), robust=True)
                return sp
        except Exception:
            # Chỉ gỡ các file do chính lần lưu thất bại vừa tạo, không xóa thư mục đệ quy.
            for path in written:
                path.unlink(missing_ok=True)
            raise

    def luuBienThe(self, san_pham_id, du_lieu, bien_the_id=None):
        self._kiemQuyen()
        with transaction.atomic():
            sp = SanPham.objects.select_for_update().get(pk=san_pham_id)
            return self._luuBienThe(sp, [{**du_lieu, 'id': bien_the_id}])[0]

    def xoaDanhMuc(self, danh_muc_id):
        self._kiemQuyen()
        with transaction.atomic():
            dm = DanhMuc.objects.select_for_update().get(pk=danh_muc_id)
            if SanPham.objects.filter(danh_muc=dm).exists():
                raise LoiDuLieuSanPham({'__all__': ['Danh mục còn sản phẩm, không được xóa.']})
            dm.delete()

    def _xoaBienThe(self, bt):
        list(TonKho.objects.select_for_update().filter(bien_the=bt))
        if not self._xoaDuoc(bt):
            raise LoiDuLieuSanPham({'__all__': ['Đã phát sinh đơn hoặc phiếu kho; không được xóa, chỉ chuyển Ngừng bán.']})
        TonKho.objects.filter(bien_the=bt).delete()
        bt.delete()

    def xoaBienThe(self, bien_the_id):
        # UC25 A2: khóa sản phẩm rồi biến thể trước khi kiểm và xóa tồn 0.
        self._kiemQuyen()
        with transaction.atomic():
            ref = BienThe.objects.get(pk=bien_the_id)
            SanPham.objects.select_for_update().get(pk=ref.san_pham_id)
            bt = BienThe.objects.select_for_update().get(pk=bien_the_id)
            self._xoaBienThe(bt)

    def xoaSanPham(self, san_pham_id):
        # UC25 A2: không xóa bất kỳ phần nào nếu một biến thể đã phát sinh.
        self._kiemQuyen()
        with transaction.atomic():
            sp = SanPham.objects.select_for_update().get(pk=san_pham_id)
            variants = list(BienThe.objects.select_for_update().filter(san_pham=sp).order_by('pk'))
            if not all(self._xoaDuoc(bt) for bt in variants):
                raise LoiDuLieuSanPham({'__all__': ['Đã phát sinh đơn hoặc phiếu kho; không được xóa, chỉ chuyển Ngừng bán.']})
            for bt in variants:
                self._xoaBienThe(bt)
            BacGiaSi.objects.filter(san_pham=sp).delete()
            old_dir = sp.duong_dan_anh
            sp.delete()
            if old_dir:
                transaction.on_commit(lambda: self._donThuMucAnh(old_dir), robust=True)

    def ngungBan(self, san_pham_id=None, bien_the_id=None):
        self._kiemQuyen()
        with transaction.atomic():
            if bien_the_id is not None:
                ref = BienThe.objects.get(pk=bien_the_id)
                SanPham.objects.select_for_update().get(pk=ref.san_pham_id)
                obj = BienThe.objects.select_for_update().get(pk=bien_the_id)
            else:
                obj = SanPham.objects.select_for_update().get(pk=san_pham_id)
            obj.trang_thai = 'NGUNG_BAN'
            obj.save(update_fields=['trang_thai'])

    def layDanhSachBangGia(self):
        # UC26 kích hoạt: QTV chọn Giá sỉ của một sản phẩm đã tồn tại.
        self._kiemQuyen()
        return list(SanPham.objects.order_by('ma_san_pham'))

    def layBangGia(self, san_pham_id):
        # UC26 b1: hiện hành, đã lên lịch và lịch sử chỉ đọc.
        self._kiemQuyen()
        sp = SanPham.objects.get(pk=san_pham_id)
        today = timezone.localdate()
        groups = {}
        for row in BacGiaSi.objects.filter(san_pham=sp).order_by('-ngay_hieu_luc', 'so_luong_tu'):
            groups.setdefault(row.ngay_hieu_luc, []).append(row)
        current_date = max((date for date in groups if date <= today), default=None)
        versions = [{'ngay': date, 'moq': rows[0].so_luong_tu, 'cac_bac': rows,
                     'hien_hanh': date == current_date, 'da_len_lich': date > today}
                    for date, rows in groups.items()]
        return {'san_pham': sp, 'cac_phien_ban': versions,
                'phien_ban_hien_hanh': next((v for v in versions if v['hien_hanh']), None)}

    def taoPhienBanBangGia(self, san_pham_id, moq, ngay_hieu_luc, cac_bac, xac_nhan_gia_tang=False):
        # UC26 b2–4, A1–A3 (Bảng 2.7; không có số thông điệp tuần tự).
        self._kiemQuyen()
        current_index = 0
        try:
            with transaction.atomic():
                # Cùng sản phẩm: tuần tự hóa tạo/thay thế phiên bản và cập nhật bản sao MOQ.
                sp = SanPham.objects.select_for_update().get(pk=san_pham_id)
                today = timezone.localdate()
                if ngay_hieu_luc < today:
                    raise LoiBangGia({'ngay_hieu_luc': ['Ngày hiệu lực không được trước hôm nay.']})
                if moq is None or moq <= 0:
                    raise LoiBangGia({'moq': ['MOQ phải lớn hơn 0.']})
                prepared, errors = [], {}
                for i, row in enumerate(cac_bac):
                    if not row:
                        continue
                    obj = BacGiaSi(san_pham=sp, ngay_hieu_luc=ngay_hieu_luc,
                                   so_luong_tu=row.get('so_luong_tu'), so_luong_den=row.get('so_luong_den'),
                                   don_gia=row.get('don_gia'))
                    try:
                        self._kiemModel(obj)
                    except LoiDuLieuSanPham as exc:
                        errors[i] = exc.loi
                        continue
                    field_errors = {}
                    if obj.so_luong_tu <= 0:
                        field_errors['so_luong_tu'] = ['Số lượng từ phải lớn hơn 0.']
                    if obj.so_luong_den is not None and obj.so_luong_den < obj.so_luong_tu:
                        field_errors['so_luong_den'] = ['Đến phải lớn hơn hoặc bằng Từ.']
                    if obj.don_gia <= 0:
                        field_errors['don_gia'] = ['Đơn giá phải lớn hơn 0.']
                    if field_errors:
                        errors[i] = field_errors
                    prepared.append((i, obj))
                if errors:
                    raise LoiBangGia(bac_gia=errors)
                if not prepared:
                    raise LoiBangGia({'__all__': ['Cần ít nhất một bậc giá.']})
                # Không áp đặt thứ tự nhập; chuẩn hóa theo Từ, giữ chỉ số dòng để báo A1/A2.
                prepared.sort(key=lambda pair: pair[1].so_luong_tu)
                first_i, first = prepared[0]
                if first.so_luong_tu != moq:
                    errors[first_i] = {'so_luong_tu': ['Bậc đầu tiên phải bắt đầu đúng bằng MOQ.']}
                warnings_rows = []
                for (prev_i, prev), (i, obj) in zip(prepared, prepared[1:]):
                    if prev.so_luong_den is None or obj.so_luong_tu <= prev.so_luong_den:
                        errors.setdefault(i, {})['so_luong_tu'] = ['Khoảng số lượng chồng lấn với bậc trước.']
                    elif obj.so_luong_tu != prev.so_luong_den + 1:
                        errors.setdefault(i, {})['so_luong_tu'] = ['Các bậc phải liên tục, không được bỏ trống khoảng.']
                    if obj.don_gia > prev.don_gia:
                        warnings_rows.append(i)
                if errors:
                    raise LoiBangGia(bac_gia=errors)
                same_date = BacGiaSi.objects.filter(san_pham=sp, ngay_hieu_luc=ngay_hieu_luc)
                if ngay_hieu_luc <= today and same_date.exists():
                    raise LoiBangGia({'ngay_hieu_luc': ['Phiên bản đã có hiệu lực không được sửa. Hãy tạo phiên bản ngày mới.']})
                # UC26 A2: cảnh báo không ghi, QTV xác nhận mới tiếp tục; vẫn kiểm lại toàn bộ.
                if warnings_rows and not xac_nhan_gia_tang:
                    raise CanhBaoGiaTang(warnings_rows)
                # UC26 A3: chỉ thay phiên bản lên lịch cùng ngày (> hôm nay).
                if ngay_hieu_luc > today:
                    same_date.delete()
                for i, obj in prepared:
                    current_index = i
                    BacGiaSi.objects.create(san_pham=sp, ngay_hieu_luc=ngay_hieu_luc,
                        so_luong_tu=obj.so_luong_tu, so_luong_den=obj.so_luong_den, don_gia=obj.don_gia)
                # Bản sao hiển thị theo UC26; mọi phép kiểm MOQ/tra giá dùng cùng phiên bản bậc.
                sp.moq = moq
                sp.save(update_fields=['moq'])
                return sp
        except IntegrityError:
            # Ngoại lệ thoát atomic trước khi chuyển sang A1: hoàn tác cả A3 và cache MOQ.
            raise LoiBangGia(bac_gia={current_index: {
                'so_luong_tu': ['Không lưu được dòng do ràng buộc CSDL (trùng hoặc chồng lấn bậc giá). Kiểm tra lại phiên bản.']}}) from None

    def layChinhSachHang(self):
        # UC27 b1: đúng thứ tự Đồng/Bạc/Vàng, lấy phiên bản hôm nay.
        self._kiemQuyen()
        today = timezone.localdate()
        ranks = {h.ma_hang: h for h in HangKhachHang.objects.all()}
        return [{'hang': ranks[ma], 'chinh_sach': ranks[ma].chinhSachHieuLuc(today)}
                for ma in ('DONG', 'BAC', 'VANG') if ma in ranks]

    def taoPhienBanChinhSach(self, du_lieu):
        # UC27 b2–4/A1; quy tắc hạng kề đã chốt tại GIAO-VIEC, docs/07 7.6.
        self._kiemQuyen()
        try:
            with transaction.atomic():
                ranks = {h.ma_hang: h for h in HangKhachHang.objects.select_for_update().order_by('pk')}
                if any(ma not in ranks for ma in ('DONG', 'BAC', 'VANG')):
                    raise LoiDuLieuSanPham({'__all__': ['Cần có đủ ba hạng Đồng, Bạc, Vàng.']})
                hang = next((h for h in ranks.values() if h.pk == du_lieu['hang'].pk), None)
                if hang is None or hang.ma_hang not in ('DONG', 'BAC', 'VANG'):
                    raise LoiDuLieuSanPham({'hang': ['Hạng không hợp lệ.']})
                date = du_lieu['ngay_hieu_luc']
                if date < timezone.localdate():
                    raise LoiDuLieuSanPham({'ngay_hieu_luc': ['Ngày hiệu lực không được trước hôm nay.']})
                idx = ('DONG', 'BAC', 'VANG').index(hang.ma_hang)
                lower = ranks[('DONG', 'BAC', 'VANG')[idx-1]] if idx else None
                upper = ranks[('DONG', 'BAC', 'VANG')[idx+1]] if idx < 2 else None
                low_policy = lower.chinhSachHieuLuc(date) if lower else None
                high_policy = upper.chinhSachHieuLuc(date) if upper else None
                if (lower and low_policy is None) or (upper and high_policy is None):
                    raise LoiDuLieuSanPham({'ngay_hieu_luc': ['Hạng kề chưa có chính sách hiệu lực tại ngày này.']})
                threshold = du_lieu['nguong_tu']
                if hang.ma_hang == 'DONG' and threshold != 0:
                    raise LoiDuLieuSanPham({'nguong_tu': ['Hạng Đồng luôn có Ngưỡng từ bằng 0.']})
                if ((low_policy and threshold <= low_policy.nguong_tu)
                        or (high_policy and threshold >= high_policy.nguong_tu)):
                    raise LoiDuLieuSanPham({'nguong_tu': ['Ngưỡng từ phải nằm giữa ngưỡng từ của hai hạng kề, không chồng lấn.']})
                new = ChinhSachHang(hang_khach_hang=hang, nguong_tu=threshold,
                    nguong_den=high_policy.nguong_tu if high_policy else None,
                    ty_le_chiet_khau=du_lieu['ty_le_chiet_khau'], han_muc=du_lieu['han_muc'],
                    so_ngay_no=du_lieu['so_ngay_no'], ngay_hieu_luc=date)
                self._kiemModel(new)
                # Các CHECK sẵn có ở 5.4; không thêm ràng buộc mới.
                errors = {}
                if not 0 <= new.ty_le_chiet_khau <= 100:
                    errors['ty_le_chiet_khau'] = ['Chiết khấu phải trong 0–100%.']
                if new.han_muc < 0:
                    errors['han_muc'] = ['Hạn mức không được âm.']
                if new.so_ngay_no < 0:
                    errors['so_ngay_no'] = ['Thời hạn nợ không được âm.']
                if errors:
                    raise LoiDuLieuSanPham(errors)
                new.save()
                companion = None
                if low_policy and low_policy.nguong_den != threshold:
                    ChinhSachHang.objects.create(hang_khach_hang=lower, nguong_tu=low_policy.nguong_tu,
                        nguong_den=threshold, ty_le_chiet_khau=low_policy.ty_le_chiet_khau,
                        han_muc=low_policy.han_muc, so_ngay_no=low_policy.so_ngay_no, ngay_hieu_luc=date)
                    companion = lower.ten_hang
                return {'chinh_sach': new, 'hang_kem': companion}
        except IntegrityError:
            raise LoiDuLieuSanPham({'__all__': ['Không lưu được phiên bản chính sách; dữ liệu đã hoàn tác. Vui lòng thử lại.']}) from None

    def layLichSuXetHang(self):
        # UC27 b5: chỉ đọc lịch sử; không triển khai tác vụ định kỳ trong lát 1.5.
        self._kiemQuyen()
        return list(LichSuHang.objects.select_related('khach_hang', 'hang_cu', 'hang_moi', 'nguoi_thuc_hien').order_by('-thoi_diem', '-pk'))

    def dieuChinhHangThuCong(self, khach_hang_id, hang_moi_id, ly_do):
        # UC27 A2: lý do bắt buộc, một lịch sử trong cùng transaction; đơn cũ không sửa.
        self._kiemQuyen()
        reason = (ly_do or '').strip()
        if not reason or len(reason) > 255:
            raise LoiDuLieuSanPham({'ly_do': ['Nhập lý do điều chỉnh, tối đa 255 ký tự.']})
        with transaction.atomic():
            khach = KhachHang.objects.select_for_update().get(pk=khach_hang_id)
            hang = HangKhachHang.objects.get(pk=hang_moi_id)
            history = LichSuHang.objects.create(khach_hang=khach, hang_cu=khach.hang_khach_hang,
                hang_moi=hang, thoi_diem=timezone.now(), ly_do=reason, nguoi_thuc_hien=self.nguoi_dung)
            khach.hang_khach_hang = hang
            khach.ngay_xet_hang = timezone.localdate()
            khach.save(update_fields=['hang_khach_hang', 'ngay_xet_hang', 'updated_at'])
            return history

    # ------------------------------------------------------------------ TacVuDinhKy xét hạng (UC27 b5, BR04)
    @staticmethod
    def _bacHang(ngay):
        # Chính sách hiệu lực tại `ngay` của ba hạng, sắp theo ngưỡng từ thấp đến cao.
        cac = []
        for h in HangKhachHang.objects.all():
            cs = h.chinhSachHieuLuc(ngay)
            if cs is not None:
                cac.append((h, cs))
        return sorted(cac, key=lambda x: (x[1].nguong_tu, x[0].pk))

    @classmethod
    def xetHangKhach(cls, khachId, ngay):
        # UC27 b5, BR04: một lần mỗi tháng (ngay_xet_hang = "lần xét hạng gần nhất", Bảng 4.5); nâng khi đạt ngưỡng,
        # không có nợ quá hạn và không trả trễ 3 tháng gần nhất (KhachHang.coTraTre3Thang, docs/07 7.6); hạ khi không
        # còn đạt ngưỡng; trả trễ chỉ chặn nâng, không làm hạ.
        # Ghi LichSuHang khi đổi hạng (người thực hiện rỗng). Hạng mới chỉ áp dụng cho đơn mới: đơn đã tạo
        # giữ ma_hang_ap_dung, ty_le_chiet_khau, so_ngay_no đã chụp (BR03, TC08).
        # Trả 'nang' | 'ha' | 'giu' | 'chan_nang' | None (tháng này đã xét).
        moc = ngay.replace(day=1)
        with transaction.atomic():
            khach = KhachHang.khoaHoSoTinDung(khachId)
            if khach.ngay_xet_hang and khach.ngay_xet_hang >= moc:
                return None  # Chạy lại cùng tháng: không xét, không ghi lịch sử lần hai.
            bac = cls._bacHang(ngay)
            doanh_so = khach.tinhDoanhSo12Thang(ngay)
            dich = next((h for h, cs in reversed(bac) if doanh_so >= cs.nguong_tu), bac[0][0] if bac else None)
            thu_tu = {h.pk: i for i, (h, _) in enumerate(bac)}
            hien = khach.hang_khach_hang
            ket_qua, ly_do = 'giu', None
            if dich is not None and dich.pk != hien.pk and hien.pk in thu_tu:
                if thu_tu[dich.pk] > thu_tu[hien.pk]:
                    if khach.coNoQuaHan(ngay) or khach.coTraTre3Thang(ngay):
                        ket_qua = 'chan_nang'  # BR04: có nợ quá hạn hoặc trả trễ 3 tháng -> không nâng, giữ hạng.
                    else:
                        ket_qua = 'nang'
                else:
                    ket_qua = 'ha'  # BR04: không còn đạt ngưỡng hạng hiện tại.
            if ket_qua in ('nang', 'ha'):
                ly_do = (f'Xét hạng tự động {ngay:%d/%m/%Y}: doanh số 12 tháng {doanh_so:,.0f} đ'.replace(',', '.')
                         + (' – nâng hạng (BR04).' if ket_qua == 'nang' else ' – không còn đạt ngưỡng, hạ hạng (BR04).'))
                LichSuHang.objects.create(khach_hang=khach, hang_cu=hien, hang_moi=dich, thoi_diem=timezone.now(),
                                          ly_do=ly_do, nguoi_thuc_hien=None)
                khach.hang_khach_hang = dich
            khach.ngay_xet_hang = ngay
            khach.save(update_fields=['hang_khach_hang', 'ngay_xet_hang', 'updated_at'])
            ma, cu, moi = khach.ma_khach_hang, hien.ma_hang, khach.hang_khach_hang.ma_hang
            transaction.on_commit(lambda: log.info('UC27 b5 xet_hang khach=%s hang_cu=%s hang_moi=%s doanh_so=%s '
                                                   'ket_qua=%s', ma, cu, moi, doanh_so, ket_qua))
        return ket_qua
