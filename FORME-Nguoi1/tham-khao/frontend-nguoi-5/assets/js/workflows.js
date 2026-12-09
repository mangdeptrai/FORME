const workflowNotes = {
  "exception": [
    "Kiểm tra lý do ngoại lệ, thời hạn giữ hàng và tồn khả dụng.",
    "Giữ lại hàng hoặc hủy đơn. Không sửa số lượng hay hình thức thanh toán."
  ],
  "shipping": [
    "Chỉ tạo vận đơn sau xuất kho.",
    "Tạo vận đơn → Bàn giao → Cập nhật trạng thái."
  ],
  "returns": [
    "Đối chiếu yêu cầu và đơn gốc.",
    "Duyệt / từ chối; theo dõi số lượng nhận và đóng phần thiếu."
  ],
  "receive": [
    "Kiểm tra SKU, số lượng và giá vốn nhập.",
    "Lập phiếu → Xác nhận nhập kho. Giá vốn bình quân được xác định theo quy tắc nhập kho."
  ],
  "issue": [
    "Kiểm tra từng SKU và số đã quét.",
    "Chuẩn bị → Quét đủ tất cả SKU → Xác nhận xuất nguyên đơn."
  ],
  "returned": [
    "Phân loại Đạt, Lỗi SX và Không chấp nhận.",
    "Kiểm nhận theo từng đợt; chốt giá trị trả sau khi hoàn tất kiểm nhận."
  ],
  "count": [
    "Chụp tồn sổ sách, kiểm đếm và chốt số đếm.",
    "Gửi kế toán duyệt; người lập khác người duyệt."
  ],
  "inventory": [
    "Tồn khả dụng = tồn thực tế − đã giữ.",
    "Chỉ nhân viên kho được xem giá vốn."
  ],
  "pay": [
    "Khoản thu cần mã tham chiếu duy nhất.",
    "Đối chiếu số còn phải thu trước khi ghi nhận."
  ],
  "debt": [
    "Theo dõi khoản phải thu, ngày đến hạn và số dư.",
    "Mở chi tiết để đối chiếu khoản phải thu."
  ],
  "refund": [
    "Kiểm tra đề nghị và người lập.",
    "Duyệt hoặc từ chối trước khi thực hiện hoàn."
  ],
  "expense": [
    "Ghi nhận chi phí theo ngày, nội dung và số tiền.",
    "Sửa hoặc hủy chi phí có xác nhận."
  ],
  "revenue": [
    "Doanh thu bán hàng − chiết khấu − hàng trả lại.",
    "Không ghi nhận doanh thu khi chưa giao thành công."
  ],
  "debtreport": [
    "Tổng hợp dư nợ và nợ quá hạn theo khách hàng.",
    "Dữ liệu chỉ đọc."
  ],
  "stockreport": [
    "Đối chiếu tồn thực tế, đã giữ và khả dụng.",
    "Dữ liệu chỉ đọc."
  ],
  "profit": [
    "Doanh thu thuần − giá vốn = lợi nhuận gộp.",
    "Lợi nhuận gộp − chi phí = kết quả kinh doanh."
  ],
  "simulator": [
    "Mô phỏng phản hồi của đơn vị vận chuyển.",
    "Không gửi webhook thật hay giao dịch thật."
  ]
};

