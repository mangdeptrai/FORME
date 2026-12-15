"""Kiểm thử lệnh nhập mẫu 0.3, chưa phải các TC nghiệp vụ RPN3."""
import os
import secrets
from datetime import timedelta
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import connection
from django.test import TestCase
from django.utils import timezone

from apigateway.management.commands.nap_du_lieu_mau import Command


class NapDuLieuMauTests(TestCase):
    def setUp(self):
        self.environment = patch.dict(os.environ, {"MAT_KHAU_DEMO": secrets.token_urlsafe(24)})
        self.environment.start()
        self.addCleanup(self.environment.stop)

    def nap(self):
        output, error = StringIO(), StringIO()
        call_command("nap_du_lieu_mau", stdout=output, stderr=error)
        return output.getvalue()

    def dem(self):
        with connection.cursor() as cursor:
            cursor.execute("SELECT count(*) FROM nguoi_dung")
            nguoi = cursor.fetchone()[0]
            cursor.execute("SELECT count(*) FROM don_hang")
            don = cursor.fetchone()[0]
            cursor.execute("SELECT count(*) FROM chi_tiet_don_hang")
            dong = cursor.fetchone()[0]
        return nguoi, don, dong

    def test_nap_moi_va_chay_lai_khong_nhan_doi(self):
        self.assertIn("Đã nạp dữ liệu mẫu", self.nap())
        self.assertEqual(self.dem(), (6, 4, 13))
        self.assertIn("không ghi thêm hoặc thay đổi", self.nap())
        self.assertEqual(self.dem(), (6, 4, 13))

    def test_thieu_mat_khau_dung_truoc_khi_ghi(self):
        with patch.dict(os.environ, {"MAT_KHAU_DEMO": ""}):
            with self.assertRaisesMessage(CommandError, "Thiếu MAT_KHAU_DEMO"):
                self.nap()
        self.assertEqual(self.dem(), (0, 0, 0))

    def test_loi_cuoi_lenh_rollback_toan_bo(self):
        with patch.object(Command, "_kiem_tra", side_effect=CommandError("Lỗi kiểm thử rollback")):
            with self.assertRaisesMessage(CommandError, "Lỗi kiểm thử rollback"):
                self.nap()
        self.assertEqual(self.dem(), (0, 0, 0))
        with connection.cursor() as cursor:
            cursor.execute("SELECT count(*) FROM phieu_nhap")
            self.assertEqual(cursor.fetchone()[0], 0)

    def test_mau_qua_han_dung_va_in_dung_hai_lenh(self):
        self.nap()
        before = self.dem()
        output, error = StringIO(), StringIO()
        future = timezone.now() + timedelta(days=10)
        with patch("apigateway.management.commands.nap_du_lieu_mau.timezone.now", return_value=future):
            with self.assertRaisesMessage(CommandError, "Dừng nạp"):
                call_command("nap_du_lieu_mau", stdout=output, stderr=error)
        lines = error.getvalue().splitlines()
        self.assertEqual(lines[-2:], [
            "python manage.py flush --no-input",
            "python manage.py nap_du_lieu_mau",
        ])
        self.assertEqual(self.dem(), before)
