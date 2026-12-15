"""Lát 8.2 – rà bảng đối chiếu docs/03: mọi đường dẫn, lớp biên, lớp điều khiển, phương thức ghi trong bảng UC có thật trong
code; gọi từng đường dẫn với đúng và sai vai trò, kiểm mã 200/302/403.

Bảng được đọc từ chính docs/03 lúc chạy test, nên sửa docs/03 sai thì test báo ngay.
Quy tắc mong đợi (docs/03 mục 3.8 và Ghi chú phân quyền, Bảng 6.1/6.2, middleware BaoVeNoiBo):
- `/noi-bo/<khu>`: chưa đăng nhập 302 về /dang-nhap; vai trò không thuộc khu 403; vai trò thuộc khu GET 200 (hoặc 302
  trong trang, không về đăng nhập).
- Trang khách (`/san-pham`, `/gio-hang`, `/dat-hang`, `/don-hang`, `/cong-no`, `/thanh-toan`): khách GET 200/302;
  chưa đăng nhập về /dang-nhap; nhân viên 403.
- Webhook `/tich-hop/...`: không cần đăng nhập, không có chữ ký hợp lệ thì bị từ chối (4xx).
"""
import glob
import os
import re
import secrets
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import Resolver404, resolve

from m1_tai_khoan.models import NguoiDung

GOC = Path(__file__).resolve().parent.parent
VAI_TRO = {'khach': 'cuahangb', 'ban_hang': 'banhang', 'kho': 'kho', 'ke_toan': 'ketoan_mai', 'quan_tri': 'qtv'}
KHU_NOI_BO = {'ban-hang': {'ban_hang'}, 'kho': {'kho'}, 'ton-kho': {'kho', 'ban_hang'}, 'tai-chinh': {'ke_toan'},
              'quan-tri': {'quan_tri'}, 'dashboard': {'ke_toan', 'quan_tri'}, 'bao-cao': {'ke_toan', 'quan_tri'}}
CAN_BAN_GHI = {'/thanh-toan/quay-ve'}  # Cần ?ma= của một giao dịch (UC08 tt 39).
TRANG_KHACH = ('/san-pham', '/gio-hang', '/dat-hang', '/don-hang', '/cong-no', '/thanh-toan')


def doc_bang_uc():
    # Các dòng bảng UC của docs/03: (mã UC, [(phương thức, đường dẫn)], [lớp], [phương thức Ctrl]).
    ket_qua = []
    for dong in (GOC / 'docs/03-doi-chieu-usecase.md').read_text(encoding='utf-8').split('\n'):
        if not re.match(r'\| UC\d', dong):
            continue
        cot = [c.strip() for c in dong.strip().strip('|').split(' | ')]
        if len(cot) < 7:
            continue
        duong_dan, goc = [], None
        for r in re.findall(r'`([^`]+)`', cot[3]):
            m = re.match(r'((?:GET|POST|\s)+)(\S+)', r)
            if not m:
                continue
            p, _, truy_van = m.group(2).partition('?')
            truy_van = 'dinhDang=xlsx' if truy_van.startswith('dinhDang=') else ''  # Xuất file: docs/03 ghi xlsx|pdf.
            if p.startswith('...'):
                p = goc + p[3:]
            elif not p.startswith('/'):
                continue
            else:
                goc = re.sub(r'/\{[^}]+\}.*$', '', p)
            for phan in re.findall(r'\[([^\]]*)\]', p):  # Phần tùy chọn [/{ma}]: lấy cả hai dạng.
                duong_dan += [(pt, re.sub(r'\[.*?\]', '', p)) for pt in m.group(1).split()]
                p = p.replace(f'[{phan}]', phan)
            duong_dan += [(pt, p + ('?' + truy_van if truy_van else '')) for pt in m.group(1).split()]
        lop = re.findall(r'`(\w+)`', cot[4] + ' ' + cot[5])
        phuong_thuc = [x.split('.')[-1] for x in re.findall(r'`([\w.]+)\s*(?:\(|`)', cot[6])]
        ket_qua.append((cot[0], duong_dan, lop, phuong_thuc))
    return ket_qua


def ma_nguon():
    out = []
    for f in glob.glob(str(GOC / '**/*.py'), recursive=True):
        if any(x in f for x in ('.venv', 'migrations', 'tham-khao', 'tinh_huong')):
            continue
        out.append(Path(f).read_text(encoding='utf-8'))
    return '\n'.join(out)


