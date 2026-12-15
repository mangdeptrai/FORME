"""Lớp biên UC04–UC06: nhận dữ liệu cơ bản, gọi Ctrl, hiển thị kết quả."""
from django.contrib import messages
from django.http import Http404, HttpResponseNotAllowed
from django.shortcuts import redirect, render
from django.views import View

from apigateway.quyen import VaiTroYeuCau
from m2_san_pham_gia_si.models import SanPham
from .dieu_khien import BanHangCtrl, LoiBanHang, SanPhamKhongConBan
from .du_lieu import DuLieuTimSanPham, DuLieuThemGio, DuLieuSuaGio, DuLieuXoaGio


def gan_loi(form, errors):
    for field, items in errors.items():
        for item in items:
            form.add_error(field if field in form.fields else None,item)


class FormDanhSachSanPham(VaiTroYeuCau, View):
    vai_tro = ('KHACH_HANG',)

    def get(self, request):
        # UC04 b1–5/A1: Ctrl tìm kiếm, lớp biên chỉ tạo form/đường dẫn phân trang.
        ctrl = BanHangCtrl(request.user)
        options = ctrl.layBoLoc()
        form = DuLieuTimSanPham(request.GET,bo_loc=options)
        data = {'trang':None}
        if form.is_valid():
            try:
                data = ctrl.timSanPham(form.cleaned_data)
            except LoiBanHang as exc:
                gan_loi(form,exc.loi)
        params = request.GET.copy()
        params.pop('trang',None)
        data.update(form=form, man_hinh='Danh sách sản phẩm',tham_so_trang=params.urlencode())
        return render(request,'congkhachhang/kh02_san_pham.html',data)


class FormChiTietSanPham(VaiTroYeuCau, View):
    vai_tro = ('KHACH_HANG',)

    @staticmethod
    def hienThi(request, ctrl, san_pham_id, form=None):
        data = ctrl.xemChiTiet(san_pham_id)
        form = form if form is not None else DuLieuThemGio(cac_o=data['cac_o'],initial={'san_pham_id':san_pham_id})
        for row in data['luoi']:
            for cell in row['cac_o']:
                if cell is not None and cell['chon_duoc']:
                    cell['truong'] = form[f"sl_{cell['id']}"]
        data.update(form=form,man_hinh=data['san_pham']['ten'])
        return render(request,'congkhachhang/kh03_chi_tiet.html',data)

    def get(self, request, san_pham_id):
        try:
            return self.hienThi(request,BanHangCtrl(request.user),san_pham_id)
        except SanPham.DoesNotExist:
            raise Http404 from None
        except SanPhamKhongConBan:
            messages.error(request,'Sản phẩm không còn bán hoặc chưa có bảng giá hiệu lực. Vui lòng chọn sản phẩm khác.')
            return redirect('m3:san_pham')
        except LoiBanHang as exc:
            for items in exc.loi.values():
                for item in items:
                    messages.error(request,item)
            return redirect('m3:san_pham')


