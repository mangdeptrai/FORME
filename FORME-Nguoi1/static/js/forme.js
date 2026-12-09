/* Chỉ mở/đóng hộp thoại; không tạo dữ liệu, không đổi trạng thái nghiệp vụ. */
document.querySelectorAll('dialog[data-tu-mo]').forEach((dialog) => {
  if (!dialog.open) dialog.showModal();
});
document.addEventListener('click', (event) => {
  const opener = event.target.closest('[data-mo-hop-thoai]');
  if (opener) {
    const dialog = document.getElementById(opener.dataset.moHopThoai);
    if (dialog instanceof HTMLDialogElement && !dialog.open) dialog.showModal();
  }
  const closer = event.target.closest('[data-dong-hop-thoai]');
  if (closer) closer.closest('dialog')?.close();
});
