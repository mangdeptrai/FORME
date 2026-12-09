/* Cấu hình màn hình theo phân hệ bao-cao */
Object.assign(cfg, {
revenue:{t:'Báo cáo doanh thu',uc:'UC23.1',g:'report',roles:['account','admin'],desc:'Doanh thu chỉ ghi nhận khi giao thành công.',cols:['Kỳ','Doanh thu bán hàng','Chiết khấu','Hàng trả lại','Doanh thu thuần'],rows:[['12/2026',11000000,330000,0,10670000]],report:true},
debtreport:{t:'Báo cáo công nợ',uc:'UC23.2',g:'report',roles:['account','admin'],desc:'Tổng hợp khoản phải thu và nợ quá hạn.',cols:['Khách hàng','Dư nợ','Nợ quá hạn'],rows:[['Cửa hàng B',6000000,0],['Shop Mộc',4500000,4500000],['Shop An Nhiên',2500000,0]],report:true},
stockreport:{t:'Báo cáo tồn kho',uc:'UC23.3',g:'report',roles:['account','admin'],desc:'Tổng hợp tồn kho và số lượng khả dụng.',cols:['SKU','Tồn thực tế','Đã giữ','Khả dụng'],rows:[['A-DEN-M',350,50,300],['A-TRANG-M',300,50,250],['B-XANH-L',190,30,160]],report:true},
profit:{t:'Kết quả kinh doanh',uc:'UC23.4',g:'report',roles:['account','admin'],desc:'Tổng hợp doanh thu thuần, giá vốn, lợi nhuận và chi phí.',cols:['Chỉ tiêu','Giá trị'],rows:[['Doanh thu thuần',10670000],['Giá vốn hàng bán',7000000],['Lợi nhuận gộp',3670000],['Chi phí kinh doanh',1550000],['Kết quả kinh doanh',2120000]],report:true}
});
