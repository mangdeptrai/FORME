"""Tiện ích kỹ thuật xuất tệp cho BaoCaoCtrl.taoFileBaoCao (Hình 3.21 tt18): Excel bằng openpyxl, PDF bằng ReportLab
(cả hai đã có trong requirements.txt). Chỉ trình bày lại đúng các ô báo cáo đã tính, không tính lại số liệu."""
import os
from decimal import Decimal
from io import BytesIO

from django.conf import settings
from django.utils import timezone


def _chu(o):
    # Định dạng ô như màn hình: tiền "1.234.567 đ", số nguyên có dấu chấm nghìn, ngày dd/mm/yyyy, ô trống "".
    v, k = o['v'], o['k']
    if v is None or v == '':
        return ''
    if k == 'ngay':
        return f'{v:%d/%m/%Y}'
    if k in ('tien', 'so'):
        s = f'{int(Decimal(v)):,}'.replace(',', '.')
        return s + ' đ' if k == 'tien' else s
    return str(v)


def _dau(bao_cao):
    return [bao_cao['tieu_de'], bao_cao['tham_so_mo_ta'],
            f"Dữ liệu tại {timezone.localtime(bao_cao['lap_luc']):%H:%M %d/%m/%Y}"]


def taoExcel(bao_cao):
    from openpyxl import Workbook
    from openpyxl.styles import Font
    wb = Workbook()
    ws = wb.active
    ws.title = 'Bao cao'
    for dong in _dau(bao_cao):
        ws.append([dong])
    ws['A1'].font = Font(bold=True, size=14)
    ws.append([])
    ws.append(bao_cao['cot'])
    for c in ws[ws.max_row]:
        c.font = Font(bold=True)
    cac_dong = list(bao_cao['dong']) + ([bao_cao['tong']] if bao_cao.get('tong') else [])
    for dong in cac_dong:
        # Ô tiền, số ghi giá trị số (để tính tiếp trong Excel) kèm định dạng nghìn; ô trống để None.
        hang = []
        for o in dong:
            if o['k'] in ('tien', 'so') and o['v'] not in (None, ''):
                hang.append(int(Decimal(o['v'])))
            elif o['k'] == 'ngay' and o['v']:
                hang.append(o['v'])
            else:
                hang.append(o['v'] if o['v'] not in (None, '') else None)
        ws.append(hang)
        for o, c in zip(dong, ws[ws.max_row]):
            if o['k'] in ('tien', 'so'):
                c.number_format = '#,##0'
            elif o['k'] == 'ngay':
                c.number_format = 'DD/MM/YYYY'
    if bao_cao.get('tong'):
        for c in ws[ws.max_row]:
            c.font = Font(bold=True)
    for ghi_chu in bao_cao.get('canh_bao', []) + bao_cao.get('ghi_chu', []):
        ws.append([ghi_chu])
    for i, _ in enumerate(bao_cao['cot'], start=1):
        ws.column_dimensions[ws.cell(row=5, column=i).column_letter].width = 22
    out = BytesIO()
    wb.save(out)
    return out.getvalue()


FONT_WINDOWS = [r'C:\Windows\Fonts\arial.ttf', r'C:\Windows\Fonts\tahoma.ttf', r'C:\Windows\Fonts\times.ttf']
# Linux/Vercel không có font Windows: dùng DejaVu Sans đi kèm mã nguồn (giấy phép tự do, đủ dấu tiếng Việt).
FONT_DI_KEM = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'DejaVuSans.ttf')


def timFontPdf():
    # Thứ tự dò font TTF có dấu tiếng Việt: BANSI_FONT_PDF -> arial -> tahoma -> times -> font đi kèm
    # (không tải font từ mạng).
    for duong_dan in [settings.BANSI.get('FONT_PDF')] + FONT_WINDOWS + [FONT_DI_KEM]:
        if duong_dan and os.path.exists(duong_dan):
            return duong_dan
    return None


def _font_pdf():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    duong_dan = timFontPdf()
    ten = 'FormeVN-' + os.path.basename(duong_dan).split('.')[0]
    if ten not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont(ten, duong_dan))
    return ten


def taoPdf(bao_cao):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    font = _font_pdf()
    out = BytesIO()
    doc = SimpleDocTemplate(out, pagesize=landscape(A4), title=bao_cao['tieu_de'], leftMargin=28, rightMargin=28,
                            topMargin=28, bottomMargin=28)
    tieu_de = ParagraphStyle('td', fontName=font, fontSize=14, leading=18)
    thuong = ParagraphStyle('th', fontName=font, fontSize=9, leading=12)
    phan = [Paragraph(bao_cao['tieu_de'], tieu_de)] + [Paragraph(x, thuong) for x in _dau(bao_cao)[1:]]
    phan.append(Spacer(1, 8))
    cac_dong = list(bao_cao['dong']) + ([bao_cao['tong']] if bao_cao.get('tong') else [])
    bang = [bao_cao['cot']] + [[_chu(o) for o in dong] for dong in cac_dong]
    t = Table(bang, repeatRows=1)
    kieu = [('FONTNAME', (0, 0), (-1, -1), font), ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.4, colors.grey), ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e8eef7'))]
    for j, o in enumerate(cac_dong[0] if cac_dong else []):
        if o['k'] in ('tien', 'so'):
            kieu.append(('ALIGN', (j, 1), (j, -1), 'RIGHT'))
    t.setStyle(TableStyle(kieu))
    phan.append(t)
    for ghi_chu in bao_cao.get('canh_bao', []) + bao_cao.get('ghi_chu', []):
        phan += [Spacer(1, 6), Paragraph(ghi_chu, thuong)]
    doc.build(phan)
    return out.getvalue()