class FormGioHang(VaiTroYeuCau, View):
    vai_tro = ('KHACH_HANG',)
    thao_tac = 'xem'

    def _render(self, request, ctrl, form=None, dong_id=None):
        data = ctrl.layGioHang()
        for group in data['cac_nhom']:
            for row in group['cac_dong']:
                row['form'] = form if row['id']==dong_id else DuLieuSuaGio(initial={'dong_id':row['id'],'so_luong':row['so_luong']})
                row['form'].auto_id = f"id_dong-{row['id']}_%s"
        # Chỉ trình bày: khóa nút Đặt hàng khi còn nhóm chưa tính được giá; máy chủ vẫn kiểm lại ở UC07.
        data['gio_hop_le'] = bool(data['cac_nhom']) and all(g.get('thanh_tien') is not None for g in data['cac_nhom'])
        data.update(man_hinh='Giỏ hàng và đặt hàng',loi_chung=form.non_field_errors() if form is not None else None)
        return render(request,'congkhachhang/kh04_gio_hang.html',data)

    def get(self, request):
        if self.thao_tac!='xem':
            return HttpResponseNotAllowed(['POST'])
        return self._render(request,BanHangCtrl(request.user))

    def post(self, request):
        ctrl = BanHangCtrl(request.user)
        if self.thao_tac=='them':
            basic = DuLieuThemGio(request.POST,cac_o=[])
            if not basic.is_valid():
                raise Http404
            sp_id = basic.cleaned_data['san_pham_id']
            try:
                detail = ctrl.xemChiTiet(sp_id)
                form = DuLieuThemGio(request.POST,cac_o=detail['cac_o'])
                if form.is_valid():
                    rows = {cell['id']:form.cleaned_data.get(f"sl_{cell['id']}") for cell in detail['cac_o']
                            if form.cleaned_data.get(f"sl_{cell['id']}") is not None}
                    try:
                        ctrl.themGioHang(form.cleaned_data['san_pham_id'],rows)
                    except LoiBanHang as exc:
                        gan_loi(form,exc.loi)
                    else:
                        messages.success(request,'Đã thêm vào giỏ hàng.')
                        return redirect('m3:gio_hang')
                return FormChiTietSanPham.hienThi(request,ctrl,sp_id,form)
            except SanPham.DoesNotExist:
                raise Http404 from None
            except SanPhamKhongConBan:
                messages.error(request,'Sản phẩm không còn bán hoặc chưa có bảng giá hiệu lực.')
                return redirect('m3:san_pham')
            except LoiBanHang as exc:
                for items in exc.loi.values():
                    for item in items:
                        messages.error(request,item)
                return redirect('m3:san_pham')
        if self.thao_tac not in ('sua','xoa'):
            return HttpResponseNotAllowed(['GET'])
        form = DuLieuSuaGio(request.POST) if self.thao_tac=='sua' else DuLieuXoaGio(request.POST)
        if form.is_valid():
            try:
                if self.thao_tac=='sua':
                    ctrl.suaDongGioHang(**form.cleaned_data)
                else:
                    ctrl.xoaDongGioHang(**form.cleaned_data)
            except LoiBanHang as exc:
                gan_loi(form,exc.loi)
                for items in exc.dong.values():
                    for item in items:
                        form.add_error('so_luong' if 'so_luong' in form.fields else None,item)
            else:
                messages.success(request,'Đã cập nhật giỏ hàng.')
                return redirect('m3:gio_hang')
        row_id = form.cleaned_data.get('dong_id')
        if row_id is None:
            form.add_error(None,'Dòng giỏ hàng không hợp lệ.')
        return self._render(request,ctrl,form,row_id)


