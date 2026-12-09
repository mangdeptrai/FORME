let data;
try {
    data = JSON.parse(localStorage.getItem('forme-demo-v2')) || {};
}
catch {
    data = {};
}
;
for (const [k, v] of Object.entries(cfg)) {
    if (!data[k])
        data[k] = structuredClone(v.rows || []);
}
;
let role = sessionStorage.getItem('forme-role') || 'all', page = document.body.dataset.page || 'dashboard', query = '', status = '', offset = 0;
const defaultProfile = {fullName:'Người 5', email:'nguoi5@forme.local', phone:'', avatar:''};
let profile;
try { profile = JSON.parse(localStorage.getItem('forme-profile-v2')) || defaultProfile; }
catch { profile = { ...defaultProfile }; }
profile = { ...defaultProfile, ...profile };
function saveProfile(){ try{ localStorage.setItem('forme-profile-v2', JSON.stringify(profile)); } catch{} updateProfileUI(); }
function getInitial(name){ let parts=String(name||'').trim().split(/\s+/).filter(Boolean); let last=parts.length?parts[parts.length-1]:'N'; return last.charAt(0).toUpperCase(); }
function avatarMarkup(){ if(profile.avatar){ return `<img src="${esc(profile.avatar)}" alt="Ảnh đại diện">`; } return getInitial(profile.fullName); }
function updateProfileUI(){ let el=document.getElementById('avatarDisplay'); if(el) el.innerHTML = avatarMarkup(); }
function toggleProfileMenu(e){ if(e) e.stopPropagation(); document.getElementById('profileMenu').classList.toggle('open'); }
function closeProfileMenu(){ let m=document.getElementById('profileMenu'); if(m) m.classList.remove('open'); }
document.addEventListener('click', e=>{ let wrap=document.getElementById('avatarWrap'); if(wrap && !wrap.contains(e.target)) closeProfileMenu(); });
function openProfileModal(){ closeProfileMenu(); modal('Thông tin tài khoản', `<form onsubmit="event.preventDefault();saveProfileForm(this)" class="stack"><div class="profile-summary"><div class="avatar-lg">${avatarMarkup()}</div><div><h3 style="margin:0 0 6px">${esc(profile.fullName)}</h3><div class="muted">Bạn có thể cập nhật tên hiển thị, email và số điện thoại.</div></div></div><label>Họ và tên<input name="fullName" type="text" required value="${esc(profile.fullName)}"></label><label>Email<input name="email" type="email" value="${esc(profile.email)}"></label><label>Số điện thoại<input name="phone" type="text" value="${esc(profile.phone)}"></label><div class="actions"><button class="btn outline" type="button" onclick="closeModal()">Hủy</button><button class="btn" type="submit">Lưu thay đổi</button></div></form>`); }
function saveProfileForm(f){ profile.fullName = f.fullName.value.trim() || defaultProfile.fullName; profile.email = f.email.value.trim(); profile.phone = f.phone.value.trim(); saveProfile(); closeModal(); notify('Đã cập nhật thông tin tài khoản'); }
function openAvatarModal(){ closeProfileMenu(); modal('Đổi ảnh đại diện', `<form onsubmit="event.preventDefault();saveAvatarForm(this)" class="stack"><div class="profile-summary"><div class="avatar-lg">${avatarMarkup()}</div><div><h3 style="margin:0 0 6px">${esc(profile.fullName)}</h3></div></div><label>Ảnh đại diện bằng đường dẫn/URL<input name="avatarUrl" type="text" placeholder="Dán link ảnh hoặc để trống" value="${esc(profile.avatar)}"></label><label>Tải ảnh từ máy<input name="avatarFile" type="file" accept="image/*"></label><div class="actions"><button class="btn outline" type="button" onclick="clearAvatar()">Xóa ảnh</button><button class="btn" type="submit">Lưu ảnh</button></div></form>`); }
function saveAvatarForm(f){ let file = f.avatarFile.files && f.avatarFile.files[0]; let url = f.avatarUrl.value.trim(); if(file){ let reader = new FileReader(); reader.onload = () => { profile.avatar = reader.result; saveProfile(); closeModal(); notify('Đã cập nhật ảnh đại diện'); }; reader.readAsDataURL(file); return; } profile.avatar = url; saveProfile(); closeModal(); notify(url ? 'Đã cập nhật ảnh đại diện' : 'Đang dùng avatar chữ cái'); }
function clearAvatar(){ profile.avatar=''; saveProfile(); closeModal(); notify('Đã xóa ảnh đại diện'); }
function logoutDemo(){ closeProfileMenu(); sessionStorage.removeItem('forme-role'); notify('Đã đặt lại vai trò hiển thị'); setTimeout(()=>{ location.href = (document.body.dataset.depth === '1' ? '../' : '') + 'index.html'; }, 500); }
const groupNames = { dashboard: 'Tổng quan', sales: 'Bán hàng', stock: 'Kho hàng', account: 'Tài chính & công nợ', report: 'Báo cáo quản trị', sim: 'Môi trường giả lập' };
function allowed(k) { return role === 'all' || cfg[k].roles.includes(role); }
function save() { try {
    localStorage.setItem('forme-demo-v2', JSON.stringify(data));
}
catch { } }
function toggleMenu() { document.getElementById('sidebar').classList.toggle('show'); }
function nav() { document.getElementById('nav').innerHTML = Object.entries(groupNames).map(([g, title]) => { let keys = Object.keys(cfg).filter(k => cfg[k].g === g && allowed(k)); return keys.length ? `<div class="section">${title.toUpperCase()}</div>` + keys.map(k => `<button class="nav ${page === k ? 'active' : ''}" onclick="go('${k}')">${icon(paths[g])}${cfg[k].t === 'Tổng quan kinh doanh' ? 'Dashboard' : cfg[k].t}</button>`).join('') : ''; }).join(''); }
function go(k) { if (!allowed(k))
    return; if (k !== page) {
    location.href = (document.body.dataset.depth === '1' ? '' : 'pages/') + pageFiles[k] + '.html';
    return;
} page = k; query = ''; status = ''; offset = 0; if (!allowed(page)) {
    changeRole(role);
}
else {
    document.getElementById('role').value = role;
    updateProfileUI();
    nav();
    render();
} document.getElementById('sidebar').classList.remove('show'); window.scrollTo(0, 0); }
function changeRole(v) { role = v; sessionStorage.setItem('forme-role', v); go({ all: 'dashboard', sales: 'exception', stock: 'issue', account: 'debt', admin: 'dashboard' }[v]); }
function hero(c, action = '') { return `<div class="hero"><div><h1>${c.t}</h1><p>${c.desc}</p></div>${action}</div>`; }
function notify(s) { let t = document.getElementById('toast'); t.textContent = s; t.classList.add('show'); clearTimeout(window.tt); window.tt = setTimeout(() => t.classList.remove('show'), 3500); }
function pill(s) { let cls = /quá hạn|từ chối|hủy|thiếu hàng|thất bại/i.test(s) ? 'bad' : /đã |thành công|hiệu lực|trong hạn/i.test(s) ? 'ok' : /chờ|chuẩn bị/i.test(s) ? 'warn' : ''; return `<span class="pill ${cls}">${esc(s)}</span>`; }
function format(v, col) { return typeof v === 'number' ? (/tiền|giá|doanh thu|chiết khấu|hàng trả lại|dư nợ|nợ quá hạn|thanh toán|giá trị/i.test(col) ? money(v) : v.toLocaleString('vi-VN')) : col === 'Trạng thái' ? pill(v) : esc(v); }
function reportRows(k) { if (k === 'debtreport')
    return data.debt.map(r => [r[1], r[2], r[4] === 'Quá hạn' ? r[2] : 0]); if (k === 'stockreport')
    return data.inventory.map(r => r.slice(0, 1).concat(r.slice(2, 5))); if (k === 'profit') {
    let e = data.expense.filter(r => r[4] === 'Hiệu lực').reduce((s, r) => s + Number(r[2]), 0);
    return [['Doanh thu thuần', 10670000], ['Giá vốn hàng bán', 7000000], ['Lợi nhuận gộp', 3670000], ['Chi phí kinh doanh', e], ['Kết quả kinh doanh', 3670000 - e]];
} return data[k]; }
function render() { let c = cfg[page]; document.getElementById('crumb').textContent = 'Nội bộ / ' + c.t; if (page === 'dashboard') {
    renderDashboard();
    bindDashboardCharts();
    return;
} let actions = c.add ? `<button class="btn" onclick="openAdd()">＋ ${page === 'pay' ? 'Ghi khoản thu' : 'Tạo mới'}</button>` : c.report ? '<button class="btn" onclick="exportCSV()">↓ Xuất CSV</button>' : ''; let cols = c.cols.map((x, i) => ({ x, i })).filter(o => !(page === 'inventory' && !['stock', 'all'].includes(role) && o.x === 'Giá vốn bình quân')); let rows = reportRows(page); let statuses = c.cols.includes('Trạng thái') ? [...new Set(rows.map(r => r.at(-1)))] : []; document.getElementById('content').innerHTML = hero(c, actions) + pageOverview(page, rows) + `<section class="panel"><div class="panel-head"><div><h2>Danh sách ${c.t.toLowerCase()}</h2><p class="sub">${rows.length} bản ghi</p></div></div><div class="toolbar"><div class="filters"><input id="q" placeholder="Tìm kiếm dữ liệu..." value="${esc(query)}" oninput="query=this.value;offset=0;renderTable()">${statuses.length ? `<select onchange="status=this.value;offset=0;renderTable()"><option value="">Tất cả trạng thái</option>${statuses.map(s => `<option ${status === s ? 'selected' : ''}>${esc(s)}</option>`).join('')}</select>` : ''}</div><button class="btn outline small" onclick="query='';status='';offset=0;render()">↻ Làm mới</button></div><div id="tablearea"></div></section>`; renderTable(); }
function renderTable() { let c = cfg[page], cols = c.cols.map((x, i) => ({ x, i })).filter(o => !(page === 'inventory' && !['stock', 'all'].includes(role) && o.x === 'Giá vốn bình quân')), rows = reportRows(page).map((r, i) => ({ r, i })).filter(({ r }) => cols.some(o => String(r[o.i]).toLowerCase().includes(query.toLowerCase())) && (!status || r.at(-1) === status)); let chunk = rows.slice(offset, offset + 7); document.getElementById('tablearea').innerHTML = `<div class="tablewrap"><table><thead><tr>${cols.map(o => `<th>${esc(o.x)}</th>`).join('')}<th>Thao tác</th></tr></thead><tbody>${chunk.map(({ r, i }) => `<tr>${cols.map(o => `<td>${format(r[o.i], o.x)}</td>`).join('')}<td><button class="btn secondary small" onclick="detail(${i})">Chi tiết →</button></td></tr>`).join('') || `<tr><td colspan="${cols.length + 1}" class="empty">Không tìm thấy dữ liệu.</td></tr>`}</tbody></table></div><div class="pagefoot"><span>${rows.length ? offset + 1 : 0}–${Math.min(offset + 7, rows.length)} / ${rows.length} bản ghi</span><div><button class="btn outline small" onclick="offset=Math.max(0,offset-7);renderTable()" ${offset === 0 ? 'disabled' : ''}>‹</button><button class="btn outline small" onclick="offset+=7;renderTable()" ${offset + 7 >= rows.length ? 'disabled' : ''}>›</button></div></div>`; }
function renderDashboard() { let debt = data.debt.reduce((s, r) => s + r[2], 0), stock = data.inventory.reduce((s, r) => s + r[2], 0), n = data.exception.filter(r => r.at(-1) === 'Chờ xử lý').length; document.getElementById('content').innerHTML = hero(cfg.dashboard, '<button class="btn" onclick="go(\'profit\')">↗ Xem báo cáo</button>') + `<div class="cards">${[['₫', 'Doanh thu thuần', '10,67 Tr', 'Sau chiết khấu và hàng trả lại'], ['↗', 'Lợi nhuận gộp', '3,67 Tr', 'Doanh thu trừ giá vốn'], ['₫', 'Dư nợ', money(debt), 'Tổng khoản phải thu'], ['▤', 'Tồn thực tế', stock.toLocaleString('vi-VN'), 'Đơn vị sản phẩm']].map(a => `<div class="card"><div class="caption"><span class="mini-icon">${a[0]}</span>${a[1]}</div><strong>${a[2]}</strong><small>${a[3]}</small></div>`).join('')}</div><div class="charts"><section class="panel"><h2>Doanh thu theo tháng</h2><p class="sub">Đơn vị: triệu đồng</p>${renderRevenueChart()}</section><section class="panel"><h2>Trạng thái đơn hàng</h2><p class="sub">Phân bố theo trạng thái</p>${renderOrderChart()}</section></div><section class="panel"><div class="panel-head"><div><h2>Đơn hàng cần xử lý</h2><p class="sub">${n} đơn ngoại lệ cần xử lý</p></div>${allowed('exception') ? '<button class="btn secondary small" onclick="go(\'exception\')">Xem tất cả →</button>' : ''}</div><div class="tablewrap"><table><thead><tr><th>Mã đơn</th><th>Khách hàng</th><th>Tổng thanh toán</th><th>Trạng thái</th></tr></thead><tbody>${data.exception.map(r => `<tr><td>${esc(r[0])}</td><td>${esc(r[1])}</td><td>${money(r[2])}</td><td>${pill(r[4])}</td></tr>`).join('')}</tbody></table></div></section>`; }
function modal(title, body) { document.getElementById('modal').innerHTML = `<div class="modal-head"><h2>${title}</h2><button class="close" onclick="closeModal()" aria-label="Đóng">×</button></div>${body}`; document.getElementById('overlay').classList.add('open'); }
function closeModal() { document.getElementById('overlay').classList.remove('open'); }
document.addEventListener('keydown', e => { if (e.key === 'Escape')
    closeModal(); });
