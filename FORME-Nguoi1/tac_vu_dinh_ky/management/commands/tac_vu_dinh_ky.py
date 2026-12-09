"""python manage.py tac_vu_dinh_ky [--lap GIAY] [--viec TEN] – docs/06 mục 6.4."""
import time

from django.core.management.base import BaseCommand, CommandError

from tac_vu_dinh_ky.dieu_khien import TacVuDinhKy


class Command(BaseCommand):
    help = 'Chạy các việc định kỳ đến hạn (BR08 hết hạn giữ hàng, tự hủy 72 giờ; các lát khác bổ sung).'

    def add_arguments(self, parser):
        parser.add_argument('--lap', type=int, default=0, help='Chạy lặp mỗi N giây (demo).')
        parser.add_argument('--viec', default=None, help='Chỉ chạy một việc, ví dụ het_han_giu_hang.')

    def handle(self, *args, **options):
        tac_vu = TacVuDinhKy()
        if options['viec'] and options['viec'] not in tac_vu.CAC_VIEC:
            raise CommandError('Việc không tồn tại. Có: ' + ', '.join(tac_vu.CAC_VIEC))
        while True:
            ket_qua = tac_vu.chayMotLuot(options['viec'])
            self.stdout.write(str(ket_qua))
            if not options['lap']:
                break
            time.sleep(options['lap'])
