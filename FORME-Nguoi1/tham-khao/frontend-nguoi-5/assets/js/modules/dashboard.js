/* Cấu hình màn hình theo phân hệ dashboard */
Object.assign(cfg, {
dashboard:{t:'Tổng quan kinh doanh',uc:'UC24',g:'dashboard',roles:['account','admin'],desc:'Theo dõi tình hình hoạt động và hiệu quả kinh doanh.'}
});

// V2.4: sample series for preview; replace these with backend response after integration.
const dashboardRevenue = [24, 55, 51, 100, 80, 143].map((value,i)=>({label:`Tháng ${7+i}`,value}));
const dashboardOrderStates = [
 {label:'Hoàn thành',value:188,color:'#63A7EA'},
 {label:'Đang giao',value:92,color:'#0C1B48'},
 {label:'Chờ xử lý',value:62,color:'#F2EA1E'}
];
function renderRevenueChart(){
 const points=dashboardRevenue.map((d,i)=>({ ...d,x:40+i*88,y:155-d.value*.9 }));
 const line=points.slice(1).reduce((p,d,i)=>{const a=points[i],m=(a.x+d.x)/2;return p+` C${m} ${a.y} ${m} ${d.y} ${d.x} ${d.y}`;},`M${points[0].x} ${points[0].y}`);
 return `<div class="chart-interactive" id="revenueChart"><svg class="chart" viewBox="0 0 500 190" aria-label="Doanh thu từng tháng"><defs><linearGradient id="revenueFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#63A7EA" stop-opacity=".45"/><stop offset="1" stop-color="#63A7EA" stop-opacity="0"/></linearGradient></defs>${[0,1,2,3].map(i=>`<path d="M38 ${20+i*45} H480" stroke="#d9e4f1" stroke-dasharray="4 4"/><text x="3" y="${24+i*45}" fill="#788aa5" font-size="11">${150-i*50}</text>`).join('')}<path d="${line} V155 H40Z" fill="url(#revenueFill)"/><path d="${line}" fill="none" stroke="#367dcb" stroke-width="3" stroke-linecap="round"/>${points.map((d,i)=>`<g class="chart-hit" tabindex="0" role="button" data-chart-index="${i}" aria-label="${d.label}: ${d.value} triệu đồng"><rect x="${d.x-40}" y="10" width="80" height="175" fill="transparent"/><line class="chart-guide" x1="${d.x}" x2="${d.x}" y1="15" y2="155"/><circle class="chart-point" cx="${d.x}" cy="${d.y}" r="4"/><text x="${d.x}" y="180" text-anchor="middle" fill="#788aa5" font-size="11">T${7+i}</text></g>`).join('')}</svg><div class="chart-tip" role="status" hidden></div></div>`;
}
function renderOrderChart(){
 const total=dashboardOrderStates.reduce((s,d)=>s+d.value,0);let offset=0;
 const arcs=dashboardOrderStates.map((d,i)=>{let fraction=d.value/total*100;let a=`<circle class="donut-segment" cx="80" cy="80" r="57" pathLength="100" stroke="${d.color}" stroke-dasharray="${fraction} ${100-fraction}" stroke-dashoffset="${-offset}" transform="rotate(-90 80 80)" tabindex="0" role="button" data-chart-index="${i}" aria-label="${d.label}: ${d.value} đơn hàng"/>`;offset+=fraction;return a;}).join('');
 return `<div class="chart-interactive" id="orderChart"><svg class="donut-chart" viewBox="0 0 160 160" aria-label="Trạng thái đơn hàng">${arcs}<g pointer-events="none"><text id="donutValue" x="80" y="80" text-anchor="middle" fill="#0c1b48" font-size="25" font-weight="700">${total}</text><text id="donutLabel" x="80" y="95" text-anchor="middle" fill="#6b7c99" font-size="11">Đơn hàng</text></g></svg><div class="legend">${dashboardOrderStates.map((d,i)=>`<button type="button" class="chart-legend-btn" data-chart-index="${i}"><i class="dot" style="background:${d.color}"></i>${d.label}</button>`).join('')}</div><div class="chart-tip" role="status" hidden></div></div>`;
}
function bindDashboardCharts(){
 for(const [id,series,isOrder] of [['revenueChart',dashboardRevenue,false],['orderChart',dashboardOrderStates,true]]){
  const root=document.getElementById(id);if(!root)continue;
  const tip=root.querySelector('.chart-tip');const targets=[...root.querySelectorAll('[data-chart-index]')];let pinned=null;
  const total=series.reduce((s,d)=>s+d.value,0);
  function show(index){const d=series[index];if(!d)return;targets.forEach(t=>t.classList.toggle('selected',Number(t.dataset.chartIndex)===index));tip.hidden=false;tip.innerHTML=isOrder?`${d.label}<strong>${d.value.toLocaleString('vi-VN')} đơn · ${(d.value/total*100).toLocaleString('vi-VN',{maximumFractionDigits:1})}%</strong>`:`${d.label}<strong>${(d.value*1000000).toLocaleString('vi-VN')} đ</strong>`;
   const box=root.getBoundingClientRect();let x=box.width/2,y=4;
   if(!isOrder){const p=targets[index].querySelector('.chart-point').getBoundingClientRect();x=p.left+p.width/2-box.left;y=p.top-box.top-tip.offsetHeight-10;if(y<0)y=p.bottom-box.top+8;}
   else{root.querySelector('#donutValue').textContent=d.value;root.querySelector('#donutLabel').textContent=d.label;y=0;}
   tip.style.left=Math.max(0,Math.min(box.width-tip.offsetWidth,x-tip.offsetWidth/2))+'px';tip.style.top=y+'px';
  }
  function hide(){tip.hidden=true;targets.forEach(t=>t.classList.remove('selected'));if(isOrder){root.querySelector('#donutValue').textContent=total;root.querySelector('#donutLabel').textContent='Đơn hàng';}}
  function restore(){if(pinned===null)hide();else show(pinned);}
  targets.forEach(t=>{const i=Number(t.dataset.chartIndex);t.addEventListener('pointerenter',()=>show(i));t.addEventListener('pointerleave',restore);t.addEventListener('focus',()=>show(i));t.addEventListener('blur',restore);t.addEventListener('click',()=>{pinned=pinned===i?null:i;restore();});t.addEventListener('keydown',e=>{if(e.key==='Escape'){pinned=null;hide();}else if((e.key==='Enter'||e.key===' ')&&t.tagName.toLowerCase()!=='button'){e.preventDefault();pinned=pinned===i?null:i;restore();}});});
  root.addEventListener('pointerleave',restore);document.addEventListener('pointerdown',e=>{if(!root.contains(e.target)){pinned=null;hide();}});
 }
}