class DoiChieu82Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.mat_khau = secrets.token_urlsafe(24)
        with patch.dict(os.environ, {'MAT_KHAU_DEMO': cls.mat_khau}):
            call_command('nap_du_lieu_mau', stdout=StringIO())

    def gia_tri_mau(self):
        # Giá trị thật từ dữ liệu mẫu cho tham số đường dẫn.
        from m2_san_pham_gia_si.models import SanPham
        from m3_ban_hang.models import DonHang
        from m4_kho_giao_hang.models import PhieuNhap
        don = DonHang.objects.get(ma_don='DH-2611-0142')
        assert don.khach_hang.ten_dang_nhap == 'cuahangb'
        return {'id': str(SanPham.objects.get(ma_san_pham='AO-A').pk), 'sanPhamId': str(SanPham.objects.get(
                    ma_san_pham='AO-A').pk), 'maDon': don.ma_don, 'donId': str(don.pk),
                'khachId': str(NguoiDung.objects.get(ten_dang_nhap='cuahangb').pk),
                'maPhieu': PhieuNhap.objects.first().ma_phieu, 'sku': 'AO-A-DEN-M',
                'nhanVienId': str(NguoiDung.objects.get(ten_dang_nhap='kho').pk)}

    def test_lop_va_phuong_thuc_trong_docs03_co_that(self):
        code = ma_nguon()
        bang = doc_bang_uc()
        self.assertEqual(len({uc.split('.')[0] for uc, *_ in bang}), 29)  # Đủ 29 UC.
        thieu = []
        for uc, duong_dan, lop, phuong_thuc in bang:
            for c in lop:
                if not re.search(rf'class\s+{c}\b', code):
                    thieu.append(f'{uc} lớp {c}')
            for p in phuong_thuc:
                if not re.search(rf'(def|class)\s+{p}\b', code):
                    thieu.append(f'{uc} phương thức {p}')
            for _, p in duong_dan:
                mau = re.sub(r'\{(\w+)\}', lambda m: '1' if m.group(1) in ('id', 'donId', 'khachId', 'sanPhamId')
                             else 'X1', p.split('?')[0])
                try:
                    resolve(mau)
                except Resolver404:
                    thieu.append(f'{uc} đường dẫn {p}')
        self.assertEqual(thieu, [])

    def mong_doi(self, phuong_thuc, p, vai_tro):
        if p.startswith('/tich-hop/'):
            return 'tu_choi'
        if p.startswith('/noi-bo/'):
            khu = p.split('/')[2]
            duoc = KHU_NOI_BO[khu] | ({'ke_toan'} if p.startswith('/noi-bo/kho/kiem-ke') else set())
        elif p.startswith(TRANG_KHACH):
            duoc = {'khach'}
        else:
            return None  # Trang công khai (đăng ký, đăng nhập...) kiểm ở test UC01–UC03.
        if vai_tro is None:
            return 'dang_nhap'
        if vai_tro not in duoc:
            return 403
        return 'vao_duoc' if phuong_thuc == 'GET' else None

    def test_goi_tung_duong_dan_dung_va_sai_vai_tro(self):
        mau = self.gia_tri_mau()
        may = {None: Client()}
        for k, ten in VAI_TRO.items():
            may[k] = Client()
            may[k].force_login(NguoiDung.objects.get(ten_dang_nhap=ten))
        sai, ma_tran = [], []
        for uc, duong_dan, _, _ in doc_bang_uc():
            for phuong_thuc, p in duong_dan:
                # {id} tùy đường dẫn: đơn của khách B (UC07 thành công), nhân viên (UC28), còn lại là sản phẩm.
                mau_p = dict(mau, id=mau['donId'] if p.startswith('/dat-hang/') else
                             mau['nhanVienId'] if p.startswith('/noi-bo/quan-tri/nguoi-dung/') else mau['id'])
                url = re.sub(r'\{(\w+)\}', lambda m: mau_p.get(m.group(1), 'KHONG-CO'), p)
                for vai_tro in [None] + list(VAI_TRO):
                    cho = self.mong_doi(phuong_thuc, p, vai_tro)
                    if cho is None:
                        continue
                    c = may[vai_tro]
                    r = c.get(url) if phuong_thuc == 'GET' else c.post(url, {})
                    vi_tri = r.get('Location', '')
                    dat = {'tu_choi': 400 <= r.status_code < 500,
                           'dang_nhap': r.status_code == 302 and vi_tri.startswith('/dang-nhap'),
                           403: r.status_code == 403,
                           'vao_duoc': r.status_code == 200 or (r.status_code == 302 and
                                                                not vi_tri.startswith('/dang-nhap'))}[cho]
                    if cho == 'vao_duoc' and ('{' in p or p in CAN_BAN_GHI):
                        # Đường dẫn cần một bản ghi ở đúng trạng thái (đơn ngoại lệ, đề nghị hoàn, khoản chi, lệnh nhận
                        # hàng, mã giao dịch) mà dữ liệu mẫu không có: đã qua kiểm quyền thì 404 là đúng.
                        dat = dat or r.status_code == 404
                    ma_tran.append(f'{uc} {phuong_thuc} {url} {vai_tro}: {r.status_code} (mong đợi {cho})')
                    if not dat:
                        sai.append(ma_tran[-1])
        if os.environ.get('IN_KET_QUA') == '1':
            print('\n' + '\n'.join(ma_tran))
        self.assertGreater(len(ma_tran), 300)
        self.assertEqual(sai, [], '\n' + '\n'.join(sai))

    def test_khong_con_nhan_lat_tren_menu_va_trang(self):
        # Rà nhãn "· lát x.y" / "lát x.y" còn sót trên menu và các trang chính của từng vai trò.
        con_sot = []
        for k, ten in VAI_TRO.items():
            c = Client()
            c.force_login(NguoiDung.objects.get(ten_dang_nhap=ten))
            trang_chu = c.get('/', follow=True)
            html = trang_chu.content.decode()
            urls = {'/'} | set(re.findall(r'href="(/[^"#?]*)"', html))
            for u in sorted(urls):
                if u.startswith(('/static', '/dang-xuat', '/media')):
                    continue
                r = c.get(u)
                if r.status_code == 200 and 'text/html' in r.get('Content-Type', ''):
                    for m in re.findall(r'[^<>]{0,40}l[aá]t \d\.\d[^<>]{0,20}', r.content.decode()):
                        con_sot.append(f'{ten} {u}: {m.strip()}')
        if os.environ.get('IN_KET_QUA') == '1':
            print('\n' + '\n'.join(con_sot))
        self.assertEqual(con_sot, [])
