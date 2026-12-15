/* Presentation only: all data comes from Django-rendered DOM. No requests, no mock data. */
(() => {
  'use strict';
  const q = (s, root = document) => root.querySelector(s);
  const qa = (s, root = document) => [...root.querySelectorAll(s)];
  const NS = 'http://www.w3.org/2000/svg';
  const svg = (tag, attrs = {}, label) => { const el = document.createElementNS(NS, tag); for (const [k,v] of Object.entries(attrs)) el.setAttribute(k, String(v)); if (label !== undefined) el.textContent = label; return el; };
  const html = (tag, cls, label) => { const el = document.createElement(tag); if (cls) el.className = cls; if (label !== undefined) el.textContent = label; return el; };
  const money = n => n.toLocaleString('vi-VN', {maximumFractionDigits: 0}) + ' đ';
  const icons = { dashboard: '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>', sales:'<path d="M5 4h14v16H5zM8 8h8M8 12h8M8 16h5"/>', stock:'<path d="M3 7l9-4 9 4v11l-9 4-9-4zM3 7l9 4 9-4M12 11v11"/>', account:'<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 10h18M7 15h4"/>', report:'<path d="M4 3v17h17M8 16v-5M13 16V7M18 16V4"/>', shipping:'<path d="M3 6h12v12H3zM15 10h4l3 4v4h-7"/><circle cx="7" cy="19" r="2"/><circle cx="18" cy="19" r="2"/>', user:'<circle cx="12" cy="8" r="4"/><path d="M4 21v-2a8 8 0 0116 0v2"/>' };
  const kind = m => m === 'dashboard' ? 'dashboard' : m.startsWith('bc_') ? 'report' : m === 'nguoi_dung' ? 'user' : m === 'giao_hang' ? 'shipping' : ['ghi_thu','cong_no','hoan_tien','chi_phi','bang_gia','chinh_sach'].includes(m) ? 'account' : ['xuat_kho','nhap_thanh_pham','nhan_hang','kiem_ke','tra_cuu_ton','san_pham'].includes(m) ? 'stock' : 'sales';
  qa('.thanh-ben [data-menu]').forEach(a => { const icon = svg('svg', {viewBox:'0 0 24 24',fill:'none',stroke:'currentColor','stroke-width':1.7,'stroke-linecap':'round','stroke-linejoin':'round','aria-hidden':'true'}); icon.innerHTML = icons[kind(a.dataset.menu)]; a.prepend(icon); });
  qa('[data-ho-ten]').forEach(a => { const words = a.dataset.hoTen.trim().split(/\s+/); a.textContent = Array.from(words.at(-1) || '?')[0].toLocaleUpperCase('vi-VN'); });
  const menu = q('.v25-hamb'), side = q('#v25-sidebar'), scrim = q('.v25-scrim');
  if (menu && side && scrim) {
    const mobile = matchMedia('(max-width:800px)');
    const setMenu = (open, focus = false) => { document.body.classList.toggle('v25-menu-open', open); menu.setAttribute('aria-expanded', String(open)); scrim.hidden = !open; side.inert = mobile.matches && !open; if(focus) (open ? q('.v25-sidebar-close') : menu).focus(); };
    setMenu(false); menu.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') !== 'true', true)); q('.v25-sidebar-close').addEventListener('click', () => setMenu(false, true)); scrim.addEventListener('click', () => setMenu(false, true)); mobile.addEventListener('change', () => setMenu(false));
    document.addEventListener('keydown', e => { if(e.key==='Escape' && menu.getAttribute('aria-expanded')==='true') setMenu(false,true); });
  }
  const profile = q('.menu-tai-khoan');
  if (profile) { document.addEventListener('click', e => { if (!profile.contains(e.target) || e.target.closest('[data-mo-hop-thoai]')) profile.open = false; }); document.addEventListener('keydown', e => { if (e.key === 'Escape' && profile.open) { profile.open = false; q('summary',profile).focus(); } }); }
  function bindSelection(targets, show, reset) {
    let pinned = null;
    const update = i => { targets.forEach(t => { const chosen = Number(t.dataset.index) === i; t.classList.toggle('selected',chosen); t.setAttribute('aria-pressed',String(chosen)); }); i === null ? reset() : show(i); };
    targets.forEach(t => { const i=Number(t.dataset.index); t.addEventListener('pointerenter',()=>update(i)); t.addEventListener('pointerleave',()=>update(pinned)); t.addEventListener('focus',()=>update(i)); t.addEventListener('blur',()=>update(pinned)); t.addEventListener('click',()=>{pinned=pinned===i?null:i;update(pinned);}); t.addEventListener('keydown',e=>{if(e.key==='Escape'){pinned=null;update(null);} else if(t.tagName.toLowerCase()!=='button' && ['Enter',' '].includes(e.key)){e.preventDefault();t.dispatchEvent(new MouseEvent('click'));}}); });
  }
  function renderRevenue() {
    const root=q('#v25-revenue'), fallback=q('.bieu-do-cot'); if(!root || !fallback) return;
    const data=qa('.cot-bieu-do',fallback).map(el=>({label:q('.nhan-cot',el).textContent.trim(), value:Number(q('.gia-tri',el).dataset.value)})); if(!data.length || data.some(d=>!Number.isFinite(d.value))) return;
    const W=560,H=220,L=72,R=18,T=18,B=38;
    let min=Math.min(0,...data.map(d=>d.value)), max=Math.max(0,...data.map(d=>d.value)); if(min===max) max=1;
    const x=i=>L+(W-L-R)*(data.length===1?.5:i/(data.length-1)); const y=v=>T+(max-v)/(max-min)*(H-T-B); const zero=y(0);
    const plot=svg('svg',{viewBox:`0 0 ${W} ${H}`,role:'group','aria-label':'Biểu đồ doanh thu theo tháng'});
    const defs=svg('defs'), grad=svg('linearGradient',{id:'v25-area',x1:'0',y1:'0',x2:'0',y2:'1'}); grad.append(svg('stop',{offset:'0','stop-color':'#63a7ea','stop-opacity':.48}),svg('stop',{offset:'1','stop-color':'#63a7ea','stop-opacity':.04}));defs.append(grad);plot.append(defs);
    for(let i=0;i<=4;i++){let v=max-(max-min)*i/4, yy=y(v);plot.append(svg('path',{d:`M${L} ${yy}H${W-R}`,stroke:'#d9e4f1','stroke-dasharray':'4 4'}),svg('text',{x:L-8,y:yy+4,'text-anchor':'end',fill:'#526580','font-size':11},(v/1e6).toLocaleString('vi-VN',{maximumFractionDigits:2})));}
    const pts=data.map((d,i)=>[x(i),y(d.value)]), line=pts.map(([a,b],i)=>`${i?'L':'M'}${a} ${b}`).join(' ');
    plot.append(svg('path',{d:`${line} L${pts.at(-1)[0]} ${zero} L${pts[0][0]} ${zero}Z`,fill:'url(#v25-area)'}),svg('path',{d:line,fill:'none',stroke:'#367dcb','stroke-width':3,'stroke-linejoin':'round','stroke-linecap':'round'}));
    const targets=[];data.forEach((d,i)=>{const [xx,yy]=pts[i];const g=svg('g',{class:'v25-chart-hit',tabindex:0,role:'button','data-index':i,'aria-label':`${d.label}: ${money(d.value)}`,'aria-pressed':'false'}); const hitWidth=(W-L-R)/Math.max(1,data.length-1);g.append(svg('rect',{x:Math.max(0,xx-hitWidth/2),y:T,width:Math.min(hitWidth,W-Math.max(0,xx-hitWidth/2)),height:H-T,fill:'transparent'}),svg('line',{class:'v25-chart-guide',x1:xx,x2:xx,y1:T,y2:H-B}),svg('circle',{class:'v25-chart-point',cx:xx,cy:yy,r:4}),svg('text',{x:xx,y:H-12,'text-anchor':'middle',fill:'#526580','font-size':12},d.label));plot.append(g);targets.push(g);});
    const tip=html('div','v25-chart-tip','Di chuột hoặc chọn điểm trên biểu đồ để xem doanh thu.');tip.setAttribute('role','status');root.append(plot,tip);fallback.hidden=true;fallback.style.display='none';bindSelection(targets,i=>{tip.textContent='';tip.append(document.createTextNode(data[i].label+' · '),html('strong','',money(data[i].value)));},()=>{tip.textContent='Di chuột hoặc chọn điểm trên biểu đồ để xem doanh thu.';});
  }
  function renderOrders() {
    const root=q('#v25-orders');if(!root)return;const table=root.nextElementSibling;
    const rows=qa('tr[data-trang-thai]',table);const data=rows.map(r=>({label:r.cells[0].textContent.trim(),value:Number(r.cells[1].textContent.trim())}));if(!data.length||data.some(d=>!Number.isFinite(d.value)||d.value<0))return;
    const colors=['#63a7ea','#0c1b48','#f2ea1e','#367dcb','#1e8e5a','#d97706','#9b6bd3','#94a3b8','#c0392b'];const total=data.reduce((a,b)=>a+b.value,0);const plot=svg('svg',{viewBox:'0 0 160 160',class:'v25-donut',role:'group','aria-label':'Biểu đồ trạng thái đơn hàng'});plot.append(svg('circle',{cx:80,cy:80,r:57,fill:'none',stroke:'#e4ebf4','stroke-width':17}));
    const targets=[], legend=html('div','v25-order-legend');let off=0;
    data.forEach((d,i)=>{const color=colors[i%colors.length];if(total && d.value){const frac=d.value/total*100;const seg=svg('circle',{class:'v25-donut-segment',cx:80,cy:80,r:57,pathLength:100,stroke:color,'stroke-dasharray':`${frac} ${100-frac}`,'stroke-dashoffset':-off,transform:'rotate(-90 80 80)',tabindex:0,role:'button','data-index':i,'aria-label':`${d.label}: ${d.value} đơn`,'aria-pressed':'false'});off+=frac;plot.append(seg);targets.push(seg);}const b=html('button','');b.type='button';b.dataset.index=i;b.setAttribute('aria-pressed','false');const dot=html('i','v25-dot');dot.style.background=color;b.append(dot,document.createTextNode(d.label));legend.append(b);targets.push(b);});
    const value=svg('text',{x:80,y:80,'text-anchor':'middle',fill:'#0c1b48','font-size':25,'font-weight':700,'pointer-events':'none'},total);plot.append(value,svg('text',{x:80,y:96,'text-anchor':'middle',fill:'#526580','font-size':11,'pointer-events':'none'},'Đơn hàng'));
    const tip=html('div','v25-chart-tip',total?'Chọn trạng thái để xem số đơn.':'Không có đơn trong dữ liệu hiển thị.');tip.setAttribute('role','status');root.append(plot,legend,tip);bindSelection(targets,i=>{value.textContent=data[i].value;tip.textContent='';tip.append(document.createTextNode(data[i].label+' · '),html('strong','',`${data[i].value} đơn (${(total?data[i].value/total*100:0).toLocaleString('vi-VN',{maximumFractionDigits:1})}%)`));},()=>{value.textContent=total;tip.textContent=total?'Chọn trạng thái để xem số đơn.':'Không có đơn trong dữ liệu hiển thị.';});
  }
  renderRevenue();renderOrders();
})();