class FormDatHang(VaiTroYeuCau, View):
    """UC07 lớp biên; session chỉ giữ DTO, không ghi ORM/quyết định tín dụng."""
    vai_tro = ('KHACH_HANG',)
    thao_tac = 'mo'
    KHOA_DON_NHAP = 'uc07_don_nhap'
    KHOA_CHUYEN = 'uc07_de_nghi_tra_truoc'

    def _render(self, request, ctrl, form=None, draft=None, credit=None):
        from .du_lieu import DuLieuDatHang
        data = ctrl.moFormDatHang(request.user.pk,donNhap=draft)  # Hình3.3 tt2–6/20–21
        if draft:
            data.update(gio={'cac_nhom':draft['cac_nhom']},bang_tien=draft,
                ten_hang=draft['ten_hang'],ty_le_chiet_khau=draft['ty_le_chiet_khau'],so_ngay_no=draft['so_ngay_no'])
        data.update(form=form if form is not None else DuLieuDatHang(
            initial={**data['thong_tin_nhan'],'hinh_thuc_tt':'TRA_TRUOC'},
            cho_mua_chiu=data['cho_mua_chiu'],so_ngay_no=data['so_ngay_no']),
            don_nhap=draft,loi_tin_dung=credit,man_hinh='Giỏ hàng và đặt hàng')
        return render(request,'congkhachhang/kh04_dat_hang.html',data)

    def get(self, request, don_id=None):
        from .dieu_khien import DatHangCtrl, LoiDatHang
        ctrl = DatHangCtrl(request.user)
        if self.thao_tac=='thanh_cong':
            return render(request,'congkhachhang/dat_hang_thanh_cong.html',{
                'don':ctrl.layKetQuaDatHang(don_id),'man_hinh':'Đặt hàng thành công'})
        if self.thao_tac not in ('mo','xac_nhan'):
            return HttpResponseNotAllowed(['POST'])
        draft = request.session.get(self.KHOA_DON_NHAP) if self.thao_tac=='xac_nhan' else None
        if self.thao_tac=='xac_nhan' and not draft:
            return redirect('m3:dat_hang')
        try:
            return self._render(request,ctrl,draft=draft,credit=request.session.get(self.KHOA_CHUYEN))
        except LoiDatHang as exc:
            messages.error(request,str(exc))
            return redirect('m3:gio_hang')

    def post(self, request):
        from .dieu_khien import DatHangCtrl, LoiDatHang, DonNhapThayDoi, KhongDuHanMuc, ThieuTonKho
        from .du_lieu import DuLieuDatHang
        ctrl = DatHangCtrl(request.user)
        try:
            if self.thao_tac=='nhap':
                data = ctrl.moFormDatHang(request.user.pk)
                form = DuLieuDatHang(request.POST,cho_mua_chiu=data['cho_mua_chiu'],so_ngay_no=data['so_ngay_no'])
                if not form.is_valid():
                    return self._render(request,ctrl,form=form)
                values = dict(form.cleaned_data)
                method = values.pop('hinh_thuc_tt')
                # Hình 3.3 tt 7–8/20–21: không lưu đơn vào CSDL ở bước này.
                request.session[self.KHOA_DON_NHAP] = ctrl.lapDonNhap(request.user.pk,values,method)
                request.session.pop(self.KHOA_CHUYEN,None)
                return redirect('m3:xac_nhan_dat_hang')
            if self.thao_tac not in ('xac_nhan','chuyen_tra_truoc'):
                return HttpResponseNotAllowed(['GET'])
            draft = request.session.get(self.KHOA_DON_NHAP)
            if not draft:
                return redirect('m3:dat_hang')
            if self.thao_tac=='chuyen_tra_truoc':
                if not request.session.get(self.KHOA_CHUYEN):
                    return redirect('m3:xac_nhan_dat_hang')
                order = ctrl.xacNhanChuyenTraTruoc(draft)  # tt 42–43
            else:
                order = ctrl.xacNhanDat(draft)  # tt 22–23
        except DonNhapThayDoi as exc:
            request.session[self.KHOA_DON_NHAP] = exc.don_moi
            request.session.pop(self.KHOA_CHUYEN,None)
            messages.warning(request,str(exc))
            return redirect('m3:xac_nhan_dat_hang')
        except KhongDuHanMuc as exc:
            # A2 tt 28/41: chỉ đề nghị; chưa đổi hình thức khi khách chưa đồng ý.
            request.session[self.KHOA_CHUYEN] = {'ly_do':str(exc),'con_lai':str(exc.con_lai)}
            return redirect('m3:xac_nhan_dat_hang')
        except ThieuTonKho as exc:
            # A3 tt 44: số khả dụng được đặc tả cho lỗi UC07, không đưa ra lưới UC05.
            for row in exc.cac_sku:
                messages.error(request,f"SKU {row['sku']} chỉ còn {row['kha_dung']} chiếc khả dụng. Không tạo đơn.")
            return redirect('m3:gio_hang')
        except LoiDatHang as exc:
            messages.error(request,str(exc))  # A1 tt 16 hoặc A4
            return redirect('m3:gio_hang')
        request.session.pop(self.KHOA_DON_NHAP,None)
        request.session.pop(self.KHOA_CHUYEN,None)
        # Hình 3.3 tt 40/45: chỉ kết quả UC07, chưa mở UC08/UC09.
        return redirect('m3:dat_hang_thanh_cong',don_id=order.pk)


class FormDonHang(VaiTroYeuCau, View):
    vai_tro = ('KHACH_HANG',)

    def get(self, request, maDon=None):
        from .du_lieu import DuLieuLocDonHang
        from .models import DonHang
        ctrl = BanHangCtrl(request.user)
        if maDon is not None:
            try:
                data = ctrl.xemChiTietDon(maDon)
            except DonHang.DoesNotExist:
                raise Http404 from None
            data['man_hinh'] = f'Đơn hàng {maDon}'
            return render(request,'congkhachhang/kh05_chi_tiet_don.html',data)
        form = DuLieuLocDonHang(request.GET)
        orders = []
        if form.is_valid():
            try:
                orders = ctrl.layDonCuaKhach(**form.cleaned_data)
            except LoiBanHang as exc:
                gan_loi(form,exc.loi)
        return render(request,'congkhachhang/kh05_don_hang.html',{
            'form_loc':form,'cac_don':orders,'man_hinh':'Đơn hàng của tôi'})