function detail(i) { let c = cfg[page], r = reportRows(page)[i], acts = actionsFor(page, r); modal('Chi tiết · ' + esc(r[0]), `<div class="details">${c.cols.map((x, j) => page === 'inventory' && !['stock', 'all'].includes(role) && x === 'Giá vốn bình quân' ? '' : `<div><small>${esc(x)}</small>${format(r[j], x)}</div>`).join('')}</div>${extraDetail(page, r)}${page === 'exception' ? '<div class="notice" style="margin-top:12px">Giữ lại hoặc hủy đơn, không sửa số lượng hay hình thức thanh toán.</div>' : ''}<div class="actions"><button class="btn outline" onclick="closeModal()">Đóng</button>${acts.map((a, j) => `<button class="btn ${/hủy|từ chối|thiếu hàng/i.test(a) ? 'danger' : ''}" onclick="act(${i},${j})">${esc(a)}</button>`).join('')}</div>`); }
function actionsFor(k, r) { let s = r.at(-1); if (k === 'exception')
    return s === 'Chờ xử lý' ? cfg[k].actions : []; if (k === 'shipping')
    return s === 'Chờ tạo vận đơn' ? ['Tạo vận đơn'] : s === 'Chờ bàn giao' ? ['Bàn giao'] : []; if (k === 'returns')
    return s === 'Chờ duyệt' ? ['Duyệt', 'Từ chối'] : s === 'Chờ nhận hàng' ? ['Đóng phần thiếu'] : s === 'Đã chốt' ? ['Lập đề nghị hoàn'] : []; if (k === 'receive')
    return s === 'Chờ xác nhận' ? cfg[k].actions : []; if (k === 'issue')
    return s === 'Sẵn sàng xuất kho' ? ['Bắt đầu chuẩn bị'] : s === 'Đang chuẩn bị' ? ['Xác nhận xuất kho', 'Báo thiếu hàng'] : []; if (k === 'returned')
    return s === 'Chờ kiểm nhận' ? cfg[k].actions : []; if (k === 'count') {
    if (s === 'Chờ duyệt')
        return ['account', 'all'].includes(role) ? ['Duyệt', 'Từ chối'] : [];
    if (role === 'account')
        return [];
    return s === 'Chờ đếm' ? ['Bắt đầu đếm'] : s === 'Đang đếm' ? ['Chốt đếm'] : s === 'Đã chốt đếm' ? ['Gửi duyệt'] : [];
} if (k === 'refund')
    return s === 'Chờ duyệt' ? ['Duyệt', 'Từ chối'] : s === 'Đã duyệt' ? ['Thực hiện hoàn'] : []; if (k === 'expense')
    return s === 'Hiệu lực' ? cfg[k].actions : []; if (k === 'simulator')
    return s === 'Đang giao' ? cfg[k].actions : []; return []; }
