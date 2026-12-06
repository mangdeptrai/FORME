"""Ký và kiểm tra chữ ký HMAC-SHA256 cho kết quả của cổng thanh toán và đơn vị vận chuyển giả lập (docs/06 mục 6.2)."""
import hashlib
import hmac


def ky(khoa, *phan):
    return hmac.new(khoa.encode(), "|".join(phan).encode(), hashlib.sha256).hexdigest()


def hop_le(khoa, chu_ky_nhan, *phan):
    return bool(chu_ky_nhan) and hmac.compare_digest(ky(khoa, *phan), chu_ky_nhan)