class FormDonNgoaiLe(VaiTroYeuCau, View):
    """NB-01 "Đơn ngoại lệ" – UC12, Hình 6.6 (FormDonNgoaiLe). Chỉ hai hành động: Giữ lại hàng hoặc Hủy đơn."""
    vai_tro = ('BAN_HANG',)
    thao_tac = ''

    def _hienThi(self, request, maDon=None, loi=None, form_hen=None, form_huy=None, form_hoan=None, status=200):
        from .dieu_khien import DatHangCtrl
        from .du_lieu import DuLieuDeNghiHoan, DuLieuHenKiemTra, DuLieuHuyDon
        from .models import DonHang
        ctrl = DatHangCtrl(request.user)
        if maDon is None:
            data = ctrl.layHangDoiNgoaiLe()  # UC12 b2.
            data.update(man_hinh='Hàng đợi bán hàng – Đơn ngoại lệ', loi=loi)
            return render(request, 'ban_hang/don_ngoai_le.html', data, status=status)
        try:
            data = ctrl.xemDonNgoaiLe(maDon)  # UC12 b2 (bao hàm UC29).
        except DonHang.DoesNotExist:
            raise Http404 from None
        data.update(man_hinh=f'Đơn ngoại lệ {maDon}', loi=loi,
                    form_hen=form_hen or DuLieuHenKiemTra(), form_huy=form_huy or DuLieuHuyDon(),
                    form_hoan=form_hoan or DuLieuDeNghiHoan(cac_nguon=data['cac_nguon'],
                                                            initial={'so_tien': data['chua_de_nghi'] or None}))
        return render(request, 'ban_hang/chi_tiet_ngoai_le.html', data, status=status)

    def get(self, request, maDon=None):
        if self.thao_tac:
            return HttpResponseNotAllowed(['POST'])
        return self._hienThi(request, maDon)

    def post(self, request, maDon=None):
        from .dieu_khien import DatHangCtrl, LoiDatHang, ThieuTonKho
        from .du_lieu import DuLieuDeNghiHoan, DuLieuHenKiemTra, DuLieuHuyDon
        from .models import DonHang
        ctrl = DatHangCtrl(request.user)
        try:
            if self.thao_tac == 'giu_lai':
                form = DuLieuHenKiemTra(request.POST) if 'ngay_hen' in request.POST else None
                if form is not None and not form.is_valid():
                    return self._hienThi(request, maDon, form_hen=form)
                try:
                    kq = ctrl.giuLaiHang(maDon, form.cleaned_data['ngay_hen'] if form else None)  # UC12 b4.
                except ThieuTonKho as exc:
                    # A1: vẫn thiếu hàng, chưa ghi gì; NV ghi ngày hẹn kiểm tra lại.
                    thieu = '; '.join(f"{r['sku']} cần {r['can']}, khả dụng {r['kha_dung']}" for r in exc.cac_sku)
                    return self._hienThi(request, maDon, loi=f'Vẫn thiếu hàng: {thieu}. Ghi ngày hẹn kiểm tra lại.',
                                         form_hen=form)
                if kq['giu_lai']:
                    messages.success(request, f"Đã giữ lại hàng cho đơn {maDon}; đơn chuyển "
                                              f"{kq['don'].get_trang_thai_display()}.")
                else:
                    messages.warning(request, f"Vẫn thiếu hàng. Đã ghi hẹn kiểm tra lại ngày "
                                              f"{kq['ngay_hen']:%d/%m/%Y} cho đơn {maDon}.")
                    return redirect('m3:chi_tiet_ngoai_le', maDon=maDon)
            elif self.thao_tac == 'huy':
                form = DuLieuHuyDon(request.POST)
                if not form.is_valid():
                    return self._hienThi(request, maDon, form_huy=form)
                kq = ctrl.huyDonNgoaiLe(maDon, form.cleaned_data['ly_do'])  # UC12 b5.
                if kq['tien_cho_hoan']:
                    messages.success(request, f'Đã hủy đơn {maDon}. Đơn đã thu tiền: lập đề nghị hoàn tiền.')
                    return redirect('m3:chi_tiet_ngoai_le', maDon=maDon)
                messages.success(request, f'Đã hủy đơn {maDon}.')
            elif self.thao_tac == 'lap_de_nghi_hoan':
                cac_nguon = ctrl.xemDonNgoaiLe(maDon)['cac_nguon']
                form = DuLieuDeNghiHoan(request.POST, cac_nguon=cac_nguon)
                if not form.is_valid():
                    return self._hienThi(request, maDon, form_hoan=form)
                d = form.cleaned_data
                try:
                    ctrl.lapDeNghiHoanTien(maDon, d['so_tien'], d['nguon_phat_sinh'])
                except LoiDatHang as exc:
                    form.add_error('so_tien', str(exc))
                    return self._hienThi(request, maDon, form_hoan=form)
                messages.success(request, f'Đã lập đề nghị hoàn tiền cho đơn {maDon}; chờ Kế toán duyệt.')
                return redirect('m3:chi_tiet_ngoai_le', maDon=maDon)
            else:
                return HttpResponseNotAllowed(['GET'])
        except LoiDatHang as exc:
            return self._hienThi(request, maDon, loi=str(exc))
        except DonHang.DoesNotExist:
            raise Http404 from None
        return redirect('m3:ngoai_le')
