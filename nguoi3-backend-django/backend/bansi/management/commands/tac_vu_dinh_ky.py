from django.core.management.base import BaseCommand

from bansi.dieu_khien.thanh_toan import ThanhToanCtrl


class Command(BaseCommand):
    help = "Tác vụ định kỳ của Người 3: đối soát giao dịch Chờ xác minh (UC08 A2, UC21 A3). Chạy mỗi vài phút bằng Task Scheduler hoặc cron."

    def handle(self, *args, **opts):
        ThanhToanCtrl().doi_soat_giao_dich_cho_xac_minh()
        self.stdout.write("Đã đối soát xong")
