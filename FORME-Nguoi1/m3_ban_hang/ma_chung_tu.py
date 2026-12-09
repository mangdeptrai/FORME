"""Cấp mã chứng từ dạng TIỀN-TỐ-YYMM-NNNN (lớp kỹ thuật, docs/07 7.2).

Gọi trong transaction của Ctrl. Khóa tư vấn theo bảng để hai giao dịch không cấp trùng số;
UNIQUE của bảng (uq_*_ma) vẫn là lớp bảo vệ cuối cùng.
"""
from django.db import connection
from django.utils import timezone


def capMa(model, truong, tien_to):
    with connection.cursor() as cursor:
        cursor.execute('SELECT pg_advisory_xact_lock(hashtext(%s))', [model._meta.db_table])
    prefix = f'{tien_to}-{timezone.localdate():%y%m}-'
    cac_ma = model.objects.filter(**{f'{truong}__startswith': prefix}).values_list(truong, flat=True)
    so = max((int(ma[len(prefix):]) for ma in cac_ma if ma[len(prefix):].isdigit()), default=0) + 1
    return f'{prefix}{so:04d}'