const scanLines = {DH002:[['A-DEN-M',50],['A-TRANG-M',50]], DH009:[['B-XANH-L',50]]};
function getHistory(){try{return JSON.parse(localStorage.getItem('forme-history-v2'))||{}}catch{return {}}}
function recordHistory(k,id,action,state){const h=getHistory();const key=k+':'+id;(h[key]??=[]).push({action,state,time:new Date().toLocaleString('vi-VN')});localStorage.setItem('forme-history-v2',JSON.stringify(h));}
function pageOverview(k,rows){const c=cfg[k], note=workflowNotes[k]||[];const hasStatus=c.cols?.includes('Trạng thái');const waiting=hasStatus?rows.filter(r=>/chờ|chuẩn bị|sẵn sàng/i.test(r.at(-1))).length:0;const bad=hasStatus?rows.filter(r=>/quá hạn|thất bại|thiếu hàng/i.test(r.at(-1))).length:0;let metrics=[['Tổng bản ghi',rows.length],['Cần xử lý',hasStatus?waiting:'—'],['Cảnh báo',hasStatus?bad:'—']];if(k==='inventory'||k==='stockreport'){const shift=k==='inventory'?2:1;metrics=[['Tồn thực tế',rows.reduce((n,r)=>n+r[shift],0)],['Đã giữ',rows.reduce((n,r)=>n+r[shift+1],0)],['Khả dụng',rows.reduce((n,r)=>n+r[shift+2],0)]]}if(k==='debt'||k==='debtreport'){metrics=[['Dư nợ',money(rows.reduce((n,r)=>n+r[2-(k==='debtreport'?1:0)],0))],['Nợ quá hạn',money(rows.reduce((n,r)=>n+(k==='debt'?(r[4]==='Quá hạn'?r[2]:0):r[2]),0))],['Số dòng',rows.length]]}return `<div class="module-summary">${metrics.map(([label,value])=>`<div class="card"><div class="caption">${label}</div><strong>${value}</strong></div>`).join('')}</div><section class="panel workflow"><div><div class="section-label">QUY TRÌNH NGHIỆP VỤ</div><h2>${esc(note[0]||c.t)}</h2><p class="sub">${esc(note[1]||'')}</p></div></section>`}
function extraDetail(k,r){const h=getHistory()[k+':'+r[0]]||[];let extra='';if(k==='issue'&&scanLines[r[0]])extra=`<h3>Chi tiết SKU cần xuất</h3><table><thead><tr><th>SKU</th><th>Số lượng yêu cầu</th></tr></thead><tbody>${scanLines[r[0]].map(([sku,n])=>`<tr><td>${sku}</td><td>${n}</td></tr>`).join('')}</tbody></table>`;if(k==='inventory')extra='<p class="notice">Tồn khả dụng = tồn thực tế − tồn đã giữ. Giá vốn chỉ dành cho vai trò kho.</p>';if(k==='count')extra=`<p class="notice">Chênh lệch kiểm kê: ${Number(r[3])-Number(r[2])} sản phẩm. Người lập và người duyệt phải khác nhau.</p>`;return extra+`<div class="history"><h3>Lịch sử thao tác</h3>${h.length?h.map(x=>`<div class="history-item"><b>${esc(x.action)}</b><small>${esc(x.time)} · ${esc(x.state)}</small></div>`).join(''):'<p class="sub">Chưa có thao tác mới.</p>'}</div>`;}
function openIssueScan(i){const r=data.issue[i], lines=scanLines[r[0]];if(!lines){notify('Chưa có danh sách SKU cho đơn này.');return;}modal('Quét SKU – '+esc(r[0]),`<p class="notice">Phải khớp số lượng của từng SKU. Không xuất một phần đơn.</p><form onsubmit="event.preventDefault();submitIssueScan(${i},this)"><div class="fields">${lines.map(([sku,n],j)=>`<label>${sku} · cần ${n}<input type="number" name="sku${j}" min="0" step="1" required value="0" oninput="this.setCustomValidity('')"></label>`).join('')}</div><div class="actions"><button type="button" class="btn outline" onclick="closeModal()">Đóng</button><button class="btn" type="submit">Kiểm tra và xuất</button></div></form>`)}
function submitIssueScan(i,form){const r=data.issue[i],lines=scanLines[r[0]];for(let j=0;j<lines.length;j++){const el=form['sku'+j];if(Number(el.value)!==lines[j][1]){el.setCustomValidity('SKU '+lines[j][0]+' phải có đúng '+lines[j][1]+' sản phẩm.');el.reportValidity();return;}}recordHistory('issue',r[0],'Xác nhận xuất theo SKU','Đã xuất kho');confirmIssue(i,lines.reduce((n,x)=>n+x[1],0));}
