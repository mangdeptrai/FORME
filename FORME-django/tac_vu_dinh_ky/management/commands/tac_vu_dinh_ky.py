"""Lệnh quản trị gọi TacVuDinhKy (docs/06 mục 6.4)."""
import time
from datetime import date

from django.core.management.base import BaseCommand

from tac_vu_dinh_ky.dieu_khien import TacVuDinhKy


class Command(BaseCommand):
    help = 'Chạy một lượt các việc định kỳ đến hạn (hoặc lặp với --lap).'

    def add_arguments(self, parser):
        parser.add_argument('--viec', choices=sorted(TacVuDinhKy.VIEC), help='Chỉ chạy một việc.')
        parser.add_argument('--lap', type=int, metavar='GIAY', help='Chạy lặp mỗi GIAY giây (demo).')
        parser.add_argument('--ngay', type=date.fromisoformat, metavar='YYYY-MM-DD',
                            help='Ngày giả lập cho chuyển nợ quá hạn và xét hạng (demo, test).')

    def handle(self, *args, **options):
        while True:
            ket_qua = TacVuDinhKy(ngay=options['ngay']).chayMotLuot(options['viec'])
            for ten, so in ket_qua.items():
                self.stdout.write(f'{ten}: {so}')
            if not options['lap']:
                return
            time.sleep(options['lap'])