function act(i, j) { let r = data[page][i], a = actionsFor(page, r)[j]; if (!a)
    return; let k = page; let commit = s => { recordHistory(k, r[0], a, s); r[r.length - 1] = s; save(); closeModal(); render(); notify('Đã cập nhật trạng thái: ' + s); }; if (a === 'Sửa') {
    openAdd(i);
    return;
} if (a === 'Xác nhận xuất kho') {
    openIssueScan(i);
    return;
} if (a === 'Chốt đếm') {
    modal('Chốt số đếm', `<form onsubmit="event.preventDefault();data.count[${i}][3]=Number(this.qty.value);data.count[${i}][4]='Đã chốt đếm';save();closeModal();render();notify('Đã chốt số đếm')"><label>Số đếm thực tế <input name="qty" type="number" min="0" required value="${r[3]}"></label><div class="actions"><button class="btn">Chốt đếm</button></div></form>`);
    return;
} if (a === 'Xác nhận phân loại') {
    modal('Phân loại hàng nhận', `<form onsubmit="event.preventDefault();classify(${i},this)"><p>Tổng nhận: ${r[2]}</p><div class="fields">${['Đạt', 'Lỗi SX', 'Không chấp nhận'].map((x, j) => `<label>${x}<input type="number" name="q${j}" min="0" required value="${j === 0 ? r[2] : 0}"></label>`).join('')}</div><div class="actions"><button class="btn">Xác nhận</button></div></form>`);
    return;
} if (!confirm('Xác nhận thao tác: ' + a + '?'))
    return; if (a === 'Tạo vận đơn') {
    r[2] = 'VD' + r[0].replace(/\D/g, '');
    commit('Chờ bàn giao');
}
else if (a === 'Bàn giao') {
    data.simulator.push([r[0], r[2], 'Đang giao']);
    commit('Đang giao');
}
else if (k === 'simulator') {
    let s = a === 'Giao thành công' ? 'Giao thành công' : a === 'Hoàn hàng' ? 'Giao thất bại' : 'Đang giao';
    let sh = data.shipping.find(x => x[0] === r[0]);
    if (sh)
        sh[4] = s;
    commit(s);
}
else {
    let map = { 'Giữ lại hàng': 'Đã giữ lại', 'Hủy đơn': 'Đã hủy', 'Duyệt': k === 'returns' ? 'Chờ nhận hàng' : 'Đã duyệt', 'Từ chối': 'Đã từ chối', 'Đóng phần thiếu': 'Đã chốt', 'Lập đề nghị hoàn': 'Đã lập đề nghị', 'Xác nhận nhập kho': 'Đã xác nhận', 'Bắt đầu chuẩn bị': 'Đang chuẩn bị', 'Báo thiếu hàng': 'Chờ xử lý ngoại lệ', 'Bắt đầu đếm': 'Đang đếm', 'Gửi duyệt': 'Chờ duyệt', 'Thực hiện hoàn': 'Đã hoàn tiền', 'Hủy chi phí': 'Đã hủy' };
    commit(map[a] || 'Đã xử lý');
} }
function confirmIssue(i, v) { let r = data.issue[i]; r[3] = Number(v); if (r[3] !== r[2]) {
    notify('Chưa quét đủ toàn bộ số lượng. Không xuất kho.');
    return;
} r[4] = 'Đã xuất kho'; save(); closeModal(); render(); notify('Đã xác nhận xuất kho'); }
function classify(i, f) { let r = data.returned[i], a = [0, 1, 2].map(j => Number(f['q' + j].value)); if (a.reduce((x, y) => x + y, 0) !== r[2]) {
    notify('Tổng phân loại phải bằng số lượng nhận.');
    return;
} r[3] = `Đạt ${a[0]} / Lỗi ${a[1]} / Từ chối ${a[2]}`; r[4] = 'Đã kiểm nhận'; save(); closeModal(); render(); notify('Đã lưu phân loại'); }
function openAdd(i = -1) { let c = cfg[page], r = i >= 0 ? data[page][i] : []; modal(i >= 0 ? 'Sửa chi phí' : 'Tạo bản ghi', `<form onsubmit="event.preventDefault();addRow(this,${i})"><div class="fields">${c.add.map((x, j) => `<label>${esc(x)}<input required oninput="this.setCustomValidity('')" name="f${j}" ${/số lượng|giá vốn|số tiền|tồn sổ|số đếm/i.test(x) ? `type="number" min="${/số tiền|số lượng/i.test(x) ? 1 : 0}" step="1"` : 'type="text"'} value="${esc(r[j] ?? '')}"></label>`).join('')}</div><div class="actions"><button class="btn outline" type="button" onclick="closeModal()">Hủy</button><button class="btn" type="submit">Lưu</button></div></form>`); }
function addRow(f, i) { let c = cfg[page], r = c.add.map((x, j) => f['f' + j].type === 'number' ? Number(f['f' + j].value) : f['f' + j].value.trim()); if (data[page].some((x, j) => j !== i && x[0] === r[0])) {
    f['f0'].setCustomValidity('Mã đã tồn tại, hãy nhập mã khác.');
    f['f0'].reportValidity();
    return;
} if (r.some(v => typeof v === 'string' && !v)) {
    notify('Không được để trống dữ liệu.');
    return;
} r.push({ receive: 'Chờ xác nhận', count: 'Chờ đếm', pay: 'Đã ghi nhận', expense: 'Hiệu lực' }[page]); if (i >= 0)
    data[page][i] = r;
else
    data[page].unshift(r); save(); closeModal(); render(); notify('Đã lưu dữ liệu'); }
function exportCSV() { let c = cfg[page]; let csv = [c.cols, ...reportRows(page)].map(r => r.map(v => '"' + String(v).replace(/"/g, '""') + '"').join(',')).join('\r\n'); let u = URL.createObjectURL(new Blob(['\ufeff' + csv], { type: 'text/csv;charset=utf-8' })); let a = document.createElement('a'); a.href = u; a.download = page + '.csv'; a.click(); setTimeout(() => URL.revokeObjectURL(u), 1000); notify('Đã xuất báo cáo CSV'); }
;
if (!allowed(page)) {
    changeRole(role);
}
else {
    document.getElementById('role').value = role;
    updateProfileUI();
    nav();
    render();
}
