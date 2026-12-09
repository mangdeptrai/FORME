**HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG**

**KHOA: TÀI CHÍNH KẾ TOÁN**

**BÀI TẬP LỚN MÔN HỌC: PHÂN TÍCH THIẾT KẾ**

**HỆ THỐNG THÔNG TIN QUẢN LÝ**

**LỚP: D24 –**** ****NHÓM 03**

**ĐỀ TÀI: PHÂN TÍCH VÀ THIẾT KẾ WEBSITE QUẢN LÝ**

**BÁN SỈ QUẦN ÁO CHO DOANH NGHIỆP TỰ SẢN XUẤT**

| ***Giảng viên hướng dẫn:*** ***Sinh viên thực hiện:*** | ***Trần Quốc Khánh*** ***Nguyễn Thị Minh Thanh - B24DCTC094*** ***Nguyễn Thị Hải Phượng - B24DCTC085*** ***Trần Gia Trung - B24DCTC112*** ***Hoàng Hương Giang - B24DCTC027*** ***Nguyễn Hoàng Minh Trang - B24DCTC104*** |  |
| --- | --- | --- |

**MỤC LỤC**

	**LỜI MỞ ĐẦU**	**1**

	**CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI, TÁC NHÂN, USE CASE VÀ MODULE CHỨC NĂNG**	**4**

	1.1. Mô tả bài toán	4

	1.1.1. Khảo sát hiện trạng	4

	1.1.2. Mô tả hệ thống đề xuất	4

	1.1.3. Yêu cầu chức năng	4

	1.1.4. Yêu cầu phi chức năng	5

	1.1.5. Ví dụ minh họa xuyên suốt	6

	1.2. Danh sách tác nhân và mô tả	6

	1.3. Thuật ngữ và quy tắc nghiệp vụ	7

	1.3.1. Bảng thuật ngữ	7

	1.3.2. Quy tắc nghiệp vụ	8

	1.4. Phân rã chức năng của hệ thống	11

	1.5. Biểu đồ Use Case tổng quát	14

	1.6. Phân chia module chức năng	15

	**CHƯƠNG 2. ĐẶC TẢ USE CASE THEO MODULE CHỨC NĂNG**	**18**

	2.1. Mô tả Use Case tổng quát	18

	2.2. Đặc tả Use Case theo từng module	22

	2.2.1. Module M1 – Tài khoản và người dùng	23

	2.2.2. Module M2 – Hàng hóa và chính sách bán	25

	2.2.3. Module M3 – Bán hàng	28

	2.2.4. Module M4 – Kho và giao hàng	34

	2.2.5. Module M5 – Tài chính và công nợ	39

	2.2.6. Module M6 – Hậu bán hàng	45

	2.2.7. Module M7 – Báo cáo quản trị	48

	**CHƯƠNG 3. BIỂU ĐỒ HÀNH VI THEO MODULE CHỨC NĂNG**	**52**

	3.1. Nguyên tắc xây dựng biểu đồ	52

	3.2. Module M1 – Tài khoản và người dùng	53

	3.2.1. Biểu đồ tuần tự UC02 – Đăng nhập	54

	3.3. Module M3 – Bán hàng	54

	3.3.1. Biểu đồ hoạt động UC07 – Đặt hàng sỉ	55

	3.3.2. Biểu đồ tuần tự UC07 – Đặt hàng sỉ	56

	3.3.3. Biểu đồ giao tiếp UC07 – Đặt hàng sỉ	57

	3.3.4. Biểu đồ trạng thái đối tượng DonHang	58

	3.3.5. Biểu đồ trạng thái đối tượng GiuHang	58

	3.4. Module M4 – Kho và giao hàng	59

	3.4.1. Biểu đồ hoạt động UC15 – Nhập kho thành phẩm	60

	3.4.2. Biểu đồ hoạt động UC16 – Xuất kho theo đơn	61

	3.4.3. Biểu đồ tuần tự UC16 – Xuất kho theo đơn	62

	3.4.4. Biểu đồ tuần tự UC13 – Quản lý giao hàng và ghi nhận khi giao thành công	63

	3.5. Module M5 – Tài chính và công nợ	63

	3.5.1. Biểu đồ hoạt động UC08 – Thanh toán trực tuyến	64

	3.5.2. Biểu đồ tuần tự UC08 – Thanh toán trực tuyến	65

	3.5.3. Biểu đồ giao tiếp UC08 – Thanh toán trực tuyến	66

	3.5.4. Biểu đồ tuần tự UC19 – Ghi nhận thanh toán thủ công	66

	3.5.5. Biểu đồ trạng thái đối tượng GiaoDichThanhToan	68

	3.5.6. Biểu đồ trạng thái đối tượng KhoanPhaiThu	68

	3.6. Module M6 – Hậu bán hàng	69

	3.6.1. Biểu đồ hoạt động UC14 và UC17 – Trả hàng sau khi giao thành công	69

	3.6.2. Biểu đồ tuần tự UC14 và UC17 – Trả hàng	70

	3.6.3. Biểu đồ trạng thái đối tượng YeuCauHuyTra	72

	3.7. Module M7 – Báo cáo quản trị	72

	3.7.1. Biểu đồ hoạt động UC23.4 – Lập báo cáo kết quả kinh doanh	73

	3.7.2. Biểu đồ tuần tự UC23.4 – Báo cáo kết quả kinh doanh	74

	3.8. Đối chiếu biểu đồ với đặc tả Use Case	74

	**CHƯƠNG 4. BIỂU ĐỒ LỚP VÀ KIẾN TRÚC HỆ THỐNG**	**76**

	4.1. Phạm vi và nguyên tắc mô hình hóa	76

	4.2. Các quyết định hợp nhất và chuẩn hóa	77

	4.3. Biểu đồ lớp theo cụm	78

	4.4. Mô tả chi tiết các lớp	79

	4.4.1. Nhóm người dùng (module M1, M2)	79

	4.4.2. Nhóm sản phẩm (module M2, M4)	82

	4.4.3. Nhóm đơn hàng (module M3)	84

	4.4.4. Nhóm kho (module M4)	86

	4.4.5. Nhóm giao hàng (module M4)	89

	4.4.6. Nhóm tài chính (module M5)	89

	4.4.7. Nhóm hậu bán hàng (module M6)	91

	4.5. Quan hệ giữa các lớp và bội số	93

	4.6. Các kiểu liệt kê (Enumeration)	95

	4.7. Quy tắc nghiệp vụ xuyên suốt	96

	4.8. Kiến trúc hệ thống	97

	**CHƯƠNG 5. THIẾT KẾ CƠ SỞ DỮ LIỆU**	**101**

	5.1. Chuyển đổi biểu đồ lớp thành mô hình quan hệ	101

	5.1.1. Quy tắc chuyển đổi	101

	5.1.2. Quy ước đặt tên và kiểu dữ liệu	101

	5.2. Danh sách các bảng	102

	5.3. Sơ đồ thực thể liên kết (ERD)	103

	5.4. Chi tiết các bảng và cột	106

	5.4.1. Nhóm tài khoản và khách hàng	106

	5.4.2. Nhóm sản phẩm và giá	107

	5.4.3. Nhóm bán hàng	109

	5.4.4. Nhóm kho và giao hàng	112

	5.4.5. Nhóm tài chính	114

	5.4.6. Nhóm hậu bán hàng	116

	5.5. Khóa và ràng buộc toàn vẹn	118

	5.5.1. Khóa chính và khóa ngoại	118

	5.5.2. Ràng buộc UNIQUE, CHECK và quy ước dữ liệu	120

	5.5.3. Kiểm soát toàn vẹn cho các nghiệp vụ trọng yếu	123

	5.5.4. Thuộc tính dẫn xuất không lưu thành cột	125

	5.5.5. Chuẩn hóa	126

	**CHƯƠNG 6. THIẾT KẾ GIAO DIỆN**	**127**

	6.1. Quy ước thiết kế giao diện	127

	6.2. Danh mục màn hình	127

	6.3. Giao diện phía khách hàng	128

	KH-01 – Đăng nhập (module M1)	128

	KH-02 – Danh sách sản phẩm (module M3)	128

	KH-03 – Chi tiết sản phẩm (module M3)	129

	KH-04 – Giỏ hàng và đặt hàng (module M3)	130

	KH-05 – Đơn hàng và thanh toán (module M3, M5)	130

	6.4. Giao diện nội bộ	131

	NB-01 – Hàng đợi bán hàng – đơn ngoại lệ (module M3, M6)	131

	NB-02 – Xuất kho theo đơn (module M4)	132

	NB-03 – Công nợ và ghi nhận thu (module M5)	133

	NB-04 – Chính sách hạng (module M2)	133

	NB-05 – Dashboard (module M7)	134

	6.5. Ánh xạ chức năng tới màn hình	135

	6.6. Kiểm tra tính nhất quán của giao diện	136

	**KẾT LUẬN**	**137**

	**PHỤ LỤC. TÌNH HUỐNG KIỂM THỬ NGHIỆP VỤ ĐỀ XUẤT**	**138**

	**TÀI LIỆU THAM KHẢO**	**140**

# DANH MỤC TỪ VIẾT TẮT

| **STT** | **Từ viết tắt** | **Diễn giải** |
| --- | --- | --- |
| 1 | API | Application Programming Interface – giao diện lập trình ứng dụng |
| 2 | BFD | Business Function Diagram – sơ đồ phân rã chức năng |
| 3 | BR | Business Rule – quy tắc nghiệp vụ |
| 4 | CK | Chiết khấu |
| 5 | CSDL | Cơ sở dữ liệu |
| 6 | ERD | Entity Relationship Diagram – sơ đồ thực thể liên kết |
| 7 | HTTT | Hệ thống thông tin |
| 8 | HTTPS | Giao thức truyền siêu văn bản bảo mật |
| 9 | KH | Khách hàng |
| 10 | MOQ | Minimum Order Quantity – số lượng đặt tối thiểu |
| 11 | NV | Nhân viên |
| 12 | QTV | Quản trị viên |
| 13 | SKU | Stock Keeping Unit – mã biến thể quản lý tồn |
| 14 | TT | Thanh toán |
| 15 | UC | Use Case – ca sử dụng |
| 16 | UML | Unified Modeling Language – ngôn ngữ mô hình hóa thống nhất |

# LỜI MỞ ĐẦU

**1. Lý do chọn đề tài**

Bán sỉ quần áo có nhiều ràng buộc hơn bán lẻ: số lượng mua tối thiểu, giá theo bậc, chiết khấu theo hạng khách và bán chịu có hạn mức. Doanh nghiệp tự sản xuất còn phải theo dõi giá vốn thành phẩm nhập từ xưởng để biết lãi thật của từng đơn.

Khi các việc này làm bằng sổ sách và bảng tính rời rạc, doanh nghiệp dễ bán trùng hàng, cho nợ vượt hạn mức và ghi doanh thu sai thời điểm. Vì vậy nhóm chọn đề tài "Phân tích và thiết kế website quản lý bán sỉ quần áo cho doanh nghiệp tự sản xuất".

**2. Mục tiêu nghiên cứu**

Bài tập lớn hướng tới bộ tài liệu thiết kế thống nhất từ lúc thành phẩm vào kho đến lúc tiền về, kèm báo cáo quản trị. Cụ thể:

- Xác định tác nhân, quy tắc nghiệp vụ và toàn bộ chức năng, biểu diễn bằng sơ đồ phân rã chức năng và biểu đồ Use Case.

- Đặc tả chi tiết 29 Use Case theo một mẫu thống nhất.

- Mô hình hóa hành vi của các ca ưu tiên cao bằng biểu đồ hoạt động, tuần tự, giao tiếp và trạng thái.

- Xây dựng biểu đồ lớp, chuyển thành cơ sở dữ liệu 31 bảng có ràng buộc toàn vẹn.

- Đề xuất kiến trúc hệ thống và giao diện website theo vai trò.

**3. Đối tượng và phạm vi nghiên cứu**

Đối tượng nghiên cứu là quy trình bán sỉ của một doanh nghiệp may mặc quy mô vừa có xưởng riêng, bán cho cửa hàng và cá nhân kinh doanh. Doanh nghiệp này là mô hình giả định do nhóm xây dựng, không phải một doanh nghiệp đã khảo sát thực tế.

Trong phạm vi: sản phẩm, biến thể, giá sỉ, tồn kho, đặt hàng, thanh toán, giao hàng, công nợ, hủy, đổi, trả, chi phí và báo cáo quản trị. Ngoài phạm vi: lệnh sản xuất, nguyên vật liệu, tính giá thành sản xuất (giá vốn thành phẩm do doanh nghiệp xác nhận khi nhập kho), hóa đơn điện tử, thuế GTGT và lương nhân viên. Mỗi đơn chỉ xuất kho một lần và giao một lần với đầy đủ hàng.

**4. Phương pháp nghiên cứu**

Nhóm dùng phương pháp phân tích và thiết kế hướng đối tượng theo giáo trình [1], ký pháp UML theo đặc tả [3] và hướng dẫn [4], quy trình phân tích – thiết kế hệ thống theo [5], kiến thức hệ thống thông tin quản lý theo [7] và cơ sở dữ liệu theo [6]. Nhóm vận dụng các phương pháp này để xây dựng tình huống doanh nghiệp bán sỉ giả định; quy trình vận hành, số liệu minh họa và chính sách bán hàng cụ thể do nhóm xác lập, không phải kết quả phỏng vấn hay khảo sát thực tế. Các biểu mẫu nhập kho, xuất kho, thu tiền và nguyên tắc ghi nhận doanh thu được tham khảo từ Thông tư 99/2025/TT-BTC [2], áp dụng trong mô hình cho năm tài chính bắt đầu từ hoặc sau ngày 01/01/2026. Các biểu đồ được vẽ thống nhất theo phong cách Visual Paradigm.

**5. Bố cục của bài tập lớn**

Bài tập lớn được tổ chức theo **7 module chức năng** (M1–M7) xác định ở mục 1.6. Mỗi module là một nhóm chức năng nghiệp vụ trọn vẹn; đặc tả Use Case (Chương 2) và các biểu đồ hành vi (Chương 3) được trình bày lần lượt theo từng module, còn lớp, bảng và màn hình ở Chương 4–6 đều ghi rõ thuộc module nào. Ngoài Lời mở đầu, Kết luận và Tài liệu tham khảo, nội dung gồm sáu chương:

- Chương 1. Tổng quan đề tài, tác nhân, biểu đồ Use Case và phân chia module chức năng.

- Chương 2. Đặc tả Use Case theo từng module.

- Chương 3. Biểu đồ hoạt động, tuần tự, giao tiếp và trạng thái theo từng module.

- Chương 4. Biểu đồ lớp và kiến trúc hệ thống.

- Chương 5. Thiết kế cơ sở dữ liệu.

- Chương 6. Thiết kế giao diện.

**Phân công nhiệm vụ**

Nhóm chia việc theo module chức năng: mỗi thành viên chịu trách nhiệm trọn module của mình từ đặc tả, biểu đồ, lớp, bảng đến giao diện, để tên lớp và bảng thống nhất giữa các chương.

*Phân công nhiệm vụ theo module chức năng*

| **Thành viên** | **Module phụ trách** | **Việc chung** |
| --- | --- | --- |
| Nguyễn Thị Hải Phượng | M1 Tài khoản và người dùng (UC01–UC03, UC28); M2 Hàng hóa và chính sách bán (UC25–UC27) | Chương 1, quy tắc nghiệp vụ, BFD, Use Case tổng quát; ghép và định dạng báo cáo |
| Nguyễn Thị Minh Thanh | M3 Bán hàng (UC04–UC07, UC09, UC12) | Use Case nhóm Khách hàng; kiểm tra ví dụ minh họa xuyên suốt |
| Hoàng Hương Giang | M4 Kho và giao hàng (UC13, UC15–UC18, UC29) | Use Case nhóm NV bán hàng – NV kho |
| Trần Gia Trung | M5 Tài chính và công nợ (UC08, UC11, UC19–UC22) | Ghép biểu đồ lớp, ERD, danh mục 31 bảng và từ điển dữ liệu |
| Nguyễn Hoàng Minh Trang | M6 Hậu bán hàng (UC10, UC14); M7 Báo cáo quản trị (UC23, UC24) | Lớp biên – điều khiển, kiến trúc, biểu đồ thành phần và triển khai |

# CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI, TÁC NHÂN, USE CASE VÀ MODULE CHỨC NĂNG

Chương 1 xác định bài toán, phạm vi, tác nhân, quy tắc nghiệp vụ và cách phân rã chức năng của website; đây là cơ sở cho các chương phân tích và thiết kế sau.

## 1.1. Mô tả bài toán

### 1.1.1. Khảo sát hiện trạng

Đối tượng phân tích là một doanh nghiệp may mặc quy mô vừa có xưởng may riêng, bán sỉ cho cửa hàng và cá nhân kinh doanh. Đây là mô hình giả định phục vụ đồ án. Nhóm vận dụng phương pháp phân tích hệ thống tham khảo trong [5], [7] để xây dựng các tình huống hiện trạng tại Bảng 1.1 và xác định yêu cầu của hệ thống; các tình huống này không phải kết quả khảo sát một doanh nghiệp thực tế.

**Bảng 1.1. ***Hiện trạng quy trình bán sỉ và vấn đề phát hiện*

| **Khâu** | **Cách làm hiện tại** | **Vấn đề phát hiện** |
| --- | --- | --- |
| **Nhận đơn** | Khách đặt qua điện thoại, Zalo; nhân viên ghi sổ | Sai số lượng, quên áp dụng MOQ và giá bậc |
| **Tồn kho** | Thủ kho cập nhật bảng tính cuối ngày | Hai nhân viên cùng bán một lô hàng, đơn không xuất được |
| **Bán chịu** | Chủ doanh nghiệp duyệt bằng trí nhớ | Khách nợ quá hạn vẫn được mua chịu tiếp |
| **Thanh toán** | Kế toán đối chiếu sao kê ngân hàng thủ công | Ghi trùng hoặc sót khoản chuyển khoản |
| **Doanh thu** | Ghi khi chốt đơn | Doanh thu ảo khi đơn bị hủy hoặc trả lại |
| **Báo cáo** | Tổng hợp cuối tháng bằng Excel | Chậm, không biết lãi gộp theo đơn |

### 1.1.2. Mô tả hệ thống đề xuất

Thành phẩm sau sản xuất được nhân viên kho nhập vào hệ thống kèm giá vốn, sau đó đăng bán trên website. Khách hàng đăng ký tài khoản, xem sản phẩm, đặt đơn đạt số lượng tối thiểu và chọn trả trước hoặc mua chịu theo hạng. Hệ thống giữ hàng ngay khi tạo đơn, chỉ xuất kho nguyên đơn và chỉ ghi nhận doanh thu khi giao thành công.

### 1.1.3. Yêu cầu chức năng

- Quản lý danh mục, sản phẩm, biến thể (SKU), MOQ và bậc giá sỉ.

- Cho khách đặt đơn sỉ; tự kiểm tra MOQ, giá, tồn khả dụng và điều kiện công nợ rồi giữ hàng.

- Thanh toán trực tuyến qua cổng và ghi nhận thanh toán thủ công, không ghi trùng.

- Nhập kho thành phẩm, xuất kho nguyên đơn, kiểm kê, nhập lại hàng trả; tính giá vốn bình quân.

- Quản lý vận đơn và trạng thái giao hàng; ghi nhận doanh thu, giá vốn, công nợ khi giao thành công.

- Phân hạng khách hàng hằng tháng, áp dụng chiết khấu, hạn mức và thời hạn nợ theo hạng.

- Xử lý hủy đơn, trả hàng, đổi hàng, hoàn tiền và điều chỉnh số liệu tương ứng.

- Báo cáo doanh thu, công nợ, tồn kho, kết quả kinh doanh và Dashboard.

### 1.1.4. Yêu cầu phi chức năng

**Bảng 1.2. ***Yêu cầu phi chức năng*

| **Nhóm** | **Yêu cầu** |
| --- | --- |
| **Thao tác** | Chạy trên trình duyệt phổ biến; giao diện khách hàng dùng được trên điện thoại. |
| **Hiệu năng** | Chỉ tiêu thiết kế, chưa đo thực tế: 95% yêu cầu xem danh sách sản phẩm và xác nhận đặt hàng có thời gian xử lý tại máy chủ ứng dụng ≤ 3 giây, không tính thời gian truyền mạng phía khách, với 200 người dùng đồng thời, 5.000 SKU và 100.000 đơn hàng trong cơ sở dữ liệu. Hệ thống sử dụng mô hình triển khai ở Hình 4.4. Cấu hình phần cứng máy chủ, phiên bản phần mềm và kịch bản tải sẽ được xác định, cố định và ghi lại trong kế hoạch kiểm thử trước khi đo bằng công cụ kiểm thử tải. |
| **Nhất quán** | Kiểm tra tồn và giữ hàng không để hai đơn cùng giữ một lượng hàng; không ghi trùng khoản thu. |
| **Bảo mật** | Mật khẩu lưu dạng băm; phân quyền theo vai trò; khách chỉ xem dữ liệu của mình; mọi thay đổi tiền, tồn, hạng đều lưu lịch sử. |
| **Kiểm soát nội bộ** | Người lập và người duyệt hoàn tiền, điều chỉnh kiểm kê là hai người khác nhau. |
| **Mở rộng** | Ngưỡng hạng, chiết khấu, hạn mức, thời hạn giữ hàng, thời hạn đổi trả là tham số cấu hình. |

### 1.1.5. Ví dụ minh họa xuyên suốt

Ví dụ dưới đây được dùng lại ở các chương sau để kiểm tra tính nhất quán của quy tắc tính tiền, hạn mức và ghi nhận.

- Áo thun A có MOQ 50 chiếc; bậc giá 50–99 chiếc giá 120.000 đ, 100–299 chiếc giá 110.000 đ, từ 300 chiếc giá 100.000 đ; giá vốn bình quân 70.000 đ/chiếc.

- Cửa hàng B hạng Bạc đặt 50 áo A đen + 50 áo A trắng = 100 chiếc, đạt MOQ vì cùng sản phẩm A, áp dụng bậc 110.000 đ.

- Tiền hàng 11.000.000 đ; chiết khấu Bạc 3% là 330.000 đ; phí vận chuyển 150.000 đ; tổng thanh toán 10.820.000 đ.

- B chọn mua chịu: dư nợ 6.000.000 + cam kết 2.500.000 + 10.820.000 = 19.320.000 đ ≤ hạn mức 20.000.000 đ nên đơn được chấp nhận và hệ thống giữ 100 áo.

- Khi giao thành công: doanh thu bán hàng 11.000.000 đ, chiết khấu 330.000 đ, doanh thu thuần 10.670.000 đ, giá vốn 7.000.000 đ, lợi nhuận gộp 3.670.000 đ; khoản phải thu 10.820.000 đ, đến hạn sau 15 ngày.

## 1.2. Danh sách tác nhân và mô tả

Hệ thống có năm tác nhân con người và hai hệ thống bên ngoài. Năm tác nhân con người được tổng quát hóa thành Người dùng (có tài khoản, đăng nhập, đổi mật khẩu). Các xử lý tự động như hết hạn giữ hàng hay xét hạng hằng tháng là tác vụ định kỳ bên trong hệ thống, không vẽ thành tác nhân.

**Bảng 1.3. ***Danh sách tác nhân của hệ thống*

| **STT** | **Tác nhân** | **Loại** | **Mô tả và trách nhiệm** |
| --- | --- | --- | --- |
| 1 | Khách hàng | Con người | Cá nhân hoặc cửa hàng mua số lượng lớn; đặt đơn, thanh toán, theo dõi đơn, xem công nợ, yêu cầu hủy, trả, đổi |
| 2 | Nhân viên bán hàng (NV bán hàng) | Con người | Xử lý đơn ngoại lệ, quản lý vận đơn, xét duyệt yêu cầu hủy, trả, đổi |
| 3 | Nhân viên kho (NV kho) | Con người | Nhập thành phẩm, xuất kho nguyên đơn, kiểm kê, kiểm tra và nhập lại hàng trả |
| 4 | Kế toán | Con người | Ghi nhận thanh toán thủ công, theo dõi công nợ, ghi chi phí, duyệt hoàn tiền, duyệt chênh lệch kiểm kê, lập báo cáo |
| 5 | Quản trị viên | Con người | Quản lý danh mục, sản phẩm, giá sỉ, hạng khách hàng, người dùng và phân quyền |
| 6 | Cổng thanh toán | Hệ thống ngoài «system» | Xử lý thanh toán và hoàn tiền trực tuyến, trả kết quả có chữ ký |
| 7 | Đơn vị vận chuyển | Hệ thống ngoài «system» | Nhận yêu cầu vận chuyển, cấp mã vận đơn, cập nhật trạng thái giao hàng |

## 1.3. Thuật ngữ và quy tắc nghiệp vụ

### 1.3.1. Bảng thuật ngữ

**Bảng 1.4. ***Bảng thuật ngữ*

| **STT** | **Thuật ngữ** | **Tiếng Anh** | **Định nghĩa** |
| --- | --- | --- | --- |
| 1 | Sản phẩm | Product | Một mẫu quần áo, ví dụ "Áo thun A"; MOQ và bậc giá đặt ở cấp sản phẩm |
| 2 | Biến thể | Variant | Phiên bản của sản phẩm theo màu và kích thước; là đơn vị quản lý tồn |
| 3 | SKU | Stock Keeping Unit | Mã duy nhất của một biến thể |
| 4 | MOQ | Minimum Order Quantity | Tổng số lượng tối thiểu của một sản phẩm trong một đơn, cộng gộp các biến thể |
| 5 | Bậc giá sỉ | Price tier | Khoảng số lượng và đơn giá tương ứng của một sản phẩm |
| 6 | Hạng khách hàng | Customer tier | Đồng, Bạc hoặc Vàng; quyết định chiết khấu, hạn mức và thời hạn nợ |
| 7 | Đơn trả trước | Prepaid order | Đơn phải thanh toán đủ trước khi xuất kho |
| 8 | Đơn mua chịu | Credit order | Đơn được giao trước, thanh toán sau trong thời hạn nợ |
| 9 | Hạn mức công nợ | Credit limit | Tổng nghĩa vụ mua chịu tối đa khách được phép có |
| 10 | Cam kết mua chịu | Credit commitment | Tổng giá trị đơn mua chịu đã chấp nhận nhưng chưa giao thành công |
| 11 | Khoản phải thu | Receivable | Số tiền khách nợ sau khi đơn mua chịu giao thành công |
| 12 | Nợ quá hạn | Overdue debt | Khoản phải thu còn số dư sau ngày đến hạn |
| 13 | Tồn thực tế | On-hand stock | Số lượng đang nằm trong kho |
| 14 | Tồn đã giữ | Reserved stock | Số lượng dành cho đơn đã chấp nhận, chưa xuất |
| 15 | Tồn khả dụng | Available stock | Tồn thực tế trừ tồn đã giữ |
| 16 | Giữ hàng | Reservation | Dành tạm hàng cho một đơn trong thời hạn giữ |
| 17 | Phiếu nhập kho | Goods receipt | Chứng từ tăng tồn: nhập thành phẩm, hoàn nhập, nhập hàng trả, điều chỉnh tăng |
| 18 | Phiếu xuất kho | Goods issue | Chứng từ giảm tồn khi xuất nguyên đơn, xuất hàng đổi hoặc điều chỉnh giảm |
| 19 | Giá vốn bình quân | Moving average cost | Giá vốn đơn vị tính lại sau mỗi lần nhập |
| 20 | Vận đơn | Waybill | Mã theo dõi lô hàng của đơn vị vận chuyển |
| 21 | Đơn ngoại lệ | Exception order | Đơn bị dừng luồng tự động và cần NV bán hàng xử lý |
| 22 | Doanh thu thuần | Net revenue | Doanh thu bán hàng trừ chiết khấu và hàng bán bị trả lại; không gồm phí vận chuyển |
| 23 | Lợi nhuận gộp | Gross profit | Doanh thu thuần trừ giá vốn hàng bán |
| 24 | Kết quả kinh doanh | Operating result | Lợi nhuận gộp trừ chi phí kinh doanh trong kỳ |

### 1.3.2. Quy tắc nghiệp vụ

Nghiệp vụ được chốt bằng 16 quy tắc BR01–BR16; mọi đặc tả, lớp, trạng thái và bảng dữ liệu ở các chương sau đều tham chiếu tới chúng.

**Bảng 1.5. ***Danh sách quy tắc nghiệp vụ*

| **Mã** | **Tên quy tắc** | **Nội dung** |
| --- | --- | --- |
| **Nhóm A – Sản phẩm và giá** |  |  |
| **BR01** | Sản phẩm và biến thể | Mỗi sản phẩm có một hoặc nhiều biến thể; mỗi biến thể có một SKU duy nhất và là đơn vị quản lý tồn. Sản phẩm ngừng bán không được đặt mới. |
| **BR02** | MOQ và giá bậc | MOQ và bậc giá tính theo tổng số lượng của một sản phẩm trong đơn, cộng gộp các biến thể, không cộng chéo giữa các sản phẩm. Bậc giá không chồng lấn; bậc thấp nhất bắt đầu từ MOQ. MOQ thuộc phiên bản bảng giá nên MOQ và giá luôn có cùng ngày hiệu lực. |
| **BR03** | Chiết khấu theo hạng | Tính tiền hàng theo giá bậc trước, sau đó trừ chiết khấu hạng: Đồng 0%, Bạc 3%, Vàng 5%. Chiết khấu không áp dụng cho phí vận chuyển. Đơn lưu lại đơn giá, hạng, tỷ lệ chiết khấu tại thời điểm đặt. |
| **Nhóm B – Khách hàng và công nợ** |  |  |
| **BR04** | Phân hạng | Doanh số xét hạng là doanh thu thuần của các đơn hoàn thành trong 12 tháng gần nhất. Khách mới hạng Đồng. Ngày 1 hằng tháng hệ thống xét lại: nâng hạng khi đạt ngưỡng, không có nợ quá hạn và không trả trễ trong 3 tháng gần nhất; hạ hạng khi không còn đạt ngưỡng. Hạng mới chỉ áp dụng cho đơn mới. |
| **BR05** | Điều kiện mua chịu | Mỗi đơn chỉ có một hình thức thanh toán. Đơn mua chịu được chấp nhận khi khách không có nợ quá hạn và dư nợ + cam kết + tổng thanh toán của đơn mới ≤ hạn mức. Hạng Đồng có hạn mức 0 nên chỉ trả trước. |
| **BR06** | Hạ hạng khi đang nợ | Khoản phải thu đã phát sinh giữ ngày đến hạn cũ. Hạn mức mới áp dụng cho đơn mua chịu mới; nếu nghĩa vụ hiện tại đã vượt hạn mức mới thì khách chỉ đặt được đơn trả trước. |
| **Nhóm C – Kho** |  |  |
| **BR07** | Tồn kho và giữ hàng | Tồn khả dụng = tồn thực tế − tồn đã giữ, không bao giờ âm. Đơn chỉ được tạo khi mọi SKU đủ tồn khả dụng; khi tạo đơn, hệ thống giữ toàn bộ số lượng trong cùng một giao dịch dữ liệu. |
| **BR08** | Thời hạn giữ hàng | Đơn trả trước được giữ hàng 48 giờ (tham số). Tác vụ định kỳ 15 phút một lần tìm đơn quá hạn mà chưa thu đủ: giải phóng hàng giữ và chuyển đơn sang Chờ xử lý ngoại lệ (QUA_HAN_GIU). Đơn ngoại lệ phải được xử lý trong 72 giờ (tham số): khách thanh toán đủ thì hệ thống tự giữ lại hàng nếu đủ tồn; NV được giữ lại đơn chưa thanh toán tối đa một lần: hệ thống đặt hạn giữ mới 48 giờ và dừng hẳn thời hạn 72 giờ của đợt ngoại lệ cũ. Hết hạn giữ mới mà chưa thanh toán thì đơn vào đợt ngoại lệ mới với 72 giờ mới và không được gia hạn nữa; hết 72 giờ của một đợt ngoại lệ mà đơn chưa thu đồng nào thì hệ thống tự hủy (không phát sinh hoàn tiền). Đơn đã thu một phần hoặc thu đủ không bị tự hủy mà chờ NV giữ lại hoặc hủy. Khi đơn trả trước được thanh toán đủ, hạn giữ bị bỏ: hàng được giữ đến khi xuất kho hoặc hủy đơn, nên đơn đã trả tiền không bị mất hàng. Đơn mua chịu giữ hàng không thời hạn đến khi xuất kho hoặc hủy. |
| **BR09** | Xuất kho nguyên đơn | Chỉ xuất khi đơn ở trạng thái Sẵn sàng xuất kho và đủ toàn bộ SKU. Thiếu hoặc lệch bất kỳ SKU nào thì không xuất sản phẩm nào và đơn chuyển Chờ xử lý ngoại lệ. |
| **BR10** | Giá vốn bình quân gia quyền | Mỗi lần nhập thành phẩm, giá vốn đơn vị được tính lại theo công thức dưới đây. Phiếu xuất lưu giá vốn tại thời điểm xuất; hàng trả, hàng hoàn được nhập lại theo đúng giá vốn đã xuất. |
| **BR11** | Kiểm kê | Khi đếm một SKU, kho tạm dừng di chuyển và xác nhận nhập, xuất của SKU đó từ lúc chụp tồn sổ sách đến lúc chốt số đếm. Sau khi chốt, SKU được hoạt động lại. Chênh lệch chỉ được điều chỉnh khi Kế toán duyệt, bằng cách cộng vào tồn hiện tại; thiếu hụt ghi chi phí hao hụt, thừa ghi tăng tồn. |
| **Nhóm D – Giao hàng, thanh toán, ghi nhận** |  |  |
| **BR12** | Giao hàng | Mỗi đơn có tối đa một vận đơn chính (UNIQUE theo đơn); đơn vị vận chuyển có thể giao lại trên cùng vận đơn. Vận đơn giao hàng đổi gắn với yêu cầu đổi, không tính là vận đơn chính. Khi hoàn hàng, đơn chuyển Giao thất bại; sau khi kho hoàn nhập, đơn bị hủy theo BR15. |
| **BR13** | Ghi nhận thanh toán | Mỗi khoản thu gắn với một đơn trả trước hoặc một khoản phải thu. Với đơn còn hiệu lực và khoản phải thu, số thu không vượt số còn phải thu. Đơn trả trước và khoản phải thu đều được nhận nhiều khoản thu; đơn trả trước chỉ xuất kho khi đã thu đủ và giữ đủ hàng. Hết hạn giữ hàng không làm phát sinh hoàn tiền. Khi đơn bị hủy, NV bán hàng lập đề nghị cho phần nghĩa vụ hoàn chưa được bao phủ bởi đề nghị còn hiệu lực, Kế toán duyệt theo UC21. Tiền thực nhận sau khi đơn đã hủy vẫn được ghi một lần và đưa vào Tiền chờ hoàn, không khôi phục đơn; trường hợp này không dùng số còn phải thu của đơn để từ chối ghi nhận tiền đã nhận. Mã tham chiếu là duy nhất. |
| **BR14** | Mốc ghi nhận | Trong mô hình giả định này, thời điểm đơn vị vận chuyển xác nhận giao thành công toàn bộ đơn được xem là thời điểm đáp ứng các điều kiện ghi nhận doanh thu bán hàng [2, Phụ lục II, Tài khoản 511, mục 1.2]. Hệ thống ghi nhận doanh thu, chiết khấu và giá vốn tại thời điểm này; tiền thu trước khi giao hàng được theo dõi riêng, chưa ghi doanh thu [2, Phụ lục II, Tài khoản 511, mục 1.5.2]. Đơn mua chịu đồng thời phát sinh khoản phải thu, ngày đến hạn = ngày giao thành công + thời hạn nợ. Phí vận chuyển theo dõi riêng. |
| **Nhóm E – Hủy, trả, đổi** |  |  |
| **BR15** | Hủy đơn | Hủy luôn là hủy toàn bộ đơn và chỉ được trước khi bàn giao vận chuyển. Chưa xuất: giải phóng hàng giữ và cam kết. Đã xuất chưa bàn giao: kho hoàn nhập trước khi hủy. Đơn đã thu tiền (kể cả thu một phần) thì NV lập đề nghị hoàn số đã thu trừ số đã hoàn, Kế toán duyệt rồi mới hoàn. Ngoại lệ: đơn giao thất bại được hủy sau khi kho xác nhận hoàn nhập. |
| **BR16** | Trả và đổi hàng | Sau khi giao thành công, khách được trả hoặc đổi một phần trong 7 ngày, không xét MOQ. Giá trị trả = số lượng × đơn giá sỉ × (1 − tỷ lệ chiết khấu) theo đơn gốc; phí vận chuyển không hoàn. Số lượng chấp nhận = Đạt + Lỗi SX. (1) Đảo giá vốn của giao dịch bán: ghi giảm doanh thu (hàng bán bị trả lại) và giảm giá vốn hàng bán theo giá vốn trên phiếu xuất gốc cho cả Đạt và Lỗi SX. (2) Phần Đạt nhập lại tồn bán được theo giá vốn gốc. (3) Phần Lỗi SX không nhập vào tồn bán được mà ghi nhận chi phí hàng hỏng bằng giá vốn gốc. Bước (1) là điều chỉnh giảm giá vốn của doanh thu đã ghi, bước (3) là một khoản chi phí kinh doanh; hai bước khác bản chất, không phải hai khoản chi phí cộng dồn. Phần Không chấp nhận gửi trả khách, không ghi sổ. Hạn 7 ngày xét tại lúc khách gửi yêu cầu hợp lệ. Với đơn mua chịu, giá trị trả được trừ vào khoản phải thu tối đa bằng số dư, phần vượt là tiền phải hoàn. Đổi hàng chỉ sang biến thể khác của cùng sản phẩm với cùng đơn giá; mỗi dòng chỉ được đổi một lần, hàng thay thế không được đổi hoặc trả tiếp. Khi nhận nhiều đợt, mỗi phiếu nhập ghi tồn và chi phí hàng hỏng của đợt đó một lần. Giá trị trả, giảm công nợ và nghĩa vụ hoàn chỉ chốt một lần sau khi nhận đủ hoặc đóng phần thiếu; đề nghị bị từ chối được lập lại nhưng không tạo thêm nghĩa vụ hoàn. |

*Giá vốn bình quân mới = (Tồn thực tế × Giá vốn cũ + Số lượng nhập × Giá vốn nhập) / (Tồn thực tế + Số lượng nhập)*

**Bảng 1.6. ***Chính sách theo hạng khách hàng*

| **Hạng** | **Doanh số 12 tháng** | **Chiết khấu** | **Hạn mức** | **Thời hạn nợ** |
| --- | --- | --- | --- | --- |
| Đồng | Dưới 50 triệu đ | 0% | 0 đ | Trả trước |
| Bạc | 50 đến dưới 150 triệu đ | 3% | 20 triệu đ | 15 ngày |
| Vàng | Từ 150 triệu đ | 5% | 50 triệu đ | 30 ngày |

## 1.4. Phân rã chức năng của hệ thống

Từ chức năng tổng quát "Quản lý bán sỉ quần áo", hệ thống được chia thành 6 chức năng cấp 1 và 22 chức năng cấp 2, bao quát hàng hóa, bán hàng, kho, giao hàng, tài chính – công nợ và báo cáo quản trị. Các chức năng hỗ trợ như đăng ký, đăng nhập, đổi mật khẩu và quản lý người dùng được trình bày ở phần Use Case.

![Hình 1.1. Sơ đồ phân rã chức năng kinh doanh (BFD)](bieu-do/hinh-1-01-so-do-phan-ra-chuc-nang-kinh-doanh-bfd.png)

**Hình 1.1. ***Sơ đồ phân rã chức năng kinh doanh (BFD)*

**Bảng 1.7. ***Phân rã chức năng theo phân hệ và Use Case tương ứng*

| **Chức năng cấp 1** | **Chức năng cấp 2** | **Use Case** |
| --- | --- | --- |
| **1. Quản lý hàng hóa** | 1.1 Danh mục, sản phẩm, biến thể; 1.2 MOQ và bậc giá sỉ; 1.3 Hạng và chính sách khách hàng | UC25, UC26, UC27 |
| **2. Quản lý bán hàng** | 2.1 Tiếp nhận và kiểm tra đơn; 2.2 Giữ hàng; 2.3 Xử lý đơn ngoại lệ; 2.4 Hủy, trả, đổi hàng | UC04–UC07, UC09, UC10, UC12, UC14 |
| **3. Quản lý kho** | 3.1 Nhập thành phẩm; 3.2 Xuất kho nguyên đơn; 3.3 Kiểm kê; 3.4 Nhập lại hàng trả | UC15, UC16, UC18, UC17, UC29 |
| **4. Quản lý giao hàng** | 4.1 Lập vận đơn, bàn giao; 4.2 Theo dõi trạng thái giao | UC13 |
| **5. Quản lý tài chính – công nợ** | 5.1 Thu tiền online và thủ công; 5.2 Theo dõi công nợ; 5.3 Hoàn tiền; 5.4 Ghi nhận chi phí | UC08, UC11, UC19–UC22 |
| **6. Báo cáo quản trị** | 6.1 Doanh thu; 6.2 Công nợ; 6.3 Tồn kho; 6.4 Kết quả kinh doanh; 6.5 Dashboard | UC23 (23.1–23.4), UC24 |
| **Chức năng hỗ trợ** | Đăng ký, đăng nhập, đổi mật khẩu, quản lý người dùng | UC01–UC03, UC28 |

Quy trình nghiệp vụ bán sỉ đi qua nhiều vai trò. Biểu đồ hoạt động nghiệp vụ dưới đây chia làn theo vai trò và cho thấy đơn chỉ đi qua kho một lần, chỉ giao thành công mới phát sinh doanh thu.

![Hình 1.2. Biểu đồ hoạt động nghiệp vụ "Bán sỉ"](bieu-do/hinh-1-02-bieu-do-hoat-dong-nghiep-vu-ban-si.png)

**Hình 1.2. ***Biểu đồ hoạt động nghiệp vụ "Bán sỉ"*

## 1.5. Biểu đồ Use Case tổng quát

Biểu đồ Use Case tổng quát gom 29 ca sử dụng thành 8 nhóm chức năng. Năm tác nhân con người kế thừa Người dùng nên cùng dùng nhóm Tài khoản; hai hệ thống ngoài chỉ nối với nhóm Tài chính và Giao hàng.

![Hình 1.3. Biểu đồ Use Case tổng quát của hệ thống](bieu-do/hinh-1-03-bieu-do-use-case-tong-quat-cua-he-thong.png)

**Hình 1.3. ***Biểu đồ Use Case tổng quát của hệ thống*

## 1.6. Phân chia module chức năng

Từ sơ đồ phân rã chức năng và biểu đồ Use Case tổng quát, nhóm gom 29 Use Case thành **7 module chức năng**. Mỗi module là một nhóm nghiệp vụ trọn vẹn, có tác nhân chính, dữ liệu do module sở hữu và đầu ra rõ ràng cho module khác. Toàn bộ các chương sau đều trình bày theo cách chia này. Module là ranh giới trách nhiệm chức năng bên trong một ứng dụng duy nhất (một máy chủ ứng dụng, một cơ sở dữ liệu – Hình 4.4), không phải các dịch vụ triển khai riêng; các lời gọi giữa lớp điều khiển của các module trên biểu đồ tuần tự là lời gọi trong cùng tiến trình.

Tám nhóm chức năng trên biểu đồ Use Case tổng quát được gộp thành 7 module: nhóm Kho và nhóm Giao hàng cùng thao tác trên hàng thật nên gộp thành M4; nhóm Quản trị tách thành M2 (dữ liệu hàng hóa, giá, chính sách) còn UC28 Quản lý người dùng chuyển về M1 cùng các chức năng tài khoản.

**Bảng 1.8. ***Danh sách module chức năng của hệ thống*

| **Mã** | **Module** | **Use Case** | **Tác nhân chính** | **Phụ trách** |
| --- | --- | --- | --- | --- |
| M1 | Tài khoản và người dùng | UC01, UC02, UC03, UC28 | Khách hàng, Người dùng, Quản trị viên | Nguyễn Thị Hải Phượng |
| M2 | Hàng hóa và chính sách bán | UC25, UC26, UC27 | Quản trị viên | Nguyễn Thị Hải Phượng |
| M3 | Bán hàng | UC04, UC05, UC06, UC07, UC09, UC12 | Khách hàng, NV bán hàng | Nguyễn Thị Minh Thanh |
| M4 | Kho và giao hàng | UC15, UC16, UC17, UC18, UC29, UC13 | NV kho, NV bán hàng, Đơn vị vận chuyển | Hoàng Hương Giang |
| M5 | Tài chính và công nợ | UC08, UC11, UC19, UC20, UC21, UC22 | Khách hàng, Kế toán, Cổng thanh toán | Trần Gia Trung |
| M6 | Hậu bán hàng | UC10, UC14 | Khách hàng, NV bán hàng | Nguyễn Hoàng Minh Trang |
| M7 | Báo cáo quản trị | UC23, UC23.4, UC24 | Kế toán, Quản trị viên | Nguyễn Hoàng Minh Trang |

**M1 – Tài khoản và người dùng.** Quản lý vòng đời tài khoản: khách hàng tự đăng ký, mọi vai trò đăng nhập và đổi mật khẩu, Quản trị viên tạo và phân quyền tài khoản nhân viên. Module này là điều kiện tiên quyết của mọi chức năng cần xác thực.

**M2 – Hàng hóa và chính sách bán.** Tạo dữ liệu nền cho bán sỉ: danh mục, sản phẩm, biến thể (màu – size – SKU), MOQ, bảng giá theo bậc và chính sách hạng khách hàng có ngày hiệu lực. Các module khác chỉ đọc dữ liệu này.

**M3 – Bán hàng.** Đưa khách từ lúc xem hàng đến khi có đơn hợp lệ đã giữ hàng: tìm kiếm, xem chi tiết, giỏ hàng, đặt hàng sỉ (kiểm MOQ, tính giá, kiểm hạn mức, giữ hàng), theo dõi đơn và xử lý đơn ngoại lệ.

**M4 – Kho và giao hàng.** Quản lý hàng thật trong kho: nhập thành phẩm từ xưởng, xuất kho nguyên đơn, nhập lại hàng trả và hàng hoàn, kiểm kê, tra cứu tồn và giao hàng qua đơn vị vận chuyển.

**M5 – Tài chính và công nợ.** Theo dõi dòng tiền: thanh toán trực tuyến và thủ công, khoản phải thu và công nợ, hoàn tiền, chi phí; ghi nhận doanh thu và giá vốn khi giao thành công.

**M6 – Hậu bán hàng.** Tiếp nhận và xét duyệt yêu cầu hủy, trả, đổi trong thời hạn quy định; chuyển phần nhận hàng cho M4 và phần hoàn tiền, giảm công nợ cho M5.

**M7 – Báo cáo quản trị.** Tổng hợp số liệu đã ghi nhận thành bốn báo cáo (doanh thu, công nợ, tồn kho, kết quả kinh doanh) và Dashboard; chỉ đọc dữ liệu, không ghi.

Mỗi luồng dữ liệu giữa hai module được xác định rõ nguồn, nơi nhận và thời điểm. Một số cặp module trao đổi theo cả hai chiều (ví dụ M3 gửi đơn chờ thanh toán cho M5, M5 trả kết quả thanh toán về M3), nhưng mỗi loại dữ liệu chỉ có một module được ghi; nhờ vậy khi một module thay đổi có thể xác định ngay module nào bị ảnh hưởng:

**Bảng 1.9. ***Liên kết dữ liệu giữa các module*

| **Module nguồn** | **Module nhận** | **Dữ liệu và thời điểm** |
| --- | --- | --- |
| **M1** | M3, M4, M5, M6, M7 | Người dùng đã xác thực và vai trò, dùng cho mọi chức năng |
| **M2** | M3, M4 | Sản phẩm, biến thể, MOQ, bậc giá, chính sách hạng |
| **M3** | M4 | Đơn sẵn sàng xuất kho kèm danh sách SKU đã giữ |
| **M3** | M5 | Đơn trả trước chờ thanh toán; cam kết mua chịu của đơn mua chịu |
| **M5** | M3 | Kết quả thanh toán, chuyển đơn sang Sẵn sàng xuất kho |
| **M4** | M5 | Sự kiện giao thành công, kích hoạt ghi nhận doanh thu, giá vốn và khoản phải thu |
| **M6** | M4, M5 | Yêu cầu đã duyệt: lệnh nhận hàng trả cho M4; hoàn tiền hoặc giảm công nợ cho M5 |
| **M3, M4, M5, M6** | M7 | Bút toán ghi nhận, chi phí, khoản phải thu, tồn kho – nguồn số liệu báo cáo |

# CHƯƠNG 2. ĐẶC TẢ USE CASE THEO MODULE CHỨC NĂNG

Chương 2 liệt kê 29 Use Case, trình bày các biểu đồ Use Case phân rã và đặc tả từng ca theo cùng một mẫu: tác nhân, mô tả, điều kiện tiên quyết, điều kiện kết thúc, luồng sự kiện chính, luồng sự kiện phụ và quy tắc nghiệp vụ áp dụng.

## 2.1. Mô tả Use Case tổng quát

**Bảng 2.1. ***Danh mục Use Case của hệ thống*

| **Mã** | **Tên Use Case** | **Tác nhân** | **Module** | **Ưu tiên** |
| --- | --- | --- | --- | --- |
| UC01 | Đăng ký tài khoản | Khách hàng | M1 | Thấp |
| UC02 | Đăng nhập | Người dùng | M1 | Cao |
| UC03 | Đổi mật khẩu | Người dùng | M1 | Thấp |
| UC04 | Xem, tìm kiếm sản phẩm | Khách hàng | M3 | Thấp |
| UC05 | Xem chi tiết sản phẩm | Khách hàng | M3 | Thấp |
| UC06 | Quản lý giỏ hàng | Khách hàng | M3 | Trung bình |
| UC07 | Đặt hàng sỉ | Khách hàng | M3 | Cao |
| UC08 | Thanh toán trực tuyến | Khách hàng, Cổng thanh toán | M5 | Cao |
| UC09 | Theo dõi đơn hàng | Khách hàng | M3 | Trung bình |
| UC10 | Gửi yêu cầu hủy, trả, đổi | Khách hàng | M6 | Trung bình |
| UC11 | Xem công nợ cá nhân | Khách hàng | M5 | Trung bình |
| UC12 | Xử lý đơn ngoại lệ | NV bán hàng | M3 | Cao |
| UC13 | Quản lý giao hàng | NV bán hàng, Đơn vị vận chuyển | M4 | Cao |
| UC14 | Xét duyệt yêu cầu hủy, trả, đổi | NV bán hàng | M6 | Cao |
| UC15 | Nhập kho thành phẩm | NV kho | M4 | Cao |
| UC16 | Xuất kho theo đơn | NV kho | M4 | Cao |
| UC17 | Kiểm tra và nhập lại hàng trả, hàng hoàn | NV kho | M4 | Cao |
| UC18 | Kiểm kê kho | NV kho, Kế toán | M4 | Trung bình |
| UC19 | Ghi nhận thanh toán thủ công | Kế toán | M5 | Cao |
| UC20 | Theo dõi công nợ khách hàng | Kế toán | M5 | Cao |
| UC21 | Duyệt và thực hiện hoàn tiền | Kế toán, Cổng thanh toán | M5 | Trung bình |
| UC22 | Quản lý chi phí | Kế toán | M5 | Trung bình |
| UC23 | Lập báo cáo quản trị (UC23.1–UC23.4) | Kế toán, Quản trị viên | M7 | Cao (23.4), Trung bình |
| UC24 | Xem Dashboard | Kế toán, Quản trị viên | M7 | Trung bình |
| UC25 | Quản lý danh mục, sản phẩm, biến thể | Quản trị viên | M2 | Thấp |
| UC26 | Quản lý MOQ và bậc giá sỉ | Quản trị viên | M2 | Trung bình |
| UC27 | Quản lý hạng và chính sách khách hàng | Quản trị viên | M2 | Cao |
| UC28 | Quản lý người dùng và phân quyền | Quản trị viên | M1 | Thấp |
| UC29 | Tra cứu tồn kho | NV kho, NV bán hàng | M4 | Thấp |

UC23 là nhóm ca sử dụng báo cáo, được phân rã thành UC23.1 Báo cáo doanh thu, UC23.2 Báo cáo công nợ, UC23.3 Báo cáo tồn kho và UC23.4 Báo cáo kết quả kinh doanh. Ca ưu tiên cao là ca chứa quy tắc về tiền, tồn kho, công nợ – sai một bước là sai số liệu kế toán; ca ưu tiên thấp là chức năng quản lý dữ liệu chuẩn.

Ba biểu đồ Use Case phân rã dưới đây chi tiết hóa các nhóm của biểu đồ tổng quát theo tác nhân.

![Hình 2.1. Biểu đồ Use Case phân rã – nhóm Khách hàng](bieu-do/hinh-2-01-bieu-do-use-case-phan-ra-nhom-khach-hang.png)

**Hình 2.1. ***Biểu đồ Use Case phân rã – nhóm Khách hàng*

Thanh toán trực tuyến mở rộng Đặt hàng sỉ (trả ngay đơn trả trước) và Xem công nợ cá nhân (trả nợ online); yêu cầu hủy, trả, đổi được mở từ màn hình theo dõi đơn.

![Hình 2.2. Biểu đồ Use Case phân rã – nhóm NV bán hàng và NV kho](bieu-do/hinh-2-02-bieu-do-use-case-phan-ra-nhom-nv-ban-hang-va-nv-kho.png)

**Hình 2.2. ***Biểu đồ Use Case phân rã – nhóm NV bán hàng và NV kho*

UC12 bao hàm UC29 để xem tồn khả dụng khi xử lý ngoại lệ; UC17 mở rộng UC14 khi có hàng phải nhận lại; Kế toán tham gia UC18 với vai trò duyệt chênh lệch.

![Hình 2.3. Biểu đồ Use Case phân rã – nhóm Kế toán và Quản trị viên](bieu-do/hinh-2-03-bieu-do-use-case-phan-ra-nhom-ke-toan-va-quan-tri-vien.png)

**Hình 2.3. ***Biểu đồ Use Case phân rã – nhóm Kế toán và Quản trị viên*

Bốn báo cáo UC23.1–UC23.4 là trường hợp riêng của UC23; Dashboard (UC24) mở rộng sang báo cáo chi tiết. Đăng nhập (UC02) là tiền điều kiện của các ca yêu cầu xác thực nên không vẽ bằng quan hệ include.

## 2.2. Đặc tả Use Case theo từng module

Mỗi mục dưới đây là một module chức năng ở mục 1.6, gồm đoạn mô tả module và bảng đặc tả các Use Case của module đó. Luồng sự kiện phụ ghi rõ bước phát sinh theo mẫu "A1: Tại bước n".

### 2.2.1. Module M1 – Tài khoản và người dùng

**Use Case:** UC01, UC02, UC03, UC28. **Tác nhân chính:** Khách hàng, Người dùng, Quản trị viên. **Phụ trách:** Nguyễn Thị Hải Phượng.

Quản lý vòng đời tài khoản: khách hàng tự đăng ký, mọi vai trò đăng nhập và đổi mật khẩu, Quản trị viên tạo và phân quyền tài khoản nhân viên. Module này là điều kiện tiên quyết của mọi chức năng cần xác thực.

#### UC01. Đăng ký tài khoản

**Bảng 2.2. ***Đặc tả Use Case UC01 – Đăng ký tài khoản*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC01 |
| **Tác nhân chính** | Khách hàng (chưa có tài khoản) |
| **Mô tả** | Cho phép cửa hàng hoặc cá nhân kinh doanh tạo tài khoản khách sỉ. Kích hoạt khi khách chọn "Đăng ký". |
| **Điều kiện tiên quyết** | Không. |
| **Điều kiện kết thúc** | Thành công: Tài khoản khách hàng được tạo ở hạng Đồng và có thể đăng nhập. Thất bại: Không tạo tài khoản; dữ liệu đã nhập được giữ trên form. |
| **Luồng sự kiện chính** | 1. Hệ thống hiển thị form: tên cửa hàng, họ tên người liên hệ, email, số điện thoại, địa chỉ, mã số thuế (không bắt buộc), tên đăng nhập, mật khẩu. 2. Khách nhập thông tin và chọn "Đăng ký". 3. Hệ thống kiểm tra trường bắt buộc, định dạng email, số điện thoại, độ mạnh mật khẩu và việc tên đăng nhập, email, số điện thoại chưa được dùng. 4. Hệ thống tạo NguoiDung và KhachHang với hạng Đồng, lưu mật khẩu dạng băm. 5. Hệ thống thông báo đăng ký thành công và chuyển tới trang đăng nhập. |
| **Luồng sự kiện phụ** | A1: Tại bước 3 – Thiếu hoặc sai định dạng: đánh dấu trường lỗi, giữ dữ liệu đã nhập; quay lại bước 2. A2: Tại bước 3 – Tên đăng nhập, email hoặc số điện thoại đã tồn tại: thông báo trường bị trùng; email hoặc số điện thoại trùng thì gợi ý đăng nhập; kết thúc. |
| **Quy tắc nghiệp vụ** | BR04 |

#### UC02. Đăng nhập

**Bảng 2.3. ***Đặc tả Use Case UC02 – Đăng nhập*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC02 |
| **Tác nhân chính** | Người dùng (Khách hàng, NV bán hàng, NV kho, Kế toán, Quản trị viên) |
| **Mô tả** | Xác thực tài khoản để mở phiên làm việc với quyền theo vai trò. Kích hoạt khi người dùng chọn "Đăng nhập". |
| **Điều kiện tiên quyết** | Người dùng đã có tài khoản đang hoạt động. |
| **Điều kiện kết thúc** | Thành công: Phiên làm việc được tạo; giao diện chính hiển thị theo vai trò. Thất bại: Người dùng ở lại trang đăng nhập, không mở phiên. |
| **Luồng sự kiện chính** | 1. Hệ thống hiển thị form tài khoản và mật khẩu; người dùng có thể nhập tên đăng nhập, email hoặc số điện thoại. 2. Người dùng nhập thông tin và chọn "Đăng nhập". 3. Hệ thống tìm tài khoản theo tên đăng nhập, email hoặc số điện thoại (cả ba đều duy nhất), kiểm tra trạng thái khóa và so khớp mật khẩu đã băm. 4. Hệ thống đặt lại số lần sai, tạo phiên, ghi nhật ký đăng nhập. 5. Hệ thống chuyển tới trang chủ của vai trò. |
| **Luồng sự kiện phụ** | A1: Tại bước 3 – Sai tên đăng nhập hoặc mật khẩu: tăng số lần sai, thông báo chung "thông tin không đúng", cho nhập lại; sai 5 lần liên tiếp thì khóa tạm 15 phút. A2: Tại bước 3 – Tài khoản đang bị khóa: thông báo liên hệ quản trị viên; kết thúc. |
| **Quy tắc nghiệp vụ** | Không có (quy tắc khóa tài khoản nêu trong luồng phụ) |

#### UC03. Đổi mật khẩu

**Bảng 2.4. ***Đặc tả Use Case UC03 – Đổi mật khẩu*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC03 |
| **Tác nhân chính** | Người dùng |
| **Mô tả** | Cho phép người dùng thay mật khẩu. Kích hoạt khi chọn "Đổi mật khẩu", hoặc bắt buộc ở lần đăng nhập đầu của nhân viên mới. |
| **Điều kiện tiên quyết** | Người dùng đã đăng nhập. |
| **Điều kiện kết thúc** | Thành công: Mật khẩu mới được lưu dạng băm; các phiên khác bị đăng xuất. Thất bại: Mật khẩu cũ giữ nguyên. |
| **Luồng sự kiện chính** | 1. Hệ thống hiển thị form mật khẩu cũ, mật khẩu mới, nhập lại mật khẩu mới. 2. Người dùng nhập và chọn "Lưu". 3. Hệ thống kiểm tra mật khẩu cũ đúng, mật khẩu mới đủ mạnh, khác mật khẩu cũ và khớp ô nhập lại. 4. Hệ thống lưu mật khẩu mới, hủy các phiên khác và thông báo thành công. |
| **Luồng sự kiện phụ** | A1: Tại bước 3 – Mật khẩu cũ sai hoặc mật khẩu mới không hợp lệ: báo lỗi, không lưu; quay lại bước 2. |
| **Quy tắc nghiệp vụ** | Không có |

#### UC28. Quản lý người dùng và phân quyền

**Bảng 2.5. ***Đặc tả Use Case UC28 – Quản lý người dùng và phân quyền*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC28 |
| **Tác nhân chính** | Quản trị viên |
| **Mô tả** | Tạo, sửa, khóa tài khoản nhân viên và gán vai trò. Kích hoạt khi QTV mở "Người dùng". |
| **Điều kiện tiên quyết** | Đã đăng nhập với quyền quản trị hệ thống. |
| **Điều kiện kết thúc** | Thành công: Tài khoản nhân viên được tạo, sửa hoặc khóa; vai trò được gán; mọi thay đổi có nhật ký. Thất bại: Quyền hiện tại giữ nguyên. |
| **Luồng sự kiện chính** | 1. Hệ thống hiển thị danh sách nhân viên và khách hàng, lọc theo vai trò, trạng thái. 2. QTV chọn "Thêm nhân viên" hoặc chọn một tài khoản để sửa. 3. QTV nhập thông tin, gán vai trò (NV bán hàng, NV kho, Kế toán, Quản trị viên) hoặc khóa, mở khóa tài khoản. 4. Hệ thống kiểm tra tách nhiệm: một người không đồng thời giữ vai trò lập và duyệt cho hoàn tiền, kiểm kê. 5. Hệ thống lưu, ghi nhật ký; nhân viên mới nhận mật khẩu tạm và phải đổi ở lần đăng nhập đầu (UC03). |
| **Luồng sự kiện phụ** | A1: Tại bước 4 – Vi phạm tách nhiệm: báo lỗi, không lưu. A2: Tại bước 3 – QTV tự khóa tài khoản của mình hoặc gỡ quyền Quản trị viên cuối cùng: hệ thống từ chối. |
| **Quy tắc nghiệp vụ** | Không có |

### 2.2.2. Module M2 – Hàng hóa và chính sách bán

**Use Case:** UC25, UC26, UC27. **Tác nhân chính:** Quản trị viên. **Phụ trách:** Nguyễn Thị Hải Phượng.

Tạo dữ liệu nền cho bán sỉ: danh mục, sản phẩm, biến thể (màu – size – SKU), MOQ, bảng giá theo bậc và chính sách hạng khách hàng có ngày hiệu lực. Các module khác chỉ đọc dữ liệu này.

#### UC25. Quản lý danh mục, sản phẩm, biến thể

**Bảng 2.6. ***Đặc tả Use Case UC25 – Quản lý danh mục, sản phẩm, biến thể*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC25 |
| **Tác nhân chính** | Quản trị viên |
| **Mô tả** | Khai báo danh mục, sản phẩm và các biến thể theo màu, kích thước. Kích hoạt khi QTV mở "Sản phẩm". |
| **Điều kiện tiên quyết** | Đã đăng nhập với quyền quản trị sản phẩm. |
| **Điều kiện kết thúc** | Thành công: Danh mục, sản phẩm, biến thể được lưu; SKU duy nhất; mỗi biến thể mới có bản ghi tồn bằng 0. Thất bại: Dữ liệu sản phẩm giữ nguyên. |
| **Luồng sự kiện chính** | 1. QTV chọn Thêm hoặc Sửa danh mục, sản phẩm. 2. QTV nhập tên, danh mục, mô tả, trạng thái sản phẩm và tải ảnh lên (ảnh lưu trên kho lưu trữ tệp, cơ sở dữ liệu chỉ lưu đường dẫn thư mục ảnh). MOQ không nhập ở đây mà được khai báo cùng bảng giá trong UC26. 3. QTV khai báo biến thể theo màu và kích thước; hệ thống sinh SKU gợi ý. 4. Hệ thống kiểm tra trường bắt buộc, SKU không trùng, tổ hợp màu – kích thước không trùng trong cùng sản phẩm. 5. Hệ thống lưu; sản phẩm mới chỉ được bán khi đã có phiên bản bảng giá hiệu lực (UC26). Với biến thể mới tạo bản ghi TonKho bằng 0, giá vốn bằng 0 chờ nhập kho. |
| **Luồng sự kiện phụ** | A1: Tại bước 4 – Dữ liệu không hợp lệ: báo trường lỗi. A2: Tại bước 1 – Xóa sản phẩm hoặc biến thể đã phát sinh đơn hay phiếu kho: không cho xóa, chỉ cho chuyển Ngừng bán. |
| **Quy tắc nghiệp vụ** | BR01 |

#### UC26. Quản lý MOQ và bậc giá sỉ

**Bảng 2.7. ***Đặc tả Use Case UC26 – Quản lý MOQ và bậc giá sỉ*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC26 |
| **Tác nhân chính** | Quản trị viên |
| **Mô tả** | Thiết lập MOQ và bảng bậc giá theo tổng số lượng của sản phẩm. Kích hoạt khi QTV chọn "Giá sỉ" của một sản phẩm. |
| **Điều kiện tiên quyết** | Sản phẩm đã tồn tại. |
| **Điều kiện kết thúc** | Thành công: Phiên bản bảng giá mới (gồm MOQ và các bậc) được lưu với ngày hiệu lực; trước ngày đó MOQ và giá cũ vẫn áp dụng; đơn đã đặt không bị đổi giá. Thất bại: Bảng giá cũ giữ hiệu lực. |
| **Luồng sự kiện chính** | 1. Hệ thống hiển thị MOQ và bảng bậc giá đang hiệu lực, cùng phiên bản đã lên lịch (nếu có). 2. QTV nhập MOQ mới, các bậc (số lượng từ, đến, đơn giá) và một ngày hiệu lực chung. 3. Hệ thống kiểm tra bậc đầu tiên bắt đầu đúng bằng MOQ mới, các bậc liên tục và không chồng lấn, đơn giá lớn hơn 0, ngày hiệu lực không trước hôm nay. 4. QTV lưu; hệ thống tạo phiên bản bảng giá mới. MOQ là số lượng từ của bậc thấp nhất trong phiên bản. Khi kiểm tra MOQ và lấy đơn giá, hệ thống luôn chọn cùng một phiên bản có ngày hiệu lực lớn nhất không sau ngày đặt, nên MOQ và giá đổi cùng lúc và không phụ thuộc tác vụ định kỳ. SanPham.moq chỉ là bản sao để hiển thị. |
| **Luồng sự kiện phụ** | A1: Tại bước 3 – Bậc chồng lấn, bỏ trống khoảng hoặc bậc đầu khác MOQ: báo dòng lỗi, không lưu. A2: Tại bước 3 – Đơn giá bậc cao lớn hơn bậc thấp: cảnh báo, QTV xác nhận nếu có chủ đích. A3: Tại bước 4 – Đã có phiên bản lên lịch cho cùng ngày: phiên bản mới thay thế phiên bản đó. |
| **Quy tắc nghiệp vụ** | BR02 |

#### UC27. Quản lý hạng và chính sách khách hàng

**Bảng 2.8. ***Đặc tả Use Case UC27 – Quản lý hạng và chính sách khách hàng*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC27 |
| **Tác nhân chính** | Quản trị viên |
| **Mô tả** | Thiết lập ngưỡng doanh số, chiết khấu, hạn mức và thời hạn nợ của ba hạng; theo dõi kết quả xét hạng. Kích hoạt khi QTV mở "Chính sách hạng". |
| **Điều kiện tiên quyết** | Đã đăng nhập với quyền chính sách. |
| **Điều kiện kết thúc** | Thành công: Chính sách mới được lưu với ngày hiệu lực và lịch sử; không sửa đơn cũ. Thất bại: Chính sách cũ giữ nguyên hiệu lực. |
| **Luồng sự kiện chính** | 1. Hệ thống hiển thị chính sách đang hiệu lực của ba hạng. 2. QTV nhập ngưỡng doanh số, tỷ lệ chiết khấu, hạn mức, thời hạn nợ và ngày hiệu lực. 3. Hệ thống kiểm tra các ngưỡng liên tục, không chồng lấn; tỷ lệ trong 0–100%; hạn mức không âm; ngày hiệu lực không trước hôm nay. 4. QTV lưu; hệ thống tạo phiên bản ChinhSachHang mới. 5. Ngày 1 hằng tháng, tác vụ xét hạng áp dụng chính sách hiệu lực cho mọi khách và ghi LichSuHang; QTV xem kết quả. |
| **Luồng sự kiện phụ** | A1: Tại bước 3 – Giá trị không hợp lệ: báo trường lỗi, không lưu. A2: Tại bước 5 – QTV điều chỉnh hạng thủ công cho một khách: bắt buộc nhập lý do, lưu lịch sử, chỉ áp dụng cho đơn mới. |
| **Quy tắc nghiệp vụ** | BR03, BR04, BR05, BR06 |

### 2.2.3. Module M3 – Bán hàng

**Use Case:** UC04, UC05, UC06, UC07, UC09, UC12. **Tác nhân chính:** Khách hàng, NV bán hàng. **Phụ trách:** Nguyễn Thị Minh Thanh.

Đưa khách từ lúc xem hàng đến khi có đơn hợp lệ đã giữ hàng: tìm kiếm, xem chi tiết, giỏ hàng, đặt hàng sỉ (kiểm MOQ, tính giá, kiểm hạn mức, giữ hàng), theo dõi đơn và xử lý đơn ngoại lệ.

#### UC04. Xem, tìm kiếm sản phẩm

**Bảng 2.9. ***Đặc tả Use Case UC04 – Xem, tìm kiếm sản phẩm*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC04 |
| **Tác nhân chính** | Khách hàng |
| **Mô tả** | Tra cứu sản phẩm đang bán theo danh mục, từ khóa và bộ lọc. Kích hoạt khi khách mở trang sản phẩm hoặc nhập từ khóa. |
| **Điều kiện tiên quyết** | Khách đã đăng nhập. |
| **Điều kiện kết thúc** | Thành công: Danh sách sản phẩm đang bán khớp điều kiện lọc được hiển thị. Thất bại: Hiển thị danh sách rỗng kèm thông báo. |
| **Luồng sự kiện chính** | 1. Hệ thống hiển thị danh mục và các sản phẩm đang bán; mỗi thẻ có ảnh, tên, MOQ và giá bậc thấp nhất. 2. Khách nhập từ khóa hoặc chọn bộ lọc danh mục, màu, kích thước, khoảng giá. 3. Hệ thống lọc sản phẩm Đang bán có ít nhất một biến thể khớp. 4. Hệ thống hiển thị kết quả có phân trang và sắp xếp. 5. Khách chọn một sản phẩm để xem chi tiết (mở rộng sang UC05). |
| **Luồng sự kiện phụ** | A1: Tại bước 3 – Không có kết quả: thông báo và gợi ý bỏ bớt bộ lọc. |
| **Quy tắc nghiệp vụ** | BR01, BR02 |

#### UC05. Xem chi tiết sản phẩm

**Bảng 2.10. ***Đặc tả Use Case UC05 – Xem chi tiết sản phẩm*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC05 |
| **Tác nhân chính** | Khách hàng |
| **Mô tả** | Xem biến thể, MOQ, bậc giá và tình trạng hàng của một sản phẩm. Kích hoạt khi khách chọn một sản phẩm. |
| **Điều kiện tiên quyết** | Khách đang ở danh sách sản phẩm (UC04). |
| **Điều kiện kết thúc** | Thành công: Hiển thị đủ biến thể, MOQ, bậc giá, giá sau chiết khấu theo hạng và tình trạng hàng. Thất bại: Quay lại danh sách nếu sản phẩm không còn bán. |
| **Luồng sự kiện chính** | 1. Hệ thống lấy sản phẩm, biến thể, bậc giá đang hiệu lực và tỷ lệ chiết khấu theo hạng của khách. 2. Hệ thống hiển thị mô tả, ảnh, MOQ, bảng bậc giá kèm giá sau chiết khấu. 3. Hệ thống hiển thị lưới màu × kích thước với tình trạng "còn hàng", "sắp hết" hoặc "hết hàng" theo tồn khả dụng; không hiển thị số tồn chính xác. 4. Khách nhập số lượng từng biến thể và chọn "Thêm vào giỏ" (chuyển sang UC06). |
| **Luồng sự kiện phụ** | A1: Tại bước 1 – Sản phẩm vừa chuyển sang Ngừng bán: thông báo và quay lại danh sách. |
| **Quy tắc nghiệp vụ** | BR01, BR02, BR03, BR07 |

#### UC06. Quản lý giỏ hàng

**Bảng 2.11. ***Đặc tả Use Case UC06 – Quản lý giỏ hàng*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC06 |
| **Tác nhân chính** | Khách hàng |
| **Mô tả** | Thêm, sửa, xóa các dòng biến thể trong giỏ trước khi đặt hàng. Kích hoạt khi khách thêm sản phẩm hoặc mở giỏ hàng. |
| **Điều kiện tiên quyết** | Khách đã đăng nhập. |
| **Điều kiện kết thúc** | Thành công: Giỏ hàng lưu đúng các dòng biến thể và số lượng; không giữ hàng trong kho. Thất bại: Giỏ hàng giữ nội dung trước thao tác. |
| **Luồng sự kiện chính** | 1. Khách thêm biến thể với số lượng từ UC05, hoặc mở giỏ hàng. 2. Hệ thống cộng dồn số lượng nếu biến thể đã có trong giỏ, lưu thời điểm cập nhật. 3. Hệ thống hiển thị giỏ theo nhóm sản phẩm: tổng số lượng mỗi sản phẩm so với MOQ, bậc giá tạm tính, tạm tính tiền hàng. 4. Khách sửa số lượng hoặc xóa dòng; hệ thống tính lại như bước 3. 5. Khách chọn "Đặt hàng" (chuyển sang UC07). |
| **Luồng sự kiện phụ** | A1: Tại bước 2 – Số lượng không phải số nguyên dương: báo lỗi dòng. A2: Tại bước 3 – Sản phẩm chưa đạt MOQ: cảnh báo số còn thiếu; vẫn cho lưu giỏ nhưng UC07 sẽ từ chối đặt. A3: Tại bước 3 – Biến thể đã ngừng bán: đánh dấu dòng, yêu cầu xóa trước khi đặt. |
| **Quy tắc nghiệp vụ** | BR02, BR07 |

#### UC07. Đặt hàng sỉ

**Bảng 2.12. ***Đặc tả Use Case UC07 – Đặt hàng sỉ*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC07 |
| **Tác nhân chính** | Khách hàng |
| **Mô tả** | Tạo đơn sỉ từ giỏ hàng, kiểm tra MOQ, giá bậc, tồn khả dụng và điều kiện mua chịu rồi giữ toàn bộ hàng. Kích hoạt khi khách chọn "Đặt hàng" trên giỏ. |
| **Điều kiện tiên quyết** | Khách đã đăng nhập; giỏ hàng có ít nhất một biến thể. |
| **Điều kiện kết thúc** | Thành công: DonHang và ChiTietDonHang được lưu kèm đơn giá, hạng, tỷ lệ chiết khấu tại thời điểm đặt; toàn bộ hàng được giữ; đơn ở trạng thái Chờ thanh toán hoặc Sẵn sàng xuất kho. Thất bại: Không tạo đơn, không giữ hàng; giỏ hàng giữ nguyên để khách sửa. |
| **Luồng sự kiện chính** | 1. Hệ thống hiển thị form đặt hàng: thông tin nhận hàng (mặc định theo hồ sơ) và hình thức thanh toán; lựa chọn "Mua chịu" chỉ hiện khi hạng của khách có hạn mức lớn hơn 0. (thông điệp 1–6) 2. Khách nhập thông tin nhận hàng, chọn hình thức thanh toán; hệ thống lập đơn nháp. (7–8) 3. Hệ thống lấy các dòng giỏ, gộp số lượng theo sản phẩm; với từng sản phẩm kiểm tra Đang bán, đạt MOQ và lấy đơn giá bậc theo tổng số lượng. (9–14, loop) 4. Hệ thống lấy hạng và tỷ lệ chiết khấu, tính tiền hàng, chiết khấu, phí vận chuyển, tổng thanh toán và hiển thị bảng tổng hợp. (17–21) 5. Khách chọn "Xác nhận đặt hàng". (22–23) 6. Hệ thống mở một giao dịch dữ liệu và kiểm tra lại sản phẩm còn Đang bán, đơn giá và chính sách hạng của phiên bản hiện hành; nếu tổng tiền khác bảng đã hiển thị thì hoàn tác và hiển thị lại để khách xác nhận (23a–23b). Với đơn mua chịu: khóa hồ sơ tín dụng của khách, rồi kiểm tra không có nợ quá hạn và dư nợ + cam kết + tổng thanh toán đơn mới ≤ hạn mức. Đơn trả trước bỏ qua bước này. (24–26) 7. Hệ thống khóa bản ghi TonKho của từng SKU theo thứ tự SKU cố định và kiểm tra tồn khả dụng đủ cho toàn bộ đơn. (29–30, loop) 8. Hệ thống tạo DonHang (lưu bản chụp đơn giá, hạng, tỷ lệ chiết khấu), ChiTietDonHang, LichSuTrangThaiDon và GiuHang cho từng SKU, tăng tồn đã giữ. (33–35) 9. Đơn trả trước chuyển Chờ thanh toán với hạn giữ 48 giờ; đơn mua chịu chuyển Sẵn sàng xuất kho, cam kết mua chịu của khách tăng thêm tổng thanh toán của đơn. (36–37) 10. Hệ thống ghi giao dịch dữ liệu (commit), nhả các khóa, xóa giỏ hàng, hiển thị mã đơn; đơn trả trước có nút "Thanh toán ngay" (mở rộng sang UC08). (38–40, 45) |
| **Luồng sự kiện phụ** | A1: Tại bước 3 – Sản phẩm ngừng bán hoặc chưa đạt MOQ: báo tên sản phẩm và số lượng còn thiếu, quay về giỏ hàng. (15–16) A2: Tại bước 6 – Có nợ quá hạn hoặc vượt hạn mức: hoàn tác giao dịch (nhả khóa hồ sơ tín dụng), báo lý do và hạn mức còn khả dụng, đề nghị chuyển sang trả trước. Khách đồng ý thì hệ thống thực hiện lại từ bước 6 với hình thức trả trước; không đồng ý thì quay về giỏ hàng. (27–28, 41–43) A3: Tại bước 7 – Một SKU không đủ tồn khả dụng: hoàn tác toàn bộ giao dịch, báo SKU và số lượng khả dụng, không tạo đơn. (31–32, 44) A4: Tại bước 8 – Lỗi lưu dữ liệu: hoàn tác toàn bộ, không giữ hàng, thông báo thử lại. Ghi chú: hai đơn mua chịu của cùng một khách gửi đồng thời được xử lý tuần tự vì đơn sau phải chờ khóa hồ sơ tín dụng ở bước 6; do đó tổng nghĩa vụ không thể vượt hạn mức. |
| **Quy tắc nghiệp vụ** | BR01, BR02, BR03, BR05, BR06, BR07, BR08 |

#### UC09. Theo dõi đơn hàng

**Bảng 2.13. ***Đặc tả Use Case UC09 – Theo dõi đơn hàng*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC09 |
| **Tác nhân chính** | Khách hàng |
| **Mô tả** | Xem danh sách và chi tiết các đơn của mình. Kích hoạt khi khách mở "Đơn hàng của tôi". |
| **Điều kiện tiên quyết** | Khách đã đăng nhập. |
| **Điều kiện kết thúc** | Thành công: Khách thấy đúng các đơn của mình với trạng thái đơn, trạng thái thanh toán và vận đơn. Thất bại: Chỉ hiển thị, không thay đổi dữ liệu. |
| **Luồng sự kiện chính** | 1. Hệ thống hiển thị danh sách đơn của khách, mới nhất trước, có lọc theo trạng thái. 2. Khách chọn một đơn. 3. Hệ thống hiển thị chi tiết dòng hàng, tiền, hình thức và trạng thái thanh toán, mã vận đơn, lịch sử trạng thái và các yêu cầu hủy, trả, đổi liên quan. 4. Tùy trạng thái, hệ thống hiện nút "Thanh toán ngay" (UC08) hoặc "Yêu cầu hủy / trả / đổi" (UC10). |
| **Luồng sự kiện phụ** | A1: Tại bước 2 – Khách truy cập mã đơn của khách khác: từ chối, ghi nhật ký. |
| **Quy tắc nghiệp vụ** | BR08, BR12, BR13 |

#### UC12. Xử lý đơn ngoại lệ

**Bảng 2.14. ***Đặc tả Use Case UC12 – Xử lý đơn ngoại lệ*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC12 |
| **Tác nhân chính** | Nhân viên bán hàng |
| **Mô tả** | Xử lý các đơn bị dừng luồng tự động: giữ lại hàng hoặc hủy. Đơn ngoại lệ phải được xử lý trong thời hạn quy định ở BR08. Kích hoạt khi NV chọn đơn trong danh sách "Đơn ngoại lệ" (sắp theo thời hạn xử lý còn lại). |
| **Điều kiện tiên quyết** | Đơn ở trạng thái Chờ xử lý ngoại lệ với một trong ba lý do: quá hạn giữ hàng, thiếu hàng khi xuất kho, đã thanh toán nhưng thiếu hàng. |
| **Điều kiện kết thúc** | Thành công: Đơn được giữ lại hàng và quay lại luồng chính, hoặc bị hủy toàn bộ với hàng giữ, cam kết được giải phóng. Thất bại: Đơn giữ nguyên trạng thái ngoại lệ; tồn và công nợ không đổi. |
| **Luồng sự kiện chính** | 1. Tác vụ định kỳ (15 phút một lần) tìm đơn trả trước Chờ thanh toán đã quá hạn giữ mà chưa thu đủ: giải phóng hàng giữ, chuyển đơn sang Chờ xử lý ngoại lệ với lý do QUA_HAN_GIU, ghi ngay_vao_ngoai_le và thông báo cho khách, NV bán hàng. Khách vẫn được thanh toán tiếp để khôi phục đơn (A4); không có khoản hoàn nào được lập ở bước này. 2. Hệ thống hiển thị lý do ngoại lệ, chi tiết đơn, số đã thu, thời hạn xử lý còn lại và tồn khả dụng hiện tại của từng SKU (bao hàm UC29). 3. NV liên hệ khách và chọn "Giữ lại hàng" hoặc "Hủy đơn". 4. Nếu chọn giữ lại: hệ thống khóa đơn, các bản ghi giữ hiện hành và tồn kho theo thứ tự SKU cố định; giữ nguyên phân bổ Đang giữ còn hợp lệ và đủ số lượng. Với SKU chưa có phân bổ hoặc phân bổ thiếu, không còn hợp lệ, hệ thống giải phóng bản ghi cũ (nếu có), kiểm tra tồn khả dụng rồi tạo GiuHang mới đủ số lượng trong cùng giao dịch. Chỉ ghi nhận khi mọi SKU được giữ đủ; nếu thiếu thì hoàn tác các thay đổi của lần giữ lại. Mỗi đơn và SKU có tối đa một bản ghi Đang giữ; bản ghi lịch sử không được kích hoạt lại. Đơn đã thu đủ hoặc đơn mua chịu chuyển Sẵn sàng xuất kho (hetHanLuc rỗng). Đơn chưa thu đủ chỉ được giữ lại một lần (so_lan_giu_lai = 0): đơn chuyển Chờ thanh toán với hetHanLuc = thời điểm giữ lại + 48 giờ, và thời hạn tự hủy 72 giờ của đợt ngoại lệ cũ bị dừng hẳn (ngay_vao_ngoai_le đặt về rỗng). 5. Nếu chọn hủy: hệ thống giải phóng toàn bộ hàng còn giữ và cam kết mua chịu (nếu có), chuyển đơn sang Đã hủy. Nếu đã thu tiền, NV lập DeNghiHoanTien cho phần nghĩa vụ hoàn chưa được bao phủ bởi các đề nghị Chờ duyệt, Đã duyệt hoặc Đã hoàn; kiểm tra giới hạn và chờ Kế toán duyệt theo UC21. 6. Hệ thống lưu lịch sử với lý do, người xử lý và thông báo cho khách. |
| **Luồng sự kiện phụ** | A1: Tại bước 4 – Vẫn thiếu hàng: đơn giữ trạng thái ngoại lệ, NV ghi ngày hẹn kiểm tra lại trong thời hạn xử lý. NV không được sửa số lượng hay vượt hạn mức; khách muốn mua ít hơn thì hủy và đặt đơn mới. A2: Tại bước 4 – Đơn mua chịu mà khách đã phát sinh nợ quá hạn: hủy đơn theo bước 5; khách có thể tạo đơn trả trước mới. Không đổi hình thức thanh toán của đơn đã tạo. A3: Tại bước 4 – Đơn chưa thanh toán đã được giữ lại một lần (so_lan_giu_lai = 1): không cho giữ lại lần hai; NV chỉ có thể hủy hoặc chờ khách thanh toán. A4: Trong thời hạn xử lý – Khách thanh toán làm đơn QUA_HAN_GIU thu đủ (UC08, UC19): hệ thống tự thử giữ lại theo cơ chế tại bước 4, chỉ bổ sung phân bổ còn thiếu và không kích hoạt lại bản ghi lịch sử. Giữ đủ hàng thì đặt hetHanLuc rỗng cho các bản ghi Đang giữ và khôi phục đơn về Sẵn sàng xuất kho; thiếu thì đơn ở lại ngoại lệ với lý do DA_TT_THIEU_HANG. A5: Đơn được giữ lại mà hết hạn giữ mới vẫn chưa thu đủ: tác vụ định kỳ giải phóng hàng giữ, đưa đơn vào đợt ngoại lệ mới (QUA_HAN_GIU) với 72 giờ mới; trong đợt này đơn không được gia hạn nữa. Hết 72 giờ mà đơn chưa thu đồng nào thì hệ thống tự hủy (không phát sinh hoàn tiền). Đơn đã thu một phần hoặc thu đủ không bị tự hủy; hệ thống nhắc NV và quản trị viên cho đến khi NV giữ lại hoặc hủy theo bước 5. |
| **Quy tắc nghiệp vụ** | BR05, BR07, BR08, BR13, BR15 |

### 2.2.4. Module M4 – Kho và giao hàng

**Use Case:** UC15, UC16, UC17, UC18, UC29, UC13. **Tác nhân chính:** NV kho, NV bán hàng, Đơn vị vận chuyển. **Phụ trách:** Hoàng Hương Giang.

Quản lý hàng thật trong kho: nhập thành phẩm từ xưởng, xuất kho nguyên đơn, nhập lại hàng trả và hàng hoàn, kiểm kê, tra cứu tồn và giao hàng qua đơn vị vận chuyển.

#### UC15. Nhập kho thành phẩm

**Bảng 2.15. ***Đặc tả Use Case UC15 – Nhập kho thành phẩm*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC15 |
| **Tác nhân chính** | Nhân viên kho |
| **Mô tả** | Nhập thành phẩm xưởng bàn giao vào kho kèm giá vốn. Kích hoạt khi NV chọn "Lập phiếu nhập thành phẩm". |
| **Điều kiện tiên quyết** | Đã đăng nhập với quyền kho; các biến thể đã được khai báo (UC25). |
| **Điều kiện kết thúc** | Thành công: Phiếu nhập thành phẩm được lưu; tồn thực tế tăng; giá vốn bình quân được tính lại. Thất bại: Không lưu phiếu; tồn và giá vốn không đổi. |
| **Luồng sự kiện chính** | 1. Hệ thống tạo PhieuNhap nháp loại THANH_PHAM với số phiếu tự sinh và ngày nhập. 2. NV quét hoặc chọn SKU, nhập số lượng và giá vốn đơn vị do doanh nghiệp xác nhận cho từng dòng. 3. Hệ thống kiểm tra SKU tồn tại, số lượng và giá vốn lớn hơn 0; lặp lại bước 2–3 cho đến khi nhập đủ. 4. NV chọn "Xác nhận nhập kho". 5. Hệ thống, trong một giao dịch, lưu phiếu, tăng tồn thực tế và tính lại giá vốn bình quân từng biến thể theo BR10. 6. Hệ thống hiển thị phiếu đã lưu cùng tồn và giá vốn mới. |
| **Luồng sự kiện phụ** | A1: Tại bước 3 – SKU chưa tồn tại: báo lỗi dòng; NV đề nghị Quản trị viên khai báo biến thể trước. A2: Tại bước 5 – Lỗi lưu: hoàn tác toàn bộ phiếu. Ghi chú: phiếu đã xác nhận không được sửa hay xóa; sai sót được xử lý bằng kiểm kê và phiếu điều chỉnh (UC18). |
| **Quy tắc nghiệp vụ** | BR01, BR10 |

#### UC16. Xuất kho theo đơn

**Bảng 2.16. ***Đặc tả Use Case UC16 – Xuất kho theo đơn*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC16 |
| **Tác nhân chính** | Nhân viên kho |
| **Mô tả** | Xuất nguyên đơn khi đủ toàn bộ SKU. Kích hoạt khi NV chọn đơn trong danh sách "Chờ xuất kho". |
| **Điều kiện tiên quyết** | Đơn ở trạng thái Sẵn sàng xuất kho; toàn bộ hàng đang được giữ. Đơn trả trước đã thanh toán đủ thì bản ghi giữ hàng không còn hạn (BR08), nên không bị giải phóng trong lúc chờ xuất. |
| **Điều kiện kết thúc** | Thành công: Một PhieuXuat duy nhất cho đơn với giá vốn đơn vị từng SKU; tồn thực tế và tồn đã giữ cùng giảm đúng số lượng đơn; đơn Đã xuất kho. Thất bại: Không trừ tồn của bất kỳ SKU nào. |
| **Luồng sự kiện chính** | 1. NV chọn đơn; hệ thống chuyển đơn sang Đang chuẩn bị hàng và in phiếu lấy hàng. 2. NV lấy hàng, quét từng SKU và đóng gói. 3. NV chọn "Xác nhận xuất kho" khi đã đủ toàn bộ số lượng. 4. Hệ thống đối chiếu SKU và số lượng đã quét với chi tiết đơn; kiểm tra các bản ghi GiuHang Đang giữ hiện hành của đơn bảo đảm đủ SKU và đúng số lượng cần xuất. Các bản ghi lịch sử không thuộc phạm vi kiểm tra lượng giữ hiện tại. 5. Hệ thống khóa và kiểm tra lại các bản ghi giữ hiện hành trong cùng giao dịch lập phiếu xuất; ghi giá vốn bình quân hiện tại của từng SKU, giảm tồn thực tế và tồn đã giữ, chỉ chuyển các bản ghi GiuHang Đang giữ của lần xuất này sang Đã xuất và chuyển đơn sang Đã xuất kho. Bản ghi lịch sử giữ nguyên. 6. Hệ thống thông báo cho NV bán hàng để lập vận đơn (UC13). |
| **Luồng sự kiện phụ** | A1: Tại bước 2 hoặc 4 – Thiếu hoặc lệch bất kỳ SKU nào: không xuất SKU nào, đơn chuyển Chờ xử lý ngoại lệ (lý do thiếu hàng khi xuất) và sinh đề nghị kiểm kê cho SKU đó. A2: Tại bước 4 – Đơn đã bị hủy trong lúc chuẩn bị: hệ thống dừng; NV đưa hàng về vị trí cũ. A3: Tại bước 5 – Gửi xác nhận lặp: phiếu xuất là duy nhất theo đơn nên hệ thống trả phiếu đã có, không trừ tồn lần hai. |
| **Quy tắc nghiệp vụ** | BR07, BR08, BR09, BR10 |

#### UC17. Kiểm tra và nhập lại hàng trả, hàng hoàn

**Bảng 2.17. ***Đặc tả Use Case UC17 – Kiểm tra và nhập lại hàng trả, hàng hoàn*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC17 |
| **Tác nhân chính** | Nhân viên kho |
| **Mô tả** | Kiểm tra, phân loại và nhập lại hàng trả hoặc hàng hoàn. Kích hoạt khi kho nhận kiện hàng trả về. |
| **Điều kiện tiên quyết** | Có lệnh nhận hàng: một PhieuNhap ở trạng thái Nháp (HANG_TRA do UC14 trả, đổi; HOAN_NHAP do UC14 hủy sau xuất hoặc UC13 giao thất bại), gắn phiếu xuất gốc và, nếu có, yêu cầu của khách. |
| **Điều kiện kết thúc** | Thành công: Hàng đạt được nhập lại tồn bán theo giá vốn đã xuất; hàng lỗi sản xuất được ghi riêng; kết quả trả về ca đã tạo lệnh. Thất bại: Không tăng tồn khi chưa kiểm xong. |
| **Luồng sự kiện chính** | 1. NV mở lệnh nhận hàng; hệ thống hiển thị SKU, số lượng tối đa còn được nhận (lượng trên lệnh trừ số đã kiểm nhận ở các lần trước) và giá vốn trên phiếu xuất gốc. 2. NV kiểm từng SKU và nhập ba số: Đạt, Lỗi (lỗi sản xuất với hàng trả; hỏng với hàng hoàn), Không chấp nhận. 3. Hệ thống kiểm tra tổng ba số không vượt số lượng còn được nhận. 4. NV xác nhận. 5. Trong một giao dịch, hệ thống lưu kết quả kiểm nhận trên ChiTietPhieuNhap (so_luong = Đạt, so_luong_loi, so_luong_khong_nhan, gia_von_don_vi = giá vốn trên dòng phiếu xuất gốc), chuyển phiếu sang Đã xác nhận với ngay_xac_nhan, tăng tồn thực tế bằng phần Đạt và tính lại giá vốn bình quân. Phần Lỗi không nhập tồn bán được; hệ thống ghi tối đa một ChiPhi cho mỗi phiếu nhập (chống trùng theo phieu_nhap_id, nên nhận hàng nhiều đợt sinh nhiều dòng, mỗi đợt một dòng): HANG_HONG = Σ (so_luong_loi × gia_von_don_vi), gắn phieu_nhap_id (và yeu_cau_huy_tra_id nếu có). Với hàng trả, kết quả cộng dồn vào ChiTietYeuCau. 6. Hệ thống trả kết quả về UC14 hoặc UC13. Nếu còn lượng chưa nhận, tạo lệnh nhận tiếp. Với trả hoặc đổi hàng, mỗi đợt chỉ cộng dồn kiểm nhận, cập nhật tồn và chi phí hàng hỏng như bước 5; chưa chốt TRA_HANG, giảm công nợ hay nghĩa vụ hoàn khi chưa nhận đủ và chưa đóng phần thiếu. UC14 chốt các nội dung này một lần khi đủ điều kiện. |
| **Luồng sự kiện phụ** | A1: Tại bước 2 – Hàng hoàn bị hỏng do vận chuyển: NV ghi biên bản (lưu đường dẫn ở chung_tu của ChiPhi); lượng hỏng ghi ở so_luong_loi, chi phí gắn phiếu nhập hoàn và qua đó gắn phiếu xuất gốc; bồi thường của đơn vị vận chuyển theo dõi ngoài hệ thống. Ghi chú: hàng hoàn do giao thất bại không có yêu cầu của khách nên kết quả kiểm nhận chỉ lưu trên ChiTietPhieuNhap; đơn chưa ghi doanh thu nên không lập bút toán TRA_HANG. Nhận hàng lặp lại không tạo thêm phiếu hay chi phí vì mỗi phiếu nháp chỉ xác nhận được một lần. |
| **Quy tắc nghiệp vụ** | BR10, BR15, BR16 |

#### UC18. Kiểm kê kho

**Bảng 2.18. ***Đặc tả Use Case UC18 – Kiểm kê kho*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC18 |
| **Tác nhân chính** | Nhân viên kho; tác nhân phụ: Kế toán (duyệt) |
| **Mô tả** | Đối chiếu tồn sổ sách với tồn đếm thực tế và điều chỉnh khi được duyệt. Kích hoạt theo kỳ kiểm kê hoặc đề nghị kiểm kê từ UC16. |
| **Điều kiện tiên quyết** | Đã đăng nhập với quyền kho. |
| **Điều kiện kết thúc** | Thành công: Phiếu kiểm kê được duyệt; chênh lệch được điều chỉnh bằng phiếu nhập hoặc phiếu xuất điều chỉnh; thiếu hụt được ghi chi phí hao hụt. Thất bại: Tồn kho không đổi cho tới khi phiếu được duyệt. |
| **Luồng sự kiện chính** | 1. NV kho lập PhieuKiemKe, chọn phạm vi SKU. 2. Với từng SKU, NV hoàn tất các phiếu nhập, xuất đang xử lý rồi bắt đầu lượt đếm. Kho tạm dừng di chuyển vật lý và xác nhận nhập, xuất của SKU đó; hệ thống chụp tồn sổ sách, NV đếm và chốt tồn đếm trong cùng khoảng dừng. Việc tạm dừng chỉ áp dụng cho SKU đang đếm, không dừng toàn kho và không kéo dài đến lúc Kế toán duyệt. 3. Hệ thống tính chênh lệch = tồn đếm − tồn sổ sách đã chụp và giá trị theo giá vốn bình quân. Sau khi chốt số đếm, cho SKU hoạt động lại; NV gửi phiếu duyệt. Nếu lượt đếm bị gián đoạn hoặc có di chuyển ngoài quy trình trước khi chốt, hủy kết quả lượt đó và chụp, đếm lại. 4. Kế toán xem phiếu và chọn "Duyệt". 5. Hệ thống điều chỉnh theo chênh lệch chứ không ghi đè tồn: tồn thực tế mới = tồn thực tế hiện tại + chênh lệch, nên các phiếu nhập, xuất phát sinh trong lúc chờ duyệt được giữ nguyên. Hệ thống lập phiếu nhập điều chỉnh tăng hoặc phiếu xuất điều chỉnh giảm và ghi ChiPhi hao hụt cho phần thiếu. |
| **Luồng sự kiện phụ** | A1: Tại bước 4 – Kế toán từ chối: phiếu trả về NV kho kèm lý do để đếm lại. A2: Tại bước 2 – Còn phiếu nhập hoặc xuất của SKU chưa xác nhận: hoàn tất phiếu trước khi chụp tồn. Trong lượt đếm, yêu cầu nhập, xuất mới của SKU phải chờ đến khi chốt số đếm; không giữ khóa giao dịch CSDL xuyên suốt thao tác đếm thủ công. A3: Tại bước 5 – Chênh lệch giảm ảnh hưởng hàng đã giữ: giải phóng phân bổ của các đơn bị ảnh hưởng và chuyển đơn sang Chờ xử lý ngoại lệ trong cùng giao dịch; tồn đã giữ không vượt tồn thực tế. Ghi chú: người duyệt phải khác người lập phiếu. A4: Tại bước 5 – Chống duyệt lặp: hệ thống cập nhật phiếu bằng điều kiện trang_thai = CHO_DUYET; nếu không cập nhật được dòng nào (đã được duyệt hoặc từ chối) thì dừng, không điều chỉnh tồn lần hai. Nếu điều chỉnh giảm làm tồn thực tế âm (do đã xuất sau thời điểm đếm), hệ thống chặn và trả phiếu về để đếm lại. |
| **Quy tắc nghiệp vụ** | BR07, BR10, BR11 |

#### UC29. Tra cứu tồn kho

**Bảng 2.19. ***Đặc tả Use Case UC29 – Tra cứu tồn kho*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC29 |
| **Tác nhân chính** | NV kho, NV bán hàng |
| **Mô tả** | Xem tồn thực tế, tồn đã giữ, tồn khả dụng của SKU. Kích hoạt khi người dùng mở "Tồn kho" hoặc được gọi từ UC12. |
| **Điều kiện tiên quyết** | Đã đăng nhập với quyền kho hoặc bán hàng. |
| **Điều kiện kết thúc** | Thành công: Hiển thị ba số tồn và các đơn đang giữ của SKU được chọn. Thất bại: Chỉ hiển thị, không thay đổi dữ liệu. |
| **Luồng sự kiện chính** | 1. Người dùng nhập SKU, tên sản phẩm hoặc quét mã. 2. Hệ thống hiển thị các biến thể khớp với ba số tồn; NV kho thấy thêm giá vốn bình quân. 3. Người dùng chọn một SKU; hệ thống liệt kê đơn đang giữ hàng, hạn giữ và các phiếu nhập, xuất gần nhất. |
| **Luồng sự kiện phụ** | A1: Tại bước 2 – Không tìm thấy: thông báo, gợi ý tìm theo tên sản phẩm. |
| **Quy tắc nghiệp vụ** | BR07 |

#### UC13. Quản lý giao hàng

**Bảng 2.20. ***Đặc tả Use Case UC13 – Quản lý giao hàng*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC13 |
| **Tác nhân chính** | Nhân viên bán hàng; tác nhân phụ: Đơn vị vận chuyển |
| **Mô tả** | Lập vận đơn, bàn giao hàng và ghi nhận kết quả giao. Kích hoạt khi đơn chuyển sang Đã xuất kho. |
| **Điều kiện tiên quyết** | Đơn ở trạng thái Đã xuất kho. |
| **Điều kiện kết thúc** | Thành công: Đơn có đúng một vận đơn; khi giao thành công, đơn Hoàn thành và doanh thu, giá vốn, khoản phải thu được ghi nhận một lần. Thất bại: Trạng thái giao hàng giữ giá trị gần nhất đã xác nhận. |
| **Luồng sự kiện chính** | 1. NV chọn đơn Đã xuất kho và chọn "Tạo vận đơn". 2. Hệ thống gửi yêu cầu tạo vận đơn (địa chỉ, người nhận, số kiện) tới đơn vị vận chuyển. 3. Đơn vị vận chuyển trả mã vận đơn; hệ thống lưu VanDon cho đơn. 4. NV bàn giao kiện hàng và chọn "Xác nhận bàn giao"; đơn chuyển Đang giao. 5. Đơn vị vận chuyển cập nhật trạng thái; hệ thống lưu từng lần cập nhật. 6. Khi nhận trạng thái Giao thành công, trong một giao dịch, hệ thống chuyển đơn Hoàn thành và ghi ButToanGhiNhan loại BAN_HANG: doanh thu, chiết khấu, giá vốn lấy từ phiếu xuất. 7. Với đơn mua chịu, hệ thống tạo KhoanPhaiThu bằng tổng thanh toán, ngày đến hạn = ngày giao + thời hạn nợ lưu trên đơn; cam kết tự giảm vì đơn đã Hoàn thành. 8. Hệ thống thông báo cho khách. |
| **Luồng sự kiện phụ** | A1: Tại bước 2 – Kết nối đơn vị vận chuyển lỗi: NV nhập mã vận đơn thủ công; hệ thống kiểm tra mã chưa dùng cho đơn khác. A2: Tại bước 5 – Giao không thành công lần đầu: giao lại trên cùng vận đơn; đơn vẫn Đang giao. A3: Tại bước 5 – Đơn vị vận chuyển báo hoàn hàng: đơn chuyển Giao thất bại, hệ thống tạo lệnh nhận hàng (phiếu nhập nháp HOAN_NHAP gắn phiếu xuất của đơn) cho kho (UC17). Khi toàn bộ lượng đã được kiểm nhận và xử lý, đơn bị hủy theo BR15; đơn đã thu tiền thì NV lập đề nghị hoàn (UC21). A4: Tại bước 5 – Không đồng bộ được trạng thái: giữ trạng thái gần nhất; NV cập nhật thủ công kèm bằng chứng và lý do. |
| **Quy tắc nghiệp vụ** | BR12, BR14, BR15 |

### 2.2.5. Module M5 – Tài chính và công nợ

**Use Case:** UC08, UC11, UC19, UC20, UC21, UC22. **Tác nhân chính:** Khách hàng, Kế toán, Cổng thanh toán. **Phụ trách:** Trần Gia Trung.

Theo dõi dòng tiền: thanh toán trực tuyến và thủ công, khoản phải thu và công nợ, hoàn tiền, chi phí; ghi nhận doanh thu và giá vốn khi giao thành công.

#### UC08. Thanh toán trực tuyến

**Bảng 2.21. ***Đặc tả Use Case UC08 – Thanh toán trực tuyến*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC08 |
| **Tác nhân chính** | Khách hàng; tác nhân phụ: Cổng thanh toán |
| **Mô tả** | Thanh toán đơn trả trước hoặc trả nợ khoản phải thu qua cổng thanh toán. Kích hoạt khi khách chọn "Thanh toán ngay" trên đơn hoặc "Trả nợ" trên màn hình công nợ. |
| **Điều kiện tiên quyết** | Khách đã đăng nhập; có đơn trả trước chưa thu đủ (Chờ thanh toán hoặc Chờ xử lý ngoại lệ do quá hạn giữ) hoặc khoản phải thu còn số dư. |
| **Điều kiện kết thúc** | Thành công: Giao dịch được ghi đúng một lần; đơn trả trước chuyển Sẵn sàng xuất kho hoặc số dư phải thu giảm tương ứng. Thất bại: Không ghi nhận khoản thu khi chưa xác minh được kết quả; trạng thái đơn và công nợ không đổi. |
| **Luồng sự kiện chính** | 1. Hệ thống xác định số tiền: với đơn trả trước là số còn phải thu = tổng thanh toán − tổng đã thu hợp lệ của đơn; với khoản phải thu, khách nhập số tiền không vượt số dư. 2. Hệ thống tạo GiaoDichThanhToan trạng thái Khởi tạo và chuyển khách sang trang của cổng thanh toán. 3. Khách thực hiện thanh toán trên cổng. 4. Cổng gửi kết quả có chữ ký về hệ thống. 5. Hệ thống xác minh chữ ký, mã giao dịch, số tiền, đối tượng thanh toán và kiểm tra khoản thu cùng mã tham chiếu chưa được ghi nhận thành công. 6. Trong một giao dịch dữ liệu, hệ thống khóa đơn hoặc khoản phải thu và ghi giao dịch Thành công. Với đơn đã hủy, áp dụng ngay A6, không chạy nhánh giữ hàng hoặc chuyển Sẵn sàng xuất kho. Với đơn trả trước còn hiệu lực: cộng số đã thu; còn thiếu thì ghi Thu một phần và giữ trạng thái xử lý hiện tại. Nếu đã thu đủ, ghi Đã thu đủ; chỉ bỏ hạn giữ và chuyển Sẵn sàng xuất kho khi các SKU được giữ đủ. Nếu đã quá hạn giữ, áp dụng A5. Với khoản phải thu: giảm số dư; số dư bằng 0 thì chuyển Tất toán. 7. Hệ thống thông báo kết quả cho khách. |
| **Luồng sự kiện phụ** | A1: Tại bước 3 – Khách hủy hoặc thanh toán thất bại: giao dịch Thất bại; đơn giữ trạng thái hiện tại, khách thử lại được trong hạn giữ. A2: Tại bước 4 – Không nhận được kết quả: giao dịch chuyển Chờ xác minh; tác vụ đối soát định kỳ hỏi lại cổng và tiếp tục từ bước 5. A3: Tại bước 5 – Khoản thu cùng mã tham chiếu đã được ghi nhận thành công: bỏ qua, trả kết quả cũ, không tạo khoản thu thứ hai. Giao dịch cùng mã đang ở Khởi tạo hoặc Chờ xác minh vẫn được xử lý tiếp. A4: Tại bước 5 – Sai chữ ký hoặc sai số tiền: giao dịch chuyển Cần đối soát, không ghi nhận; Kế toán kiểm tra. A5: Tại bước 6 – Đơn đã quá hạn giữ hàng và khoản thu làm đơn thu đủ: hệ thống thử giữ lại theo UC12 bước 4, chỉ bổ sung phân bổ còn thiếu và không kích hoạt lại bản ghi lịch sử. Giữ đủ hàng thì các bản ghi Đang giữ có hetHanLuc rỗng và đơn chuyển Sẵn sàng xuất kho; thiếu thì đơn ở lại Chờ xử lý ngoại lệ với lý do DA_TT_THIEU_HANG. A6: Tại bước 6 – Đơn đã bị hủy trước khi kết quả về: hệ thống vẫn ghi giao dịch Thành công gắn với đơn (tiền đã thực nhận), không khôi phục đơn, đưa đơn vào danh sách "Tiền chờ hoàn" và thông báo NV bán hàng. NV lập đề nghị hoàn theo UC21 (nguồn THU_SAU_HUY). |
| **Quy tắc nghiệp vụ** | BR08, BR13, BR15 |

#### UC11. Xem công nợ cá nhân

**Bảng 2.22. ***Đặc tả Use Case UC11 – Xem công nợ cá nhân*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC11 |
| **Tác nhân chính** | Khách hàng |
| **Mô tả** | Xem hạng, hạn mức, dư nợ và các khoản phải trả của mình. Kích hoạt khi khách mở "Công nợ". |
| **Điều kiện tiên quyết** | Khách đã đăng nhập. |
| **Điều kiện kết thúc** | Thành công: Hiển thị hạng, hạn mức, dư nợ, cam kết, hạn mức còn khả dụng, các khoản đến hạn, quá hạn và lịch sử thanh toán. Thất bại: Chỉ hiển thị dữ liệu của chính khách. |
| **Luồng sự kiện chính** | 1. Hệ thống xác định khách từ phiên đăng nhập. 2. Hệ thống lấy khoản phải thu, khoản thu, điều chỉnh trả hàng và đơn mua chịu chưa giao của khách. 3. Hệ thống hiển thị tổng quan (hạng, hạn mức, dư nợ, cam kết, hạn mức còn khả dụng) và danh sách khoản phải thu theo ngày đến hạn. 4. Khách xem lịch sử hoặc chọn "Trả nợ" cho một khoản (mở rộng sang UC08). |
| **Luồng sự kiện phụ** | A1: Tại bước 2 – Khách hạng Đồng chưa từng mua chịu: hiển thị "Không có khoản phải trả" và hạn mức 0. |
| **Quy tắc nghiệp vụ** | BR05, BR06, BR13, BR14 |

#### UC19. Ghi nhận thanh toán thủ công

**Bảng 2.23. ***Đặc tả Use Case UC19 – Ghi nhận thanh toán thủ công*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC19 |
| **Tác nhân chính** | Kế toán |
| **Mô tả** | Ghi khoản thu chuyển khoản hoặc tiền mặt vào đơn trả trước hoặc khoản phải thu. Kích hoạt khi Kế toán chọn "Ghi nhận thanh toán". |
| **Điều kiện tiên quyết** | Đã đăng nhập với quyền tài chính; có chứng từ chuyển khoản hoặc phiếu thu. |
| **Điều kiện kết thúc** | Thành công: Khoản thu được lưu một lần, gắn đúng đơn hoặc khoản phải thu, có chứng từ và người xác nhận. Thất bại: Không ghi khoản thu; số dư không đổi. |
| **Luồng sự kiện chính** | 1. Kế toán tìm đơn trả trước chưa thu đủ, khoản phải thu còn số dư, hoặc đơn đã hủy có khoản tiền thực nhận cần ghi vào Tiền chờ hoàn. 2. Kế toán nhập số tiền, phương thức, ngày thu, mã tham chiếu ngân hàng và đính kèm chứng từ. 3. Hệ thống kiểm tra mã tham chiếu, chứng từ và số tiền dương. Với đơn trả trước còn hiệu lực, số tiền không vượt số còn phải thu; với khoản phải thu, không vượt số dư. Đơn đã hủy được ghi số tiền thực nhận theo chứng từ và chuyển sang A4, không bị chặn bởi số còn phải thu của đơn. 4. Kế toán đối chiếu sao kê và chọn "Xác nhận". 5. Trong một giao dịch dữ liệu, hệ thống khóa đơn hoặc khoản phải thu, kiểm tra lại mã tham chiếu và số tiền rồi lưu GiaoDichThanhToan Thành công. Đơn đã hủy được xử lý ngay theo A4. Với đơn trả trước còn hiệu lực, còn thiếu thì ghi Thu một phần và giữ nguyên trạng thái xử lý; đã thu đủ thì ghi Đã thu đủ và chỉ chuyển Sẵn sàng xuất kho khi giữ đủ các SKU theo UC12 bước 4. Với khoản phải thu, giảm số dư và tất toán khi bằng 0. |
| **Luồng sự kiện phụ** | A1: Tại bước 3 – Khoản thu cùng mã tham chiếu đã được ghi nhận thành công (qua UC08 hoặc UC19): hiển thị giao dịch đã ghi, không ghi lại. A2: Tại bước 3 – Thiếu chứng từ hoặc số tiền không hợp lệ: yêu cầu sửa, chưa ghi nhận. A3: Tại bước 5 – Khách chuyển thiếu cho đơn trả trước: khoản thu vẫn được ghi, trạng thái thanh toán Thu một phần, hiển thị số còn phải thu. Khách chuyển bổ sung đến khi đủ. Hết hạn giữ hàng thì đơn vào ngoại lệ như mọi đơn chưa thu đủ (BR08) nhưng không bị tự hủy vì đã có tiền; chỉ khi đơn bị hủy, NV mới lập đề nghị hoàn số đã thu (UC21). A4: Tại bước 5 – Đơn đã bị hủy: ghi khoản thu thực nhận một lần, giữ nguyên Đã hủy và đưa vào Tiền chờ hoàn theo UC08 A6. Không giữ lại hàng, không bỏ hạn giữ và không chuyển Sẵn sàng xuất kho. NV lập đề nghị hoàn cho phần nghĩa vụ chưa được đề nghị theo UC21. |
| **Quy tắc nghiệp vụ** | BR13 |

#### UC20. Theo dõi công nợ khách hàng

**Bảng 2.24. ***Đặc tả Use Case UC20 – Theo dõi công nợ khách hàng*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC20 |
| **Tác nhân chính** | Kế toán |
| **Mô tả** | Theo dõi dư nợ, cam kết, nợ đến hạn và quá hạn theo khách hoặc kỳ. Kích hoạt khi Kế toán mở "Công nợ khách hàng". |
| **Điều kiện tiên quyết** | Đã đăng nhập với quyền tài chính. |
| **Điều kiện kết thúc** | Thành công: Hiển thị dư nợ, cam kết, hạn mức còn khả dụng, nợ đến hạn, nợ quá hạn và lịch sử của khách hoặc kỳ được chọn. Thất bại: Chỉ hiển thị, không thay đổi số dư. |
| **Luồng sự kiện chính** | 1. Kế toán chọn khách hàng, kỳ hoặc bộ lọc (sắp đến hạn, quá hạn). 2. Hệ thống lấy khoản phải thu, khoản thu, điều chỉnh trả hàng và đơn mua chịu chưa giao. 3. Hệ thống tính dư nợ, cam kết, hạn mức còn khả dụng = hạn mức − dư nợ − cam kết, số ngày quá hạn. 4. Kế toán xem chi tiết, xuất danh sách nhắc nợ hoặc mở UC19 để ghi khoản thu (mở rộng). |
| **Luồng sự kiện phụ** | A1: Tại bước 3 – Dữ liệu không khớp (tổng thu lớn hơn số phải thu): cảnh báo, không tự sửa số dư. |
| **Quy tắc nghiệp vụ** | BR05, BR06, BR13, BR14 |

#### UC21. Duyệt và thực hiện hoàn tiền

**Bảng 2.25. ***Đặc tả Use Case UC21 – Duyệt và thực hiện hoàn tiền*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC21 |
| **Tác nhân chính** | Kế toán (người duyệt và thực hiện hoàn); tác nhân phụ: Cổng thanh toán |
| **Mô tả** | Duyệt đề nghị hoàn tiền và thực hiện hoàn. Đề nghị do NV bán hàng lập khi xử lý hủy đơn, đơn ngoại lệ, giao thất bại hoặc trả, đổi hàng (UC12, UC13, UC14); hệ thống ghi nguoiLap là NV thực hiện thao tác đó. Người duyệt là Kế toán và phải khác người lập. Kích hoạt khi Kế toán mở danh sách đề nghị hoàn tiền. |
| **Điều kiện tiên quyết** | Có DeNghiHoanTien Chờ duyệt, đã có người lập (NV bán hàng) và nguồn phát sinh; người dùng đăng nhập có vai trò Kế toán. |
| **Điều kiện kết thúc** | Thành công: Mỗi giao dịch hoàn được ghi một lần; đề nghị chuyển Đã hoàn khi đủ số tiền; yêu cầu liên quan chỉ Hoàn tất khi mọi nghĩa vụ áp dụng đã xong. Trạng thái thanh toán của đơn là Đã hoàn tiền khi hoàn toàn bộ. Thất bại: Không chuyển tiền; đề nghị giữ trạng thái. |
| **Luồng sự kiện chính** | 1. Hệ thống hiển thị đề nghị: đơn, nguồn phát sinh, lý do, người lập, số tiền đề nghị, các giao dịch thu gốc và số đã hoàn trước đó. 2. Hệ thống khóa đơn, kiểm tra người duyệt có vai trò KE_TOAN và khác người lập. Tổng nghĩa vụ hoàn của đơn = tổng so_tien của các DeNghiHoanTien ở Chờ duyệt, Đã duyệt hoặc Đã hoàn, gồm đề nghị đang xét đúng một lần; tổng này không vượt tổng giao dịch THU Thành công của đơn (trực tiếp hoặc qua khoản phải thu). Không cộng thêm giao dịch HOAN vì chúng thực hiện các đề nghị đã tính. Với yêu cầu hủy, trả, đổi, tổng đề nghị còn hiệu lực và đã hoàn của yêu cầu không vượt nghĩa vụ hoàn đã chốt. Kế toán chọn Duyệt; hệ thống ghi người và thời điểm duyệt trong cùng giao dịch. 3. Hệ thống khóa đơn và đề nghị, phân bổ phần còn được hoàn vào các giao dịch THU gốc, mới nhất trước. Trước mỗi HOAN số tiền x, kiểm tra riêng: (a) tổng HOAN thuộc đề nghị đang thực hiện cộng x không vượt số tiền đề nghị; (b) tổng HOAN trỏ đến THU gốc đang phân bổ, qua mọi đề nghị, cộng x không vượt số tiền THU gốc đó. Cả hai tổng gồm Thành công, Khởi tạo, Chờ xác minh và Cần đối soát; không gồm Thất bại. Mỗi HOAN gắn đúng một đề nghị và một THU gốc; phần thu online được gửi yêu cầu hoàn tới cổng. 4. Nếu thu gốc là chuyển khoản hoặc tiền mặt: Kế toán chuyển tiền ngoài hệ thống rồi nhập mã tham chiếu và chứng từ. 5. Mỗi lần thực hiện hoặc thử lại tạo GiaoDichThanhToan loại HOAN mới cho phần còn được hoàn; các lần trước giữ làm lịch sử. Khi tổng HOAN Thành công của đề nghị bằng số đề nghị, chuyển Đã hoàn. Yêu cầu liên quan chỉ Hoàn tất khi toàn bộ nghĩa vụ hoàn và các việc khác đã xong; không kết thúc chỉ vì một giao dịch hoàn thành công. |
| **Luồng sự kiện phụ** | A1: Tại bước 2 – Người duyệt trùng người lập hoặc không có vai trò Kế toán: hệ thống chặn thao tác duyệt. Số tiền vượt mức được hoàn: hệ thống chặn, trả đề nghị về NV bán hàng (người lập) để xem lại. A2: Tại bước 3 – Cổng từ chối hoàn: giao dịch HOAN ghi Thất bại, đề nghị giữ Đã duyệt; Kế toán thử lại hoặc chuyển sang hoàn thủ công. A3: Tại bước 3 – Không nhận được kết quả (lỗi kết nối, quá thời gian): giao dịch HOAN chuyển Chờ xác minh; không được hoàn lại ngay. Tác vụ đối soát hỏi lại cổng theo mã giao dịch; chỉ khi cổng xác nhận chưa hoàn mới cho thử lại hoặc hoàn thủ công. A4: Kiểm soát ở bước 2 tính tổng nghĩa vụ theo đề nghị trên toàn đơn, mỗi đề nghị một lần. Khi tạo HOAN ở bước 3, kiểm tra thêm giới hạn của chính đề nghị và khoản THU gốc. Số tiền đề nghị đã duyệt không được sửa; lần thử lại chỉ thực hiện phần chưa hoàn, không phát sinh nghĩa vụ mới. A5: Tại bước 2 – Kế toán chỉ được từ chối đề nghị đang Chờ duyệt, chưa thực hiện hoàn; ghi lý do và giữ lịch sử Từ chối. NV có thể lập đề nghị mới trong phần nghĩa vụ chưa được bao phủ. Đề nghị Đã duyệt gặp lỗi thực hiện giữ nguyên Đã duyệt để đối soát hoặc thử lại, không đổi sang Từ chối. |
| **Quy tắc nghiệp vụ** | BR13, BR15, BR16 |

#### UC22. Quản lý chi phí

**Bảng 2.26. ***Đặc tả Use Case UC22 – Quản lý chi phí*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC22 |
| **Tác nhân chính** | Kế toán |
| **Mô tả** | Ghi nhận các khoản chi phí kinh doanh phục vụ báo cáo kết quả kinh doanh. Kích hoạt khi Kế toán chọn "Ghi chi phí". |
| **Điều kiện tiên quyết** | Đã đăng nhập với quyền tài chính. |
| **Điều kiện kết thúc** | Thành công: Khoản chi được lưu với loại, số tiền, ngày phát sinh, chứng từ và người ghi. Thất bại: Không thay đổi chi phí đã ghi. |
| **Luồng sự kiện chính** | 1. Kế toán chọn loại chi phí (vận hành, bán hàng, vận chuyển doanh nghiệp chịu, hao hụt, hàng hỏng, khác). 2. Kế toán nhập số tiền, ngày phát sinh, mô tả và đính kèm chứng từ. 3. Hệ thống kiểm tra số tiền lớn hơn 0 và ngày phát sinh không sau ngày hiện tại. 4. Hệ thống lưu ChiPhi; khoản chi xuất hiện trong UC23.4 của kỳ chứa ngày phát sinh. 5. Kế toán có thể sửa hoặc hủy khoản chi nhập tay; lịch sử thay đổi (người sửa, thời điểm, giá trị cũ) được ghi vào nhật ký thao tác chung của tầng ứng dụng, không lưu trong 31 bảng nghiệp vụ. |
| **Luồng sự kiện phụ** | A1: Tại bước 3 – Số tiền hoặc ngày không hợp lệ: báo lỗi, không lưu. Ghi chú: chi phí hao hụt (UC18) và hàng hỏng (UC17) do hệ thống tự ghi, Kế toán không sửa trực tiếp. Khóa sổ kế toán theo kỳ thuộc phần mềm kế toán, nằm ngoài phạm vi hệ thống. |
| **Quy tắc nghiệp vụ** | BR11, BR16 |

### 2.2.6. Module M6 – Hậu bán hàng

**Use Case:** UC10, UC14. **Tác nhân chính:** Khách hàng, NV bán hàng. **Phụ trách:** Nguyễn Hoàng Minh Trang.

Tiếp nhận và xét duyệt yêu cầu hủy, trả, đổi trong thời hạn quy định; chuyển phần nhận hàng cho M4 và phần hoàn tiền, giảm công nợ cho M5.

#### UC10. Gửi yêu cầu hủy, trả, đổi

**Bảng 2.27. ***Đặc tả Use Case UC10 – Gửi yêu cầu hủy, trả, đổi*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC10 |
| **Tác nhân chính** | Khách hàng |
| **Mô tả** | Gửi yêu cầu hủy đơn hoặc trả, đổi một phần hàng. Kích hoạt khi khách chọn "Yêu cầu hủy / trả / đổi" trên đơn. |
| **Điều kiện tiên quyết** | Khách đã đăng nhập; đang xem một đơn của mình (UC09). |
| **Điều kiện kết thúc** | Thành công: YeuCauHuyTra Chờ duyệt được lưu và báo cho NV bán hàng; chưa hoàn tiền hay nhập kho. Thất bại: Không tạo yêu cầu. |
| **Luồng sự kiện chính** | 1. Hệ thống chỉ hiện các loại hợp lệ theo trạng thái đơn: Hủy khi đơn chưa bàn giao vận chuyển; Trả, Đổi khi đơn Hoàn thành và còn trong 7 ngày kể từ ngày giao thành công. Hạn 7 ngày được xét tại thời điểm khách gửi yêu cầu hợp lệ, không xét lại lúc NV duyệt. 2. Khách chọn loại yêu cầu. 3. Với Hủy: khách nhập lý do; yêu cầu áp dụng cho toàn bộ đơn và không có dòng chi tiết. Với Trả, Đổi: khách chọn dòng, số lượng, lý do và ảnh bằng chứng (ít nhất một dòng; ảnh được tải lên kho lưu trữ tệp, yêu cầu lưu đường dẫn thư mục ảnh); với Đổi thì chọn biến thể mới cùng sản phẩm. Hàng đã nhận qua đổi hàng không được trả hay đổi tiếp. 4. Hệ thống kiểm tra trạng thái đơn và thời hạn yêu cầu. Với Trả, Đổi: số lượng yêu cầu phải lớn hơn 0 và không vượt quá số đã mua trừ tổng số lượng đã được xử lý trả hoặc đổi trước đó; không có yêu cầu khác đang xử lý cho cùng dòng. 5. Hệ thống lưu yêu cầu Chờ duyệt, thông báo NV bán hàng và hiển thị mã yêu cầu cho khách. |
| **Luồng sự kiện phụ** | A1: Tại bước 4 – Không đủ điều kiện: hiển thị lý do, không tạo yêu cầu. A2: Tại bước 5 – Gửi lặp: trả mã yêu cầu đã có. |
| **Quy tắc nghiệp vụ** | BR15, BR16 |

#### UC14. Xét duyệt yêu cầu hủy, trả, đổi

**Bảng 2.28. ***Đặc tả Use Case UC14 – Xét duyệt yêu cầu hủy, trả, đổi*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC14 |
| **Tác nhân chính** | Nhân viên bán hàng |
| **Mô tả** | Xét duyệt và điều phối xử lý yêu cầu hủy, trả, đổi. Kích hoạt khi NV mở yêu cầu trong danh sách Chờ duyệt. |
| **Điều kiện tiên quyết** | Có yêu cầu Chờ duyệt do khách gửi (UC10). |
| **Điều kiện kết thúc** | Thành công: Yêu cầu có kết quả; tồn kho, doanh thu, công nợ, hoàn tiền được điều chỉnh đúng phần đã phát sinh. Thất bại: Yêu cầu giữ nguyên trạng thái; tồn, doanh thu, công nợ không đổi. |
| **Luồng sự kiện chính** | 1. Hệ thống hiển thị yêu cầu, trạng thái đơn, các dòng và số lượng yêu cầu, hạn đổi trả còn lại. 2. NV kiểm tra điều kiện theo BR15 (hủy) hoặc BR16 (trả, đổi) và chọn "Duyệt". Hạn 7 ngày được xét theo thời điểm khách gửi yêu cầu (createdAt), nên yêu cầu gửi trong hạn vẫn hợp lệ dù NV duyệt sau ngày thứ 7. 3. Hủy đơn chưa xuất kho: trong một giao dịch, hệ thống giải phóng hàng giữ và cam kết mua chịu, chuyển đơn sang Đã hủy. Nếu đã thu tiền, xác định nghĩa vụ hoàn của yêu cầu và lập DeNghiHoanTien cho phần chưa được đề nghị theo UC21; yêu cầu chuyển Chờ hoàn tiền. Nếu chưa thu tiền và không còn nghĩa vụ khác, yêu cầu Hoàn tất. 4. Hủy đơn đã xuất nhưng chưa bàn giao vận chuyển: hệ thống tạo lệnh nhận hàng (phiếu nhập nháp HOAN_NHAP gắn phiếu xuất của đơn) cho kho (UC17). Khi toàn bộ số lượng trên phiếu xuất đã được kiểm nhận, phân loại và xử lý (phần đạt nhập tồn bán, phần hỏng ghi chi phí), hệ thống giải phóng cam kết, chuyển đơn sang Đã hủy; đơn đã thu tiền thì NV lập DeNghiHoanTien như bước 3. 5. Trả hàng: hệ thống tạo lệnh nhận hàng (UC17). Chỉ khi đã nhận đủ hoặc đóng phần thiếu theo A5, hệ thống khóa yêu cầu, kiểm tra chưa có bút toán TRA_HANG rồi chốt một lần trên số lượng chấp nhận lũy kế (Đạt + Lỗi SX). Trong cùng giao dịch, ghi TRA_HANG: hàng bán bị trả lại = Σ (số lượng chấp nhận × đơn giá × (1 − chiết khấu)); giá vốn đảo = −Σ (số lượng chấp nhận × giá vốn gốc). Đơn mua chịu giảm phải thu bằng min(giá trị trả, số dư trước điều chỉnh); nghĩa vụ hoàn bằng giá trị trả trừ phần giảm nợ. Đơn trả trước có nghĩa vụ hoàn bằng giá trị trả. Có tiền phải hoàn thì lập đề nghị theo UC21. Tồn phần Đạt và chi phí Lỗi SX đã ghi theo từng phiếu ở UC17, không ghi lại khi chốt. Thao tác chốt lặp trả kết quả đã lưu, không giảm nợ hay tạo nghĩa vụ lần hai. 6. Đổi hàng: khi duyệt, hệ thống giữ hàng thay thế (GiuHang gắn yêu cầu, không có hạn giữ). Kho nhận hàng cũ theo UC17; chỉ khi nhận đủ hoặc đóng phần thiếu theo A5 mới chốt lượng được đổi. Phần Không chấp nhận và phần thiếu đã đóng không được đổi, hàng thay thế tương ứng được giải phóng. Hệ thống khóa yêu cầu, kiểm tra chưa có DOI_HANG, lập phiếu xuất đổi cho lượng được chấp nhận theo giá vốn bình quân hiện tại và ghi DOI_HANG với giá vốn = Σ (giá vốn mới − giá vốn gốc hàng cũ). Sau đó lập vận đơn đổi, chuyển Đang giao hàng đổi. Tồn và chi phí hàng cũ đã ghi theo từng phiếu nhập, không ghi lại. Doanh thu không đổi vì cùng đơn giá; mỗi dòng chỉ đổi một lần, hàng thay thế không được trả hoặc đổi tiếp. 7. Hệ thống chỉ chuyển yêu cầu sang Hoàn tất khi: (a) hàng liên quan đã được kiểm nhận và xử lý đầy đủ; riêng hàng khách gửi trả hoặc gửi đổi được đóng phần thiếu theo A5, còn hủy sau xuất và thu hồi hàng đổi thất bại phải xử lý toàn bộ lượng đã xuất; (b) bút toán và điều chỉnh công nợ cần thiết đã ghi một lần; (c) tổng HOAN Thành công của các đề nghị thuộc yêu cầu bằng nghĩa vụ hoàn đã chốt; (d) với đổi hàng, đã giao đổi thành công hoặc thu hồi và xử lý xong theo A4. Đề nghị bị Từ chối không làm yêu cầu hoàn tất; yêu cầu còn nghĩa vụ hoàn tiếp tục Chờ hoàn tiền để lập đề nghị mới. Hệ thống lưu lịch sử và thông báo khách. |
| **Luồng sự kiện phụ** | A1: Tại bước 2 – Đơn đã bàn giao vận chuyển (với yêu cầu hủy), hàng không thuộc đơn hoặc không đúng điều kiện trả, đổi: NV chọn Từ chối, nhập lý do. Không từ chối vì lý do quá hạn đối với yêu cầu đã gửi trong hạn. A2: Tại bước 5 – Kho phân loại toàn bộ là không chấp nhận: yêu cầu Từ chối, hàng gửi trả lại khách; với đổi hàng, giải phóng toàn bộ hàng thay thế đã giữ. A3: Tại bước 6 – Biến thể mới không đủ tồn để giữ: NV đề nghị khách chuyển sang trả hàng; khách đồng ý thì giải phóng phần hàng thay thế đã giữ (nếu có) và xử lý như bước 5. NV chỉ duyệt một phần số lượng đổi thì phần còn lại của lượng giữ được giải phóng ngay. A4: Tại bước 6 – Giao hàng đổi thất bại: khách hẹn lại thì giao trên cùng vận đơn. Khách không nhận thì tạo lệnh HOAN_NHAP theo phiếu xuất đổi; yêu cầu giữ Đang giao hàng đổi trong lúc chờ thu hồi. Sau khi toàn bộ lượng đổi được kiểm nhận và xử lý, khóa yêu cầu và ghi TRA_HANG một lần: hàng trả lại bằng giá trị lượng đổi, giá vốn đảo bằng âm giá vốn trên phiếu xuất đổi. Đơn mua chịu giảm nợ tối đa bằng số dư trước điều chỉnh, phần vượt là nghĩa vụ hoàn; đơn trả trước hoàn toàn bộ giá trị lượng đổi. Còn nghĩa vụ hoàn thì lập đề nghị và chuyển Chờ hoàn tiền, không còn thì Hoàn tất. Giao đổi thành công không chạy nhánh nhập hoàn hoặc TRA_HANG này. A5: Tại bước 5 hoặc 6 – Kho mới nhận một phần hàng khách trả, đổi: cộng dồn kiểm nhận qua các phiếu nhập, giữ Chờ nhận hàng và chưa chốt điều chỉnh tài chính. Khách không gửi tiếp trong 7 ngày thì NV chọn Đóng phần thiếu; phần chưa nhận coi như không trả, không đổi và không được chấp nhận trong yêu cầu này nữa. Sau khi đóng, chốt một lần trên phần đã kiểm nhận được chấp nhận. Quy tắc đóng thiếu không áp dụng cho hủy sau xuất hoặc thu hồi vận đơn đổi thất bại. |
| **Quy tắc nghiệp vụ** | BR07, BR10, BR14, BR15, BR16 |

### 2.2.7. Module M7 – Báo cáo quản trị

**Use Case:** UC23, UC23.4, UC24. **Tác nhân chính:** Kế toán, Quản trị viên. **Phụ trách:** Nguyễn Hoàng Minh Trang.

Tổng hợp số liệu đã ghi nhận thành bốn báo cáo (doanh thu, công nợ, tồn kho, kết quả kinh doanh) và Dashboard; chỉ đọc dữ liệu, không ghi.

#### UC23. Lập báo cáo quản trị (UC23.1 doanh thu, UC23.2 công nợ, UC23.3 tồn kho)

**Bảng 2.29. ***Đặc tả Use Case UC23 – Lập báo cáo quản trị (UC23.1 doanh thu, UC23.2 công nợ, UC23.3 tồn kho)*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC23 |
| **Tác nhân chính** | Kế toán; Quản trị viên được xem |
| **Mô tả** | Lập ba báo cáo doanh thu, công nợ và tồn kho theo kỳ. Kích hoạt khi người dùng chọn một loại báo cáo. |
| **Điều kiện tiên quyết** | Đã đăng nhập với quyền báo cáo. |
| **Điều kiện kết thúc** | Thành công: Báo cáo hiển thị đúng kỳ, ghi thời điểm lập, xuất được file. Thất bại: Không thay đổi dữ liệu nguồn. |
| **Luồng sự kiện chính** | 1. Người dùng chọn loại báo cáo, kỳ hoặc ngày chốt và bộ lọc. 2. UC23.1 Doanh thu: tổng doanh thu, chiết khấu, hàng bán bị trả lại, doanh thu thuần theo ngày, tháng, hạng khách lấy từ ButToanGhiNhan. Theo sản phẩm hoặc danh mục: tổng hợp từ dòng của các đơn có bút toán BAN_HANG trong kỳ (doanh thu = số lượng × đơn giá, chiết khấu = doanh thu dòng × tỷ lệ chiết khấu của đơn), giá vốn từ ChiTietPhieuXuat của đơn, hàng trả từ ChiTietYeuCau của yêu cầu có bút toán TRA_HANG trong kỳ; không cộng tổng của cả đơn cho từng sản phẩm. 3. UC23.2 Công nợ tại ngày chốt D, tính riêng từng khoản phải thu: số dư(D) = số tiền gốc − Σ khoản thu Thành công có thời điểm ≤ D − Σ giam_cong_no của bút toán TRA_HANG có ngày ≤ D. giam_cong_no là phần thực trừ vào khoản đó (tối đa bằng số dư lúc trả), phần vượt đã chuyển thành tiền phải hoàn, nên số dư không âm. Ví dụ: nợ 10 triệu, thu 8 triệu, trả hàng 5 triệu → giam_cong_no 2 triệu, số dư 0, cần hoàn 3 triệu. Tuổi nợ tính theo ngày đến hạn so với D. 4. UC23.3 Tồn kho tại ngày chốt D: số lượng = tồn thực tế hiện tại − Σ số lượng các dòng phiếu nhập có ngay_xac_nhan sau D + Σ số lượng các dòng phiếu xuất có ngay_xac_nhan sau D; giá vốn đơn vị = gia_von_binh_quan_sau của dòng phiếu nhập (đã xác nhận) cuối cùng của SKU có ngay_xac_nhan ≤ D, không dùng giá vốn hiện tại. Ngày chốt là hôm nay thì hiển thị thêm tồn đã giữ và tồn khả dụng. 5. Hệ thống hiển thị bảng, biểu đồ và tổng cộng. 6. Người dùng xuất file Excel hoặc PDF nếu cần. |
| **Luồng sự kiện phụ** | A1: Tại bước 2–4 – Không có dữ liệu: hiển thị số 0 cho kỳ chọn. A2: Tại bước 3 – Tổng công nợ theo khách không khớp tổng khoản phải thu: đánh dấu báo cáo cần đối soát. |
| **Quy tắc nghiệp vụ** | BR07, BR10, BR13, BR14 |

#### UC23.4. Báo cáo kết quả kinh doanh

**Bảng 2.30. ***Đặc tả Use Case UC23.4 – Báo cáo kết quả kinh doanh*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC23.4 |
| **Tác nhân chính** | Kế toán; Quản trị viên được xem |
| **Mô tả** | Lập báo cáo doanh thu thuần, lợi nhuận gộp và kết quả kinh doanh của toàn doanh nghiệp trong kỳ. Kích hoạt khi người dùng chọn "Báo cáo kết quả kinh doanh". |
| **Điều kiện tiên quyết** | Đã đăng nhập với quyền báo cáo. |
| **Điều kiện kết thúc** | Thành công: Báo cáo dùng đúng mốc ghi nhận BR14 và giá vốn đã lưu, có thời điểm lập. Thất bại: Không thay đổi dữ liệu nguồn. |
| **Luồng sự kiện chính** | 1. Người dùng chọn kỳ (tháng, quý, năm). Bộ lọc theo danh mục hoặc khách hàng chỉ áp dụng cho phần doanh thu thuần và lợi nhuận gộp. 2. Hệ thống tổng hợp từ ButToanGhiNhan trong kỳ: doanh thu bán hàng, chiết khấu, hàng bán bị trả lại, giá vốn hàng bán. 3. Hệ thống tổng hợp ChiPhi đã ghi trong kỳ, gồm chi phí hao hụt và hàng hỏng. 4. Hệ thống tính: Doanh thu thuần = Doanh thu bán hàng − Chiết khấu − Hàng bán bị trả lại; Lợi nhuận gộp = Doanh thu thuần − Giá vốn hàng bán; Kết quả kinh doanh = Lợi nhuận gộp − Chi phí kinh doanh, chỉ tính cho toàn doanh nghiệp vì chi phí không phân bổ theo khách hay danh mục; hiển thị kèm so sánh kỳ trước. 5. Người dùng xuất file nếu cần. |
| **Luồng sự kiện phụ** | A1: Tại bước 2 – Kỳ không có phát sinh: hiển thị các chỉ tiêu bằng 0. A2: Tại bước 2 – Có đơn Hoàn thành thiếu phiếu xuất: đánh dấu báo cáo chưa đầy đủ, liệt kê đơn lỗi. A3: Tại bước 1 – Người dùng chọn lọc theo khách hoặc danh mục: báo cáo chỉ hiển thị đến lợi nhuận gộp, dòng Chi phí và Kết quả kinh doanh để trống kèm ghi chú "chỉ tính cho toàn doanh nghiệp". |
| **Quy tắc nghiệp vụ** | BR10, BR11, BR14, BR16 |

#### UC24. Xem Dashboard

**Bảng 2.31. ***Đặc tả Use Case UC24 – Xem Dashboard*

| **Mục** | **Nội dung chi tiết** |
| --- | --- |
| **Mã Use Case** | UC24 |
| **Tác nhân chính** | Kế toán, Quản trị viên |
| **Mô tả** | Xem nhanh các chỉ số quản trị chính. Kích hoạt khi người dùng mở Dashboard. |
| **Điều kiện tiên quyết** | Đã đăng nhập với quyền báo cáo. |
| **Điều kiện kết thúc** | Thành công: Các chỉ số khớp với báo cáo UC23 cùng kỳ, có ghi thời điểm dữ liệu. Thất bại: Hiển thị lần tổng hợp gần nhất. |
| **Luồng sự kiện chính** | 1. Người dùng chọn kỳ (mặc định tháng hiện tại). 2. Hệ thống lấy các chỉ số: doanh thu thuần, lợi nhuận gộp, kết quả kinh doanh, tổng dư nợ, nợ quá hạn, giá trị tồn, số đơn theo trạng thái, top sản phẩm. 3. Hệ thống hiển thị thẻ chỉ số và biểu đồ kèm thời điểm dữ liệu. 4. Người dùng chọn một chỉ số để mở báo cáo chi tiết tương ứng (UC23). |
| **Luồng sự kiện phụ** | A1: Tại bước 2 – Dữ liệu tổng hợp đang được tính lại: hiển thị số liệu lần trước kèm ghi chú. |
| **Quy tắc nghiệp vụ** | BR14 |

# CHƯƠNG 3. BIỂU ĐỒ HÀNH VI THEO MODULE CHỨC NĂNG

Chương 3 hiện thực hóa các Use Case ưu tiên cao bằng bốn loại biểu đồ hành vi (hoạt động, tuần tự, giao tiếp, trạng thái), trình bày theo từng module chức năng ở mục 1.6. Mỗi biểu đồ được xây dựng từ bảng đặc tả cùng mã ở Chương 2 và dùng đúng tên lớp của Chương 4. Module M2 chỉ gồm các chức năng cập nhật dữ liệu nền (thêm, sửa, ngừng bán), luồng đã thể hiện đủ trong bảng đặc tả nên không vẽ thêm biểu đồ hành vi.

## 3.1. Nguyên tắc xây dựng biểu đồ

Các đối tượng tham gia được phân loại theo mô hình Biên – Điều khiển – Thực thể:

- **Tác nhân (Actor):** người dùng hoặc hệ thống bên ngoài khởi phát Use Case, ví dụ Khách hàng, NV kho, Cổng thanh toán.

- **Lớp biên (Boundary):** màn hình hoặc adapter tiếp nhận thao tác, đặt tên theo mẫu Form + chức năng, ví dụ FormDatHang.

- **Lớp điều khiển (Control):** đối tượng điều phối nghiệp vụ, đặt tên theo mẫu chức năng + Ctrl, ví dụ DatHangCtrl.

- **Lớp thực thể (Entity):** đối tượng lưu dữ liệu nghiệp vụ, dùng đúng tên lớp ở Chương 4, ví dụ DonHang, TonKho.

Thông điệp được đánh số theo thời gian; thông điệp trả về vẽ nét đứt. Các nhánh loại trừ nhau dùng đoạn alt, bước có thể xảy ra hoặc không dùng opt, nhóm thông điệp lặp dùng loop, và các bước bắt buộc nằm trong một giao dịch dữ liệu dùng critical. Biểu đồ giao tiếp dùng cùng số thứ tự với biểu đồ tuần tự của cùng ca.

**Bảng 3.1. ***Lớp biên và lớp điều khiển theo Use Case*

| **Loại** | **Lớp** | **Phục vụ Use Case (module)** |
| --- | --- | --- |
| **Biên** | FormDangNhap | UC02 (M1) |
| **Biên** | FormGioHang, FormDatHang | UC06, UC07 (M3) |
| **Biên** | FormThanhToan | UC08 (M5) |
| **Biên** | FormDonNgoaiLe | UC12 (M3) |
| **Biên** | FormGiaoHang | UC13 (M4) |
| **Biên** | FormXetDuyetYeuCau | UC14 (M6) |
| **Biên** | FormNhapKho, FormXuatKho, FormNhanHangTra | UC15, UC16, UC17 (M4) |
| **Biên** | FormGhiThu, FormCongNo | UC19, UC20 (M5) |
| **Biên** | FormBaoCao; Report UI (biểu đồ UC23.4) | UC23, UC24 (M7) |
| **Biên hệ thống ngoài** | CongThanhToanAdapter, VanChuyenAdapter | UC08, UC21, UC13 |
| **Điều khiển** | XacThucCtrl | UC02, UC03 |
| **Điều khiển** | DatHangCtrl | UC07, UC12 |
| **Điều khiển** | ThanhToanCtrl | UC08, UC19, UC21 |
| **Điều khiển** | KhoCtrl | UC15, UC16, UC17, UC18 |
| **Điều khiển** | GiaoHangCtrl | UC13 |
| **Điều khiển** | HauBanHangCtrl | UC14 (M6) |
| **Điều khiển** | BaoCaoCtrl; Backend API, Reporting Management, Data Access (biểu đồ UC23.4) | UC23, UC24 (M7) |
| **Điều khiển** | TacVuDinhKy | Hết hạn giữ hàng (BR08), xét hạng (BR04), đối soát cổng, chuyển nợ quá hạn |

## 3.2. Module M1 – Tài khoản và người dùng

Module tài khoản có một ca ưu tiên cao là Đăng nhập, vì chứa quy tắc khóa tài khoản sau nhiều lần sai.

### 3.2.1. Biểu đồ tuần tự UC02 – Đăng nhập

![Hình 3.1. Biểu đồ tuần tự UC02 – Đăng nhập](bieu-do/hinh-3-01-bieu-do-tuan-tu-uc02-dang-nhap.png)

**Hình 3.1. ***Biểu đồ tuần tự UC02 – Đăng nhập*

Nhánh khóa tài khoản và sai mật khẩu nằm trong khung alt; sai 5 lần liên tiếp thì khóa tạm 15 phút.

## 3.3. Module M3 – Bán hàng

Module bán hàng là trọng tâm của hệ thống. Ca Đặt hàng sỉ được mô hình đủ bốn góc nhìn; vòng đời đơn hàng và phiếu giữ hàng được mô tả bằng biểu đồ trạng thái.

### 3.3.1. Biểu đồ hoạt động UC07 – Đặt hàng sỉ

![Hình 3.2. Biểu đồ hoạt động UC07 – Đặt hàng sỉ](bieu-do/hinh-3-02-bieu-do-hoat-dong-uc07-dat-hang-si.png)

**Hình 3.2. ***Biểu đồ hoạt động UC07 – Đặt hàng sỉ*

Phần khóa tồn, kiểm tra và tạo đơn nằm trong một giao dịch dữ liệu; thiếu bất kỳ SKU nào thì không tạo đơn.

### 3.3.2. Biểu đồ tuần tự UC07 – Đặt hàng sỉ

![Hình 3.3. Biểu đồ tuần tự UC07 – Đặt hàng sỉ](bieu-do/hinh-3-03-bieu-do-tuan-tu-uc07-dat-hang-si.png)

**Hình 3.3. ***Biểu đồ tuần tự UC07 – Đặt hàng sỉ*

Khung critical bao bước 24–40 là một giao dịch dữ liệu. Đơn mua chịu khóa hồ sơ tín dụng của khách (bước 24) trước khi kiểm tra hạn mức, nên hai đơn đặt đồng thời được xử lý lần lượt. Vượt hạn mức hoặc thiếu tồn thì DatHangCtrl hoàn tác (27, 31) và không tạo đơn; đủ điều kiện thì tạo đơn, chi tiết, lịch sử trạng thái và giữ hàng cho từng SKU (33–35) rồi commit (38).

### 3.3.3. Biểu đồ giao tiếp UC07 – Đặt hàng sỉ

![Hình 3.4. Biểu đồ giao tiếp UC07 – Đặt hàng sỉ](bieu-do/hinh-3-04-bieu-do-giao-tiep-uc07-dat-hang-si.png)

**Hình 3.4. ***Biểu đồ giao tiếp UC07 – Đặt hàng sỉ*

Cùng 10 đối tượng và số thứ tự 1–45 với biểu đồ tuần tự UC07; DatHangCtrl là đầu mối duy nhất liên kết với các lớp thực thể.

### 3.3.4. Biểu đồ trạng thái đối tượng DonHang

![Hình 3.5. Biểu đồ trạng thái đối tượng DonHang](bieu-do/hinh-3-05-bieu-do-trang-thai-doi-tuong-donhang.png)

**Hình 3.5. ***Biểu đồ trạng thái đối tượng DonHang*

Không có trạng thái "xuất một phần" hay "giao một phần"; từ Đang giao trở đi đơn không còn hủy trực tiếp (BR15). Trả hàng sau khi Hoàn thành được theo dõi trên YeuCauHuyTra, không đổi trạng thái đơn.

### 3.3.5. Biểu đồ trạng thái đối tượng GiuHang

![Hình 3.6. Biểu đồ trạng thái đối tượng GiuHang](bieu-do/hinh-3-06-bieu-do-trang-thai-doi-tuong-giuhang.png)

**Hình 3.6. ***Biểu đồ trạng thái đối tượng GiuHang*

Khi đơn trả trước được thanh toán đủ, hạn giữ bị bỏ nên hàng được giữ đến khi xuất hoặc hủy (BR08). Mỗi chuyển trạng thái đi kèm hành động cập nhật tồn đã giữ, bảo đảm tồn khả dụng không âm (BR07).

## 3.4. Module M4 – Kho và giao hàng

Module kho và giao hàng gồm hai luồng hàng vào (nhập thành phẩm) và hàng ra (xuất nguyên đơn, giao hàng và ghi nhận khi giao thành công).

### 3.4.1. Biểu đồ hoạt động UC15 – Nhập kho thành phẩm

![Hình 3.7. Biểu đồ hoạt động UC15 – Nhập kho thành phẩm](bieu-do/hinh-3-07-bieu-do-hoat-dong-uc15-nhap-kho-thanh-pham.png)

**Hình 3.7. ***Biểu đồ hoạt động UC15 – Nhập kho thành phẩm*

Vòng lặp cho phép nhập nhiều SKU trên cùng phiếu; giá vốn bình quân chỉ tính lại khi xác nhận.

### 3.4.2. Biểu đồ hoạt động UC16 – Xuất kho theo đơn

![Hình 3.8. Biểu đồ hoạt động UC16 – Xuất kho theo đơn](bieu-do/hinh-3-08-bieu-do-hoat-dong-uc16-xuat-kho-theo-don.png)

**Hình 3.8. ***Biểu đồ hoạt động UC16 – Xuất kho theo đơn*

Thiếu hoặc lệch SKU thì không xuất SKU nào và đơn chuyển Chờ xử lý ngoại lệ (BR09).

### 3.4.3. Biểu đồ tuần tự UC16 – Xuất kho theo đơn

![Hình 3.9. Biểu đồ tuần tự UC16 – Xuất kho theo đơn](bieu-do/hinh-3-09-bieu-do-tuan-tu-uc16-xuat-kho-theo-don.png)

**Hình 3.9. ***Biểu đồ tuần tự UC16 – Xuất kho theo đơn*

Phiếu xuất được tạo trước, sau đó lặp theo từng SKU để giảm tồn và ghi giá vốn đơn vị. Các thông điệp kiểm tra và cập nhật GiuHang chỉ áp dụng cho bản ghi DANG_GIU hiện hành, đủ số lượng theo từng SKU; bản ghi lịch sử giữ nguyên. Thông điệp capNhat(DA_XUAT) biểu diễn thao tác xacNhanXuat() của lớp GiuHang.

### 3.4.4. Biểu đồ tuần tự UC13 – Quản lý giao hàng và ghi nhận khi giao thành công

![Hình 3.10. Biểu đồ tuần tự UC13 – Quản lý giao hàng và ghi nhận khi giao thành công](bieu-do/hinh-3-10-bieu-do-tuan-tu-uc13-quan-ly-giao-hang-va-ghi-nhan-khi-giao-thanh-cong.png)

**Hình 3.10. ***Biểu đồ tuần tự UC13 – Quản lý giao hàng và ghi nhận khi giao thành công*

Các bước 16–19 nằm trong một giao dịch; cam kết mua chịu tự giảm vì đơn đã Hoàn thành.

## 3.5. Module M5 – Tài chính và công nợ

Module tài chính có hai cách thu tiền (trực tuyến và thủ công) cùng hai đối tượng có vòng đời riêng là giao dịch thanh toán và khoản phải thu.

### 3.5.1. Biểu đồ hoạt động UC08 – Thanh toán trực tuyến

![Hình 3.11. Biểu đồ hoạt động UC08 – Thanh toán trực tuyến](bieu-do/hinh-3-11-bieu-do-hoat-dong-uc08-thanh-toan-truc-tuyen.png)

**Hình 3.11. ***Biểu đồ hoạt động UC08 – Thanh toán trực tuyến*

Kết quả cổng được xác minh trước khi ghi; mã giao dịch đã ghi thì bỏ qua để chống ghi trùng.

### 3.5.2. Biểu đồ tuần tự UC08 – Thanh toán trực tuyến

![Hình 3.12. Biểu đồ tuần tự UC08 – Thanh toán trực tuyến](bieu-do/hinh-3-12-bieu-do-tuan-tu-uc08-thanh-toan-truc-tuyen.png)

**Hình 3.12. ***Biểu đồ tuần tự UC08 – Thanh toán trực tuyến*

Ngay từ đầu, luồng tách nhánh thanh toán đơn trả trước và nhánh trả nợ. Bốn nhánh kết quả của cổng loại trừ nhau; mọi cập nhật giao dịch, trạng thái đơn, giữ hàng (bỏ hạn giữ theo BR08) và giảm công nợ đều nằm trong nhánh thành công, trong một giao dịch dữ liệu. Trong các Hình 3.12–3.13, thông điệp giuLai(hetHanLuc = null) biểu diễn việc tạo bản ghi GiuHang mới theo UC12 bước 4; không kích hoạt lại bản ghi lịch sử. Hình 3.14 dùng khung ref để dẫn chiếu cùng cơ chế giữ hàng ở UC12.

### 3.5.3. Biểu đồ giao tiếp UC08 – Thanh toán trực tuyến

![Hình 3.13. Biểu đồ giao tiếp UC08 – Thanh toán trực tuyến](bieu-do/hinh-3-13-bieu-do-giao-tiep-uc08-thanh-toan-truc-tuyen.png)

**Hình 3.13. ***Biểu đồ giao tiếp UC08 – Thanh toán trực tuyến*

Cùng đối tượng và số thứ tự 1–40 với biểu đồ tuần tự UC08; Cổng thanh toán chỉ giao tiếp qua CongThanhToanAdapter.

### 3.5.4. Biểu đồ tuần tự UC19 – Ghi nhận thanh toán thủ công

![Hình 3.14. Biểu đồ tuần tự UC19 – Ghi nhận thanh toán thủ công (a: tiếp nhận khoản thu)](bieu-do/hinh-3-14-a-bieu-do-tuan-tu-uc19-ghi-nhan-thanh-toan-thu-cong-a-tiep-nhan-khoan-th.png)

**Hình 3.14. Biểu đồ tuần tự UC19 – Ghi nhận thanh toán thủ công (a: tiếp nhận khoản thu)**

![Hình 3.14. Biểu đồ tuần tự UC19 – Ghi nhận thanh toán thủ công (b: xử lý giao dịch)](bieu-do/hinh-3-14-b-bieu-do-tuan-tu-uc19-ghi-nhan-thanh-toan-thu-cong-b-xu-ly-giao-dich.png)

**Hình 3.14. Biểu đồ tuần tự UC19 – Ghi nhận thanh toán thủ công (b: xử lý giao dịch)**

Hình gồm phần tiếp nhận khoản thu và phần xử lý trong giao dịch dữ liệu. Mã tham chiếu được kiểm tra lại khi khóa dữ liệu. Nhánh đơn Đã hủy ghi tiền chờ hoàn và giữ nguyên trạng thái hủy; chỉ đơn còn hiệu lực mới được kiểm tra thu đủ, giữ đủ theo UC12 và mở điều kiện xuất kho. Nhánh khoản phải thu giảm số dư; số dư bằng 0 thì tất toán.

### 3.5.5. Biểu đồ trạng thái đối tượng GiaoDichThanhToan

![Hình 3.15. Biểu đồ trạng thái đối tượng GiaoDichThanhToan](bieu-do/hinh-3-15-bieu-do-trang-thai-doi-tuong-giaodichthanhtoan.png)

**Hình 3.15. ***Biểu đồ trạng thái đối tượng GiaoDichThanhToan*

Chỉ trạng thái Thành công làm thay đổi đơn hoặc khoản phải thu; Cần đối soát chờ Kế toán quyết định.

### 3.5.6. Biểu đồ trạng thái đối tượng KhoanPhaiThu

![Hình 3.16. Biểu đồ trạng thái đối tượng KhoanPhaiThu](bieu-do/hinh-3-16-bieu-do-trang-thai-doi-tuong-khoanphaithu.png)

**Hình 3.16. ***Biểu đồ trạng thái đối tượng KhoanPhaiThu*

Khoản phải thu có thể được trả nhiều lần hoặc giảm do trả hàng ở cả trạng thái chưa đến hạn và quá hạn (BR13, BR16); phần trả hàng vượt số dư không làm số dư âm mà chuyển thành tiền phải hoàn.

## 3.6. Module M6 – Hậu bán hàng

Module hậu bán hàng được mô hình bằng ca trả hàng sau khi giao, nơi M6 phối hợp với M4 (nhận và phân loại hàng) và M5 (giảm công nợ hoặc hoàn tiền).

### 3.6.1. Biểu đồ hoạt động UC14 và UC17 – Trả hàng sau khi giao thành công

![Hình 3.17. Biểu đồ hoạt động UC14 và UC17 – Trả hàng sau khi giao thành công](bieu-do/hinh-3-17-bieu-do-hoat-dong-uc14-va-uc17-tra-hang-sau-khi-giao-thanh-cong.png)

**Hình 3.17. ***Biểu đồ hoạt động UC14 và UC17 – Trả hàng sau khi giao thành công*

Bước phân loại tách ba luồng song song bằng thanh fork và hợp lại bằng thanh join. Hoạt động tổng hợp này mô tả lần xử lý đã nhận đủ hoặc đã đóng phần thiếu; các đợt nhận chưa đủ được lặp theo UC17 và Hình 3.18, chưa chạy bước tính giá trị trả hoặc giảm công nợ.

### 3.6.2. Biểu đồ tuần tự UC14 và UC17 – Trả hàng

![Hình 3.18. Biểu đồ tuần tự UC14 và UC17 – Trả hàng (a: nhận từng đợt)](bieu-do/hinh-3-18-a-bieu-do-tuan-tu-uc14-va-uc17-tra-hang-a-nhan-tung-dot.png)

**Hình 3.18. Biểu đồ tuần tự UC14 và UC17 – Trả hàng (a: nhận từng đợt)**

![Hình 3.18. Biểu đồ tuần tự UC14 và UC17 – Trả hàng (b: chốt tài chính)](bieu-do/hinh-3-18-b-bieu-do-tuan-tu-uc14-va-uc17-tra-hang-b-chot-tai-chinh.png)

**Hình 3.18. Biểu đồ tuần tự UC14 và UC17 – Trả hàng (b: chốt tài chính)**

Phần nhận hàng được lặp theo từng đợt: xác nhận phiếu một lần, cập nhật tồn và chi phí HANG_HONG của phiếu. Phần chốt chỉ chạy khi nhận đủ hoặc đóng phần thiếu; khóa yêu cầu và kiểm tra bút toán để chống chốt lặp. Số giảm nợ lấy từ số dư trước điều chỉnh; phần còn lại là nghĩa vụ hoàn. Một nghĩa vụ có thể được thực hiện bằng nhiều giao dịch theo UC21, nhưng không được ghi nhận nghĩa vụ lần hai.

### 3.6.3. Biểu đồ trạng thái đối tượng YeuCauHuyTra

![Hình 3.19. Biểu đồ trạng thái đối tượng YeuCauHuyTra](bieu-do/hinh-3-19-bieu-do-trang-thai-doi-tuong-yeucauhuytra.png)

**Hình 3.19. Biểu đồ trạng thái đối tượng YeuCauHuyTra**

Giao hàng đổi thành công và giao thất bại là các đường riêng. Khi giao thất bại mà khách không nhận, yêu cầu giữ Đang giao hàng đổi đến khi thu hồi, kiểm nhận và xử lý xong; chỉ nhánh này mới ghi TRA_HANG cho hàng đổi. Nhận hàng nhiều đợt chưa làm chốt tài chính; điều kiện nhận đủ hoặc đóng phần thiếu được xét trước khi chốt. Yêu cầu chỉ Hoàn tất khi mọi nghĩa vụ áp dụng đã xong.

## 3.7. Module M7 – Báo cáo quản trị

Module báo cáo được minh họa bằng báo cáo kết quả kinh doanh, báo cáo phức tạp nhất vì tổng hợp từ nhiều module.

### 3.7.1. Biểu đồ hoạt động UC23.4 – Lập báo cáo kết quả kinh doanh

![Hình 3.20. Biểu đồ hoạt động UC23.4 – Lập báo cáo kết quả kinh doanh](bieu-do/hinh-3-20-bieu-do-hoat-dong-uc23-4-lap-bao-cao-ket-qua-kinh-doanh.png)

**Hình 3.20. ***Biểu đồ hoạt động UC23.4 – Lập báo cáo kết quả kinh doanh*

Báo cáo chỉ dùng bút toán ghi nhận và chi phí đã ghi, nên đơn chưa giao không tạo doanh thu.

### 3.7.2. Biểu đồ tuần tự UC23.4 – Báo cáo kết quả kinh doanh

![Hình 3.21. Biểu đồ tuần tự UC23.4 – Báo cáo kết quả kinh doanh](bieu-do/hinh-3-21-bieu-do-tuan-tu-uc23-4-bao-cao-ket-qua-kinh-doanh.png)

**Hình 3.21. ***Biểu đồ tuần tự UC23.4 – Báo cáo kết quả kinh doanh*

Yêu cầu đi qua Report UI, Backend API, Reporting Management và Data Access tới cơ sở dữ liệu; dữ liệu được kiểm tra trước khi tính doanh thu và lợi nhuận. Khung alt tách hai nhánh dữ liệu hợp lệ và không hợp lệ, khung opt cho phép xuất file báo cáo.

## 3.8. Đối chiếu biểu đồ với đặc tả Use Case

Bảng dưới đối chiếu các bước của đặc tả UC07 với thông điệp trên biểu đồ tuần tự để kiểm tra không thiếu bước và không phát sinh bước ngoài đặc tả.

**Bảng 3.2. ***Đối chiếu đặc tả UC07 với biểu đồ tuần tự*

| **Bước đặc tả** | **Thông điệp trên biểu đồ** | **Ghi chú** |
| --- | --- | --- |
| 1–2. Hiển thị form, nhập thông tin, lập đơn nháp | 1–8 | Ẩn "Mua chịu" khi hạn mức bằng 0 |
| 3. Gộp dòng, kiểm tra MOQ, lấy giá bậc | 9–14 (loop); A1: 15–16 | Lỗi MOQ quay về giỏ |
| 4–5. Tính tiền, xác nhận | 17–23 | Chiết khấu theo hạng |
| 6. Khóa hồ sơ tín dụng, kiểm tra hạn mức (mua chịu) | 24–26 (critical, alt); A2: 27–28, 41–43 | Đơn trả trước bỏ qua; vượt hạn mức thì đề nghị chuyển trả trước |
| 7. Khóa tồn từng SKU, kiểm tra tồn khả dụng | 29–30 (loop); A3: 31–32, 44 | Thiếu tồn thì hoàn tác |
| 8. Tạo đơn, chi tiết, lịch sử, giữ hàng | 33, 33a, 33b, 34–35 (loop) | Cùng một giao dịch |
| 9. Chuyển trạng thái theo hình thức TT | 36–37 (alt) | Chờ thanh toán hoặc Sẵn sàng xuất kho |
| 10. Commit, xóa giỏ, hiển thị mã đơn | 38–40, 45 | Đơn trả trước có nút "Thanh toán ngay" |

# CHƯƠNG 4. BIỂU ĐỒ LỚP VÀ KIẾN TRÚC HỆ THỐNG

Ký pháp và cách xác định lớp theo [1], [3], [4]. Chương 4 xác định 31 lớp thực thể, quan hệ, bội số, kiểu liệt kê và quy tắc xuyên suốt; sau đó trình bày kiến trúc ba tầng, biểu đồ thành phần và biểu đồ triển khai.

## 4.1. Phạm vi và nguyên tắc mô hình hóa

Danh từ được trích từ các kịch bản ở Chương 2: khách hàng, cửa hàng, nhân viên, tài khoản, hạng, chiết khấu, hạn mức, sản phẩm, danh mục, biến thể, SKU, MOQ, bậc giá, giỏ hàng, đơn, chi tiết đơn, tồn, giữ hàng, phiếu nhập, phiếu xuất, phiếu kiểm kê, vận đơn, giao dịch, khoản phải thu, yêu cầu hủy, trả, đổi, hoàn tiền, doanh thu, chi phí, báo cáo. Các danh từ được loại bỏ theo giáo trình:

- Ranh giới hệ thống: hệ thống, website.

- Thuộc tính của lớp khác: mật khẩu, vai trò (NguoiDung); màu, kích thước, SKU (BienThe); MOQ (SanPham); đơn giá, phí vận chuyển, thông tin nhận hàng (DonHang); ngưỡng, chiết khấu, hạn mức (ChinhSachHang); số dư, ngày đến hạn (KhoanPhaiThu); mã giao dịch, chứng từ (GiaoDichThanhToan).

- Giá trị suy diễn, không lưu riêng: tồn khả dụng, cam kết mua chịu, hạn mức còn khả dụng, doanh thu thuần, lợi nhuận, chênh lệch kiểm kê.

- Kết quả tổng hợp, không phải thực thể: báo cáo, Dashboard.

**Bảng 4.1. ***Lớp thực thể do từng module sở hữu*

| **Mã** | **Module** | **Lớp thực thể sở hữu** | **Số lớp** |
| --- | --- | --- | --- |
| M1 | Tài khoản và người dùng | NguoiDung, KhachHang, NhanVien, LichSuHang | 4 |
| M2 | Hàng hóa và chính sách bán | DanhMuc, SanPham, BienThe, BacGiaSi, HangKhachHang, ChinhSachHang | 6 |
| M3 | Bán hàng | GioHang, DongGioHang, DonHang, ChiTietDonHang, GiuHang, LichSuTrangThaiDon | 6 |
| M4 | Kho và giao hàng | TonKho, PhieuNhap, ChiTietPhieuNhap, PhieuXuat, ChiTietPhieuXuat, PhieuKiemKe, ChiTietKiemKe, VanDon | 8 |
| M5 | Tài chính và công nợ | GiaoDichThanhToan, KhoanPhaiThu, ButToanGhiNhan, ChiPhi | 4 |
| M6 | Hậu bán hàng | YeuCauHuyTra, ChiTietYeuCau, DeNghiHoanTien | 3 |
| M7 | Báo cáo quản trị | Không sở hữu lớp riêng; chỉ đọc ButToanGhiNhan, ChiPhi, KhoanPhaiThu, TonKho | 0 |
|  | Tổng |  | 31 |

Module sở hữu một lớp là module duy nhất được tạo và thay đổi trạng thái của lớp đó; các module khác chỉ đọc hoặc gọi phương thức qua lớp điều khiển của module sở hữu. Để vẽ biểu đồ, các lớp được gom thành hai cụm như bảng dưới.

**Bảng 4.2. ***Thống kê các lớp thực thể theo cụm biểu đồ*

| **Cụm** | **Lớp** | **Số lớp** |
| --- | --- | --- |
| **Người dùng** | NguoiDung, KhachHang, NhanVien, HangKhachHang, ChinhSachHang, LichSuHang | 6 |
| **Sản phẩm** | DanhMuc, SanPham, BienThe, BacGiaSi, TonKho | 5 |
| **Đơn hàng** | GioHang, DongGioHang, DonHang, ChiTietDonHang, GiuHang, LichSuTrangThaiDon | 6 |
| **Kho** | PhieuNhap, ChiTietPhieuNhap, PhieuXuat, ChiTietPhieuXuat, PhieuKiemKe, ChiTietKiemKe | 6 |
| **Giao hàng** | VanDon | 1 |
| **Tài chính** | GiaoDichThanhToan, KhoanPhaiThu, ButToanGhiNhan, ChiPhi | 4 |
| **Hậu bán hàng** | YeuCauHuyTra, ChiTietYeuCau, DeNghiHoanTien | 3 |
| **Tổng** |  | 31 |

## 4.2. Các quyết định hợp nhất và chuẩn hóa

**Bảng 4.3. ***Các quyết định hợp nhất mô hình lớp*

| **Quyết định** | **Lý do** |
| --- | --- |
| **Cửa hàng và khách hàng là một lớp KhachHang** | Trùng nghĩa trong nghiệp vụ bán sỉ |
| **Yêu cầu hủy, trả, đổi gộp thành YeuCauHuyTra có thuộc tính loai** | Cùng luồng duyệt và cùng trạng thái |
| **NguoiDung là lớp trừu tượng; KhachHang, NhanVien kế thừa** | Dùng chung đăng nhập, đổi mật khẩu |
| **DonHang lưu bản chụp hạng, chiết khấu, thời hạn nợ, đơn giá** | Thay đổi chính sách sau khi đặt không làm sai đơn cũ (BR03) |
| **ButToanGhiNhan là nguồn duy nhất cho doanh thu, giảm trừ, giá vốn** | Mọi báo cáo dùng chung một mốc ghi nhận (BR14) |
| **Tồn khả dụng, cam kết, chênh lệch kiểm kê là thuộc tính suy diễn** | Tránh dữ liệu dư thừa và lệch số |
| **TonKho tách khỏi BienThe theo quan hệ 1 – 1** | Khóa bản ghi tồn khi giữ hàng mà không khóa dữ liệu sản phẩm |

## 4.3. Biểu đồ lớp theo cụm

Mô hình được vẽ thành hai biểu đồ. DonHang, BienThe, KhachHang và ChiTietDonHang được vẽ lại rút gọn ở biểu đồ thứ hai để nối hai cụm; các đối tượng lặp lại là cùng một lớp. Liên kết giữa NhanVien và các chứng từ (phiếu nhập, phiếu xuất, phiếu kiểm kê, chi phí, yêu cầu, đề nghị hoàn tiền, giao dịch) không vẽ lại để biểu đồ gọn, được liệt kê ở bảng quan hệ mục 4.5 và thể hiện đầy đủ trên ERD Hình 5.2. Các bội số tổng quát theo khóa ngoại có thể rỗng; điều kiện bắt buộc theo loại chứng từ được nêu ở Bảng 4.35 và mục 5.5. Quan hệ chi phí hao hụt theo phiếu kiểm kê có tối đa một dòng, tương tự chi phí hàng hỏng theo phiếu nhập.

![Hình 4.1. Biểu đồ lớp cụm Người dùng – Sản phẩm – Đơn hàng](bieu-do/hinh-4-01-bieu-do-lop-cum-nguoi-dung-san-pham-don-hang.png)

**Hình 4.1. ***Biểu đồ lớp cụm Người dùng – Sản phẩm – Đơn hàng*

![Hình 4.2. Biểu đồ lớp cụm Kho – Giao hàng – Tài chính – Hậu bán hàng](bieu-do/hinh-4-02-bieu-do-lop-cum-kho-giao-hang-tai-chinh-hau-ban-hang.png)

**Hình 4.2. Biểu đồ lớp cụm Kho – Giao hàng – Tài chính – Hậu bán hàng**

## 4.4. Mô tả chi tiết các lớp

Mỗi lớp được mô tả bằng bảng thuộc tính và phương thức. Khóa định danh id không ghi trong biểu đồ lớp, được bổ sung khi chuyển sang cơ sở dữ liệu.

### 4.4.1. Nhóm người dùng (module M1, M2)

#### NguoiDung (M1)

Lớp trừu tượng chứa thông tin tài khoản và xác thực chung của khách hàng và nhân viên.

**Bảng 4.4. ***Lớp NguoiDung*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| tenDangNhap | string | Tên đăng nhập, duy nhất |
| matKhauBam | string | Mật khẩu đã băm, không lưu bản rõ |
| hoTen | string | Họ tên người dùng |
| email | string | Email liên hệ, duy nhất |
| soDienThoai | string | Số điện thoại, duy nhất |
| trangThai | enum | HOAT_DONG hoặc BI_KHOA |
| soLanSai | int | Số lần đăng nhập sai liên tiếp |
| khoaDen | datetime | Thời điểm hết khóa tạm |
| **Phương thức** |  |  |
| dangNhap(tenDangNhap, matKhau): bool |  | Xác thực và mở phiên |
| timTheoTen(tenDangNhap) |  | Tìm tài khoản theo tên đăng nhập |
| kiemTraKhoa(): bool |  | Kiểm tra tài khoản đang bị khóa |
| soKhopMatKhau(matKhau): bool |  | So khớp với mật khẩu đã băm |
| tangSoLanSai() |  | Tăng số lần sai, khóa tạm khi đủ 5 lần |
| doiMatKhau(cu, moi): bool |  | Đổi mật khẩu |

#### KhachHang (M1)

Cửa hàng hoặc cá nhân mua sỉ; kế thừa NguoiDung.

**Bảng 4.5. ***Lớp KhachHang*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| maKhachHang | string | Mã hiển thị, ví dụ KH-00125 |
| tenCuaHang | string | Tên cửa hàng |
| maSoThue | string | Mã số thuế (không bắt buộc) |
| diaChi | string | Địa chỉ nhận hàng mặc định |
| ngayXetHang | date | Lần xét hạng gần nhất |
| **Phương thức** |  |  |
| tinhDoanhSo12Thang(): decimal |  | Doanh thu thuần 12 tháng phục vụ xét hạng |
| tinhDuNo(): decimal |  | Tổng số dư các khoản phải thu |
| tinhCamKet(): decimal |  | Tổng thanh toán các đơn mua chịu chưa Hoàn thành, chưa Đã hủy |
| coNoQuaHan(): bool |  | Có khoản phải thu quá hạn |
| hanMucConLai(): decimal |  | Hạn mức − dư nợ − cam kết |
| layThongTinNhanHang() |  | Thông tin nhận hàng mặc định |
| layHangVaChinhSach() |  | Hạng và chính sách đang hiệu lực |

#### NhanVien (M1)

Nhân viên nội bộ; kế thừa NguoiDung.

**Bảng 4.6. ***Lớp NhanVien*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| maNhanVien | string | Mã nhân viên |
| vaiTro | enum | BAN_HANG, KHO, KE_TOAN, QUAN_TRI |

#### HangKhachHang (M2)

Danh mục ba hạng Đồng, Bạc, Vàng.

**Bảng 4.7. ***Lớp HangKhachHang*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| maHang | string | DONG, BAC, VANG |
| tenHang | string | Tên hiển thị |
| **Phương thức** |  |  |
| chinhSachHieuLuc(ngay): ChinhSachHang |  | Phiên bản chính sách áp dụng tại ngày |

#### ChinhSachHang (M2)

Phiên bản ngưỡng và quyền lợi của một hạng theo ngày hiệu lực.

**Bảng 4.8. ***Lớp ChinhSachHang*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| nguongTu | decimal | Doanh số 12 tháng từ |
| nguongDen | decimal | Doanh số đến; rỗng là không giới hạn |
| tyLeChietKhau | decimal | Phần trăm chiết khấu |
| hanMuc | decimal | Hạn mức mua chịu |
| soNgayNo | int | Thời hạn nợ; 0 là trả trước |
| ngayHieuLuc | date | Ngày bắt đầu áp dụng |

#### LichSuHang (M1)

Lịch sử thay đổi hạng của khách.

**Bảng 4.9. ***Lớp LichSuHang*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| hangCu | HangKhachHang | Hạng trước |
| hangMoi | HangKhachHang | Hạng sau |
| lyDo | string | Xét tự động hoặc lý do điều chỉnh |
| thoiDiem | datetime | Thời điểm đổi hạng |

### 4.4.2. Nhóm sản phẩm (module M2, M4)

#### DanhMuc (M2)

Nhóm phân loại sản phẩm.

**Bảng 4.10. ***Lớp DanhMuc*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| maDanhMuc | string | Mã danh mục |
| tenDanhMuc | string | Tên danh mục |
| trangThai | string | Đang dùng hoặc ngừng |

#### SanPham (M2)

Một mẫu quần áo; MOQ và bậc giá đặt ở cấp sản phẩm.

**Bảng 4.11. ***Lớp SanPham*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| maSanPham | string | Mã sản phẩm |
| tenSanPham | string | Tên sản phẩm |
| moq | int | Số lượng tối thiểu, cộng gộp biến thể |
| moTa | string | Mô tả |
| trangThai | enum | DANG_BAN, NGUNG_BAN |
| duongDanAnh | string | Đường dẫn thư mục ảnh trên kho lưu trữ tệp |
| **Phương thức** |  |  |
| datMOQ(tongSoLuong): bool |  | Kiểm tra đạt MOQ |
| layDonGia(tongSoLuong, ngay): decimal |  | Chọn đơn giá theo bậc |

#### BienThe (M2)

Phiên bản sản phẩm theo màu và kích thước; đơn vị quản lý tồn.

**Bảng 4.12. ***Lớp BienThe*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| sku | string | Mã SKU, duy nhất |
| mauSac | string | Màu |
| kichThuoc | string | Kích thước |
| trangThai | enum | DANG_BAN, NGUNG_BAN |

#### BacGiaSi (M2)

Khoảng số lượng và đơn giá của sản phẩm.

**Bảng 4.13. ***Lớp BacGiaSi*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| soLuongTu | int | Từ số lượng |
| soLuongDen | int | Đến số lượng; rỗng là không giới hạn |
| donGia | decimal | Đơn giá sỉ |
| ngayHieuLuc | date | Ngày áp dụng |

#### TonKho (M4)

Tồn kho và giá vốn bình quân của một biến thể.

**Bảng 4.14. ***Lớp TonKho*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| tonThucTe | int | Số lượng đang nằm trong kho |
| tonDaGiu | int | Số lượng giữ cho đơn chưa xuất |
| giaVonBinhQuan | decimal | Giá vốn bình quân gia quyền |
| **Phương thức** |  |  |
| tonKhaDung(): int |  | tonThucTe − tonDaGiu |
| khoa(sku) |  | Khóa bản ghi trong giao dịch |
| giu(soLuong): bool |  | Tăng tồn đã giữ nếu đủ khả dụng |
| giaiPhong(soLuong) |  | Giảm tồn đã giữ |
| nhap(soLuong, giaVon) |  | Tăng tồn, tính lại giá vốn |
| xuat(soLuong): decimal |  | Giảm tồn thực tế và tồn đã giữ, trả giá vốn |

### 4.4.3. Nhóm đơn hàng (module M3)

#### GioHang (M3)

Giỏ hiện tại của khách.

**Bảng 4.15. ***Lớp GioHang*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| updatedAt | datetime | Thời điểm cập nhật |
| **Phương thức** |  |  |
| themDong(bienThe, soLuong) |  | Thêm hoặc cộng dồn |
| xoaDong(bienThe) |  | Xóa dòng |
| layDong() |  | Lấy các dòng |
| xoaHet() |  | Xóa toàn bộ sau khi đặt |

#### DongGioHang (M3)

Một biến thể và số lượng trong giỏ.

**Bảng 4.16. ***Lớp DongGioHang*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| soLuong | int | Số lượng, lớn hơn 0 |

#### DonHang (M3)

Đơn bán sỉ, lưu bản chụp giá và chính sách tại thời điểm đặt.

**Bảng 4.17. ***Lớp DonHang*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| maDon | string | Mã hiển thị cho khách |
| hinhThucTT | enum | TRA_TRUOC, MUA_CHIU; không đổi sau khi tạo |
| trangThai | enum | Trạng thái đơn (mục 4.6) |
| trangThaiTT | enum | CHUA_THU, THU_MOT_PHAN, DA_THU_DU, DA_HOAN_MOT_PHAN, DA_HOAN (đơn trả trước) |
| tenNguoiNhan, sdtNhan, diaChiNhan | string | Thông tin nhận hàng |
| maHangApDung | string | Bản chụp hạng |
| tyLeChietKhau | decimal | Bản chụp tỷ lệ chiết khấu |
| soNgayNo | int | Bản chụp thời hạn nợ |
| tienHang | decimal | Tổng thành tiền chi tiết |
| tienChietKhau | decimal | tienHang × tỷ lệ |
| phiVanChuyen | decimal | Phí vận chuyển |
| tongThanhToan | decimal | tienHang − tienChietKhau + phiVanChuyen |
| hanGiuHang | datetime | Hạn giữ của đơn trả trước |
| lyDoNgoaiLe | enum | Lý do ngoại lệ |
| ngayGiaoThanhCong | datetime | Mốc ghi nhận BR14 |
| createdAt | datetime | Thời điểm tạo |
| soLanGiuLai | int | Số lần giữ lại hàng sau quá hạn; tối đa 1 |
| ngayVaoNgoaiLe | datetime | Thời điểm bắt đầu đợt ngoại lệ hiện tại; rỗng khi đơn được giữ lại |
| **Phương thức** |  |  |
| kiemTraDieuKien(): KetQua |  | Kiểm tra MOQ, giá, tồn, hạn mức |
| layTongThanhToan(): decimal |  | Tổng phải thanh toán |
| chuyenTrangThai(moi, lyDo) |  | Đổi trạng thái và ghi lịch sử |
| capNhatTT(trangThaiTT) |  | Cập nhật trạng thái thanh toán |
| capNhatLyDo(lyDo) |  | Ghi lý do ngoại lệ |
| huy(lyDo) |  | Hủy toàn bộ đơn |
| ghiNhanGiaoThanhCong() |  | Ghi mốc giao thành công |

#### ChiTietDonHang (M3)

Lớp liên kết giữa DonHang và BienThe.

**Bảng 4.18. ***Lớp ChiTietDonHang*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| soLuong | int | Số lượng đặt |
| donGiaSi | decimal | Đơn giá đã chốt |
| thanhTien | decimal | soLuong × donGiaSi |

#### GiuHang (M3)

Lượng hàng của một SKU được giữ cho một đơn bán hoặc cho một yêu cầu đổi. Mỗi lần giữ (kể cả giữ lại sau khi đã giải phóng) là một bản ghi mới; bản ghi đã xuất hoặc đã giải phóng giữ nguyên làm lịch sử.

**Bảng 4.19. ***Lớp GiuHang*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| soLuong | int | Số lượng giữ |
| trangThai | enum | DANG_GIU, DA_XUAT, DA_GIAI_PHONG |
| hetHanLuc | datetime | Hạn giữ; null = không có hạn |
| **Phương thức** |  |  |
| kiemTraConHieuLuc(): bool |  | Còn DANG_GIU và chưa hết hạn |
| xacNhanXuat() |  | DANG_GIU → DA_XUAT |
| giaiPhong() |  | DANG_GIU → DA_GIAI_PHONG |
| boHanGiu() |  | Đặt hetHanLuc = null khi đơn thu đủ |

#### LichSuTrangThaiDon (M3)

Nhật ký chuyển trạng thái của đơn, chỉ thêm.

**Bảng 4.20. ***Lớp LichSuTrangThaiDon*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| trangThaiCu | enum | Trạng thái trước |
| trangThaiMoi | enum | Trạng thái sau |
| lyDo | string | Lý do |
| thoiDiem | datetime | Thời điểm |

### 4.4.4. Nhóm kho (module M4)

#### PhieuNhap (M4)

Chứng từ tăng tồn.

**Bảng 4.21. ***Lớp PhieuNhap*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| maPhieu | string | Số phiếu |
| loai | enum | THANH_PHAM, HOAN_NHAP, HANG_TRA, DIEU_CHINH_TANG |
| ngayNhap | datetime | Ngày nhập |
| phieuXuatGoc | PhieuXuat | Phiếu xuất gốc khi hoàn nhập hàng giao thất bại hoặc hủy sau khi xuất |
| trangThai | enum | NHAP, DA_XAC_NHAN |
| **Phương thức** |  |  |
| tao(loai) |  | Tạo phiếu nháp |
| xacNhan() |  | Ghi sổ, tăng tồn |

#### ChiTietPhieuNhap (M4)

Dòng SKU của phiếu nhập.

**Bảng 4.22. ***Lớp ChiTietPhieuNhap*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| soLuong | int | Số lượng |
| giaVonDonVi | decimal | Giá vốn nhập |
| soLuongLoi | int | Lỗi hoặc hỏng, không nhập tồn |
| soLuongKhongNhan | int | Không chấp nhận |
| giaVonBinhQuanSau | decimal | Giá vốn bình quân sau dòng nhập |

#### PhieuXuat (M4)

Chứng từ giảm tồn.

**Bảng 4.23. ***Lớp PhieuXuat*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| maPhieu | string | Số phiếu |
| loai | enum | BAN_HANG, DOI_HANG, DIEU_CHINH_GIAM |
| ngayXuat | datetime | Ngày xuất |
| tongGiaVon | decimal | Tổng giá vốn xuất |
| trangThai | enum | NHAP, DA_XAC_NHAN |
| **Phương thức** |  |  |
| tao(loai) |  | Tạo phiếu |
| themDong(sku, soLuong, giaVon) |  | Thêm dòng xuất |

#### ChiTietPhieuXuat (M4)

Dòng SKU của phiếu xuất.

**Bảng 4.24. ***Lớp ChiTietPhieuXuat*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| soLuong | int | Số lượng |
| giaVonDonVi | decimal | Giá vốn chốt tại thời điểm xuất |

#### PhieuKiemKe (M4)

Phiếu kiểm đếm và duyệt chênh lệch.

**Bảng 4.25. ***Lớp PhieuKiemKe*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| maPhieu | string | Số phiếu |
| trangThai | enum | NHAP, CHO_DUYET, DA_DUYET, TU_CHOI |
| **Phương thức** |  |  |
| tinhChenhLech() |  | Tính chênh lệch từng dòng |
| duyet(keToan) |  | Duyệt và điều chỉnh tồn |

#### ChiTietKiemKe (M4)

Dòng kiểm đếm của một SKU.

**Bảng 4.26. ***Lớp ChiTietKiemKe*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| tonSoSach | int | Tồn sổ sách khi lập |
| tonThucDem | int | Tồn đếm thực tế |
| /chenhLech | int | Thuộc tính suy diễn = tonThucDem − tonSoSach |

### 4.4.5. Nhóm giao hàng (module M4)

#### VanDon (M4)

Vận đơn bán hàng hoặc vận đơn đổi hàng.

**Bảng 4.27. ***Lớp VanDon*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| maVanDon | string | Mã của đơn vị vận chuyển |
| donViVanChuyen | string | Tên đơn vị |
| trangThai | enum | Trạng thái giao |
| ngayBanGiao | datetime | Ngày bàn giao |
| ngayGiaoThanhCong | datetime | Ngày giao thành công |
| **Phương thức** |  |  |
| luu(maVanDon) |  | Lưu vận đơn |
| capNhatTrangThai(trangThai) |  | Cập nhật kết quả giao |

### 4.4.6. Nhóm tài chính (module M5)

#### GiaoDichThanhToan (M5)

Khoản thu hoặc khoản hoàn.

**Bảng 4.28. ***Lớp GiaoDichThanhToan*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| maThamChieu | string | Mã giao dịch cổng hoặc ngân hàng, duy nhất |
| loai | enum | THU, HOAN |
| phuongThuc | enum | ONLINE, CHUYEN_KHOAN, TIEN_MAT |
| soTien | decimal | Số tiền |
| trangThai | enum | KHOI_TAO, CHO_XAC_MINH, CAN_DOI_SOAT, THANH_CONG, THAT_BAI |
| chungTu | string | Đường dẫn chứng từ |
| thoiDiem | datetime | Thời điểm ghi |
| **Phương thức** |  |  |
| xacMinh(chuKy): bool |  | Xác minh chữ ký cổng |
| kiemTraTrung(maThamChieu): bool |  | Chống ghi trùng |
| capNhat(trangThai) |  | Đổi trạng thái |
| layTrangThai(): enum |  | Lấy trạng thái |

#### KhoanPhaiThu (M5)

Nợ của đơn mua chịu sau khi giao thành công.

**Bảng 4.29. ***Lớp KhoanPhaiThu*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| soTienGoc | decimal | Số tiền ban đầu |
| soDu | decimal | Số còn phải thu |
| ngayGhiNhan | date | Ngày phát sinh |
| ngayDenHan | date | Ngày đến hạn |
| trangThai | enum | CHUA_DEN_HAN, QUA_HAN, TAT_TOAN |
| **Phương thức** |  |  |
| laySoDu(): decimal |  | Số dư hiện tại |
| ghiThu(soTien) |  | Giảm số dư, tất toán khi bằng 0 |
| dieuChinhGiam(soTien) |  | Giảm do trả hàng |
| quaHan(ngay): bool |  | Kiểm tra quá hạn |

#### ButToanGhiNhan (M5)

Sổ ghi nhận doanh thu, giảm trừ và giá vốn; nguồn duy nhất cho báo cáo.

**Bảng 4.30. ***Lớp ButToanGhiNhan*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| loai | enum | BAN_HANG, TRA_HANG, DOI_HANG |
| ngayGhiNhan | date | Ngày ghi nhận |
| doanhThu | decimal | Tiền hàng trước chiết khấu |
| chietKhau | decimal | Chiết khấu theo hạng |
| hangTraLai | decimal | Giá trị hàng bán bị trả lại |
| giaVon | decimal | Giá vốn (âm khi trả hàng) |
| giamCongNo | decimal | Phần thực trừ vào khoản phải thu |
| **Phương thức** |  |  |
| tao(loai, doanhThu, chietKhau, giaVon) |  | Ghi một bút toán |
| tongHop(tuNgay, denNgay) |  | Tổng hợp theo kỳ |

#### ChiPhi (M5)

Chi phí kinh doanh và tổn thất.

**Bảng 4.31. ***Lớp ChiPhi*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| loaiChiPhi | enum | VAN_HANH, BAN_HANG, VAN_CHUYEN, HAO_HUT, HANG_HONG, KHAC |
| soTien | decimal | Số tiền |
| ngayPhatSinh | date | Ngày phát sinh |
| moTa | string | Mô tả |
| chungTu | string | Chứng từ |
| **Phương thức** |  |  |
| tongHop(tuNgay, denNgay) |  | Tổng hợp theo kỳ |

### 4.4.7. Nhóm hậu bán hàng (module M6)

#### YeuCauHuyTra (M6)

Yêu cầu hủy, trả hoặc đổi của khách.

**Bảng 4.32. ***Lớp YeuCauHuyTra*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| maYeuCau | string | Mã yêu cầu |
| loai | enum | HUY, TRA, DOI |
| lyDo | string | Lý do |
| trangThai | enum | CHO_DUYET, DA_DUYET, CHO_NHAN_HANG, DA_KIEM_HANG, DANG_GIAO_DOI, CHO_HOAN_TIEN, HOAN_TAT, TU_CHOI |
| createdAt | datetime | Thời điểm gửi |
| duongDanAnhBangChung | string | Đường dẫn thư mục ảnh bằng chứng |
| **Phương thức** |  |  |
| kiemTraThoiHan(): bool |  | createdAt ≤ ngày giao thành công + 7 ngày (xét theo thời điểm gửi) |
| duyet(nhanVien) |  | Duyệt |
| tuChoi(lyDo) |  | Từ chối |
| tinhGiaTriTra(): decimal |  | Giá trị trả theo đơn gốc |
| hoanTat() |  | Kết thúc yêu cầu |

#### ChiTietYeuCau (M6)

Dòng hàng được trả hoặc đổi.

**Bảng 4.33. ***Lớp ChiTietYeuCau*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| soLuongYeuCau | int | Số lượng yêu cầu |
| soLuongDat | int | Số lượng đạt |
| soLuongLoiSX | int | Số lượng lỗi sản xuất |
| soLuongKhongNhan | int | Số lượng không chấp nhận |
| giaVonDonVi | decimal | Giá vốn đơn vị gốc, chép từ dòng phiếu xuất của SKU |
| **Phương thức** |  |  |
| giaTriGiaVonDao(): decimal |  | (soLuongDat + soLuongLoiSX) × giaVonDonVi |
| giaTriHangHong(): decimal |  | soLuongLoiSX × giaVonDonVi |

#### DeNghiHoanTien (M6)

Đề nghị hoàn tiền chờ Kế toán duyệt.

**Bảng 4.34. ***Lớp DeNghiHoanTien*

| **Tên** | **Kiểu** | **Ý nghĩa** |
| --- | --- | --- |
| **Thuộc tính** |  |  |
| nguonPhatSinh | enum | NGOAI_LE, GIAO_THAT_BAI, HUY_DON, TRA_HANG, DOI_HANG, THU_SAU_HUY |
| soTien | decimal | Số tiền đề nghị |
| trangThai | enum | CHO_DUYET, DA_DUYET, DA_HOAN, TU_CHOI |
| nguoiLap | NhanVien | Người lập đề nghị; phải khác người duyệt |
| nguoiDuyet | NhanVien | Kế toán duyệt; khác nguoiLap |
| **Phương thức** |  |  |
| tao(soTien, nguonPhatSinh, nguoiLap) |  | Lập đề nghị; nguoiLap là NV bán hàng |
| duyet(keToan): bool |  | Duyệt; chặn khi keToan trùng nguoiLap hoặc không có vai trò KE_TOAN |
| tuChoi(keToan, lyDo) |  | Từ chối |

## 4.5. Quan hệ giữa các lớp và bội số

**Bảng 4.35. ***Quan hệ UML và bội số*

| **Quan hệ** | **Kiểu** | **Bội số** | **Giải thích** |
| --- | --- | --- | --- |
| KhachHang, NhanVien → NguoiDung | Kế thừa | – | Cùng có tài khoản, đăng nhập, đổi mật khẩu |
| HangKhachHang – ChinhSachHang | Hợp thành | 1 – 1..* | Mỗi hạng có nhiều phiên bản chính sách theo ngày hiệu lực |
| HangKhachHang – KhachHang | Liên kết | 1 – * | Mỗi khách thuộc đúng một hạng tại một thời điểm |
| KhachHang – LichSuHang | Hợp thành | 1 – * | Lịch sử đổi hạng gắn với khách |
| DanhMuc – SanPham | Kết tập | 1 – * | Danh mục không sở hữu vòng đời sản phẩm |
| SanPham – BienThe | Hợp thành | 1 – 1..* | Biến thể không tồn tại độc lập với sản phẩm |
| SanPham – BacGiaSi | Hợp thành | 1 – 1..* | Bậc giá và MOQ đặt ở cấp sản phẩm (BR02) |
| BienThe – TonKho | Hợp thành | 1 – 1 | Mỗi biến thể có một bản ghi tồn |
| KhachHang – GioHang | Hợp thành | 1 – 0..1 | Mỗi khách một giỏ |
| GioHang – DongGioHang | Hợp thành | 1 – * | Dòng giỏ thuộc giỏ |
| KhachHang – DonHang | Liên kết | 1 – * | Khách đặt nhiều đơn |
| DonHang – ChiTietDonHang | Hợp thành | 1 – 1..* | Lớp liên kết giữa DonHang và BienThe |
| DonHang – GiuHang | Liên kết | 0..1 – * | Mỗi SKU của đơn có tối đa một bản ghi Đang giữ; các lần giữ trước giữ lại làm lịch sử |
| DonHang – LichSuTrangThaiDon | Hợp thành | 1 – * | Nhật ký trạng thái |
| DonHang – PhieuXuat | Liên kết | 0..1 – 0..1 | Tổng quát có thể không gắn đơn; riêng phiếu BAN_HANG thuộc đúng một đơn, mỗi đơn xuất bán một lần. |
| DonHang – VanDon | Liên kết | 0..1 – 0..1 | Vận đơn chính thuộc một đơn; vận đơn đổi gắn yêu cầu. Mỗi đơn có tối đa một vận đơn chính. |
| YeuCauHuyTra – VanDon | Liên kết | 0..1 – 0..* | Vận đơn đổi bắt buộc gắn yêu cầu; vận đơn chính không gắn yêu cầu. |
| DonHang – KhoanPhaiThu | Liên kết | 1 – 0..1 | Chỉ đơn mua chịu đã giao thành công |
| KhachHang – KhoanPhaiThu | Liên kết | 1 – * | Phục vụ tính dư nợ theo khách |
| DonHang, KhoanPhaiThu – GiaoDichThanhToan | Liên kết | 0..1 – * | Đơn trả trước hoặc khoản nợ nhận các khoản thu |
| DeNghiHoanTien – GiaoDichThanhToan | Liên kết | 0..1 – 0..* | Mô hình tổng quát gồm THU và HOAN: THU không gắn đề nghị; HOAN bắt buộc gắn đúng một đề nghị, có thể nhiều lần thực hiện hoặc thử lại. |
| DonHang – ButToanGhiNhan | Liên kết | 1 – * | Một bút toán bán và các bút toán trả hàng |
| YeuCauHuyTra – ButToanGhiNhan | Liên kết | 0..1 – 0..* | Một yêu cầu có thể có DOI_HANG rồi TRA_HANG khi giao đổi thất bại; mỗi loại tối đa một bút toán cho cùng yêu cầu. BAN_HANG không gắn yêu cầu. |
| DonHang – YeuCauHuyTra | Liên kết | 1 – * | Một đơn có thể có nhiều yêu cầu |
| YeuCauHuyTra – ChiTietYeuCau | Hợp thành | 1 – 0..* | HUY không có dòng; TRA, DOI có ít nhất một dòng (kiểm tra ở tầng nghiệp vụ) |
| ChiTietYeuCau – ChiTietDonHang | Liên kết | * – 1 | Dòng đơn gốc |
| ChiTietYeuCau – BienThe | Liên kết | * – 0..1 | Biến thể đổi sang |
| DonHang – DeNghiHoanTien | Liên kết | 1 – * | Đề nghị luôn gắn đơn |
| YeuCauHuyTra – DeNghiHoanTien | Liên kết | 0..1 – * | Một yêu cầu có thể có nhiều đề nghị theo thời gian (đề nghị bị từ chối giữ làm lịch sử) |
| PhieuNhap, PhieuXuat, PhieuKiemKe – chi tiết | Hợp thành | 1 – 1..* | Chứng từ kho và các dòng |
| YeuCauHuyTra – PhieuNhap, PhieuXuat | Liên kết | 0..1 – * | Nhập lại hàng trả, xuất hàng đổi |
| PhieuKiemKe – ChiPhi (HAO_HUT) | Liên kết | 0..1 – 0..1 | Mỗi phiếu kiểm kê có tối đa một dòng hao hụt; chi phí loại khác không gắn phiếu kiểm kê. |
| YeuCauHuyTra – ChiPhi | Liên kết | 0..1 – 0..* | Một yêu cầu có thể có nhiều dòng HANG_HONG theo các phiếu nhập; chi phí khác có thể không gắn yêu cầu. |
| NhanVien – PhieuNhap, PhieuXuat, PhieuKiemKe, DeNghiHoanTien (người lập); ChiPhi (người ghi) | Liên kết | 1 – 0..* | Mỗi chứng từ có đúng một người lập hoặc ghi; một nhân viên có thể lập nhiều chứng từ. |
| NhanVien – PhieuKiemKe, DeNghiHoanTien (người duyệt) | Liên kết | 0..1 – 0..* | Chưa duyệt thì chưa có người duyệt; khi duyệt phải là Kế toán và khác người lập. |
| NhanVien – YeuCauHuyTra (người xử lý); GiaoDichThanhToan (người xác nhận) | Liên kết | 0..1 – 0..* | Có thể chưa có người xử lý hoặc là giao dịch tự động; ghi người chịu trách nhiệm khi được xử lý thủ công. |
| PhieuXuat – PhieuNhap | Liên kết | 0..1 – * | Phiếu nhập hoàn nhập trỏ về phiếu xuất gốc của đơn giao thất bại hoặc hủy sau khi xuất |
| YeuCauHuyTra – GiuHang | Liên kết | 0..1 – * | Giữ hàng thay thế cho yêu cầu đổi; mỗi GiuHang thuộc đúng một đơn hoặc một yêu cầu |
| GiaoDichThanhToan – GiaoDichThanhToan | Liên kết | 0..1 – * | Giao dịch HOAN trỏ về giao dịch THU được hoàn |
| PhieuNhap – ChiPhi | Liên kết | 0..1 – 0..1 | Chi phí hàng hỏng của phiếu nhập hàng trả, hàng hoàn |

## 4.6. Các kiểu liệt kê (Enumeration)

**Bảng 4.36. ***Danh mục Enumeration*

| **Lớp.thuộc tính** | **Giá trị** |
| --- | --- |
| **DonHang.hinhThucTT** | TRA_TRUOC, MUA_CHIU (cố định sau khi tạo – BR05) |
| **DonHang.trangThai** | CHO_THANH_TOAN, SAN_SANG_XUAT, DANG_CHUAN_BI, DA_XUAT, DANG_GIAO, HOAN_THANH, GIAO_THAT_BAI, CHO_XU_LY_NGOAI_LE, DA_HUY |
| **DonHang.trangThaiTT** | CHUA_THU, THU_MOT_PHAN, DA_THU_DU, DA_HOAN_MOT_PHAN, DA_HOAN (chỉ đơn trả trước) |
| **DonHang.lyDoNgoaiLe** | QUA_HAN_GIU, THIEU_HANG_KHI_XUAT, DA_TT_THIEU_HANG |
| **GiuHang.trangThai** | DANG_GIU, DA_XUAT, DA_GIAI_PHONG |
| **PhieuNhap.loai** | THANH_PHAM, HOAN_NHAP, HANG_TRA, DIEU_CHINH_TANG |
| **PhieuNhap.trangThai, PhieuXuat.trangThai** | NHAP (phiếu nháp, lệnh nhận hàng), DA_XAC_NHAN (đã ghi sổ; chỉ trạng thái này làm thay đổi tồn và vào báo cáo) |
| **PhieuXuat.loai** | BAN_HANG, DOI_HANG, DIEU_CHINH_GIAM |
| **PhieuKiemKe.trangThai** | NHAP, CHO_DUYET, DA_DUYET, TU_CHOI |
| **GiaoDichThanhToan.loai** | THU, HOAN |
| **GiaoDichThanhToan.phuongThuc** | ONLINE, CHUYEN_KHOAN, TIEN_MAT |
| **GiaoDichThanhToan.trangThai** | KHOI_TAO, CHO_XAC_MINH, CAN_DOI_SOAT, THANH_CONG, THAT_BAI |
| **KhoanPhaiThu.trangThai** | CHUA_DEN_HAN, QUA_HAN, TAT_TOAN |
| **ButToanGhiNhan.loai** | BAN_HANG (khi giao thành công), TRA_HANG (khi trả hàng được chấp nhận), DOI_HANG (chênh lệch giá vốn khi xuất hàng đổi) |
| **ChiPhi.loaiChiPhi** | VAN_HANH, BAN_HANG, VAN_CHUYEN, HAO_HUT, HANG_HONG, KHAC |
| **YeuCauHuyTra.loai** | HUY, TRA, DOI |
| **YeuCauHuyTra.trangThai** | CHO_DUYET, DA_DUYET, CHO_NHAN_HANG, DA_KIEM_HANG, DANG_GIAO_DOI, CHO_HOAN_TIEN, HOAN_TAT, TU_CHOI |
| **DeNghiHoanTien.trangThai** | CHO_DUYET, DA_DUYET, DA_HOAN, TU_CHOI |
| **DeNghiHoanTien.nguonPhatSinh** | NGOAI_LE, GIAO_THAT_BAI, HUY_DON, TRA_HANG, DOI_HANG, THU_SAU_HUY |
| **NhanVien.vaiTro** | BAN_HANG, KHO, KE_TOAN, QUAN_TRI |
| **SanPham.trangThai, BienThe.trangThai** | DANG_BAN, NGUNG_BAN |

## 4.7. Quy tắc nghiệp vụ xuyên suốt

Các quy tắc dưới đây áp dụng cho nhiều lớp và phải được bảo đảm ở tầng nghiệp vụ, kể cả khi có nhiều yêu cầu đồng thời.

**Bảng 4.37. ***Kiểm soát bắt buộc khi xử lý đồng thời*

| **Tình huống** | **Kiểm soát bắt buộc** |
| --- | --- |
| **Hai đơn đồng thời mua một SKU** | Khóa bản ghi tồn theo thứ tự SKU cố định; kiểm tra và tăng tồn giữ trong cùng giao dịch; hoàn tác toàn bộ nếu thiếu một SKU. |
| **Hai đơn mua chịu cùng khách** | Khóa hồ sơ tín dụng của khách trước khi tính lại dư nợ và cam kết (UC07 bước 6, thông điệp 24 trên Hình 3.3); cộng cam kết trong cùng giao dịch tạo đơn. |
| **Giữ lại hàng ở đơn ngoại lệ** | Khóa đơn, bản ghi giữ hiện hành và tồn kho; giữ nguyên phân bổ hợp lệ, đủ số lượng; chỉ xử lý phần còn thiếu theo UC12 bước 4 trong cùng giao dịch, không tạo trùng bản ghi DANG_GIU và không kích hoạt lại lịch sử. |
| **Điều chỉnh giảm do kiểm kê** | Trong cùng giao dịch, giải phóng phân bổ của đơn bị ảnh hưởng, đưa đơn về ngoại lệ rồi cập nhật tồn thực tế. |
| **Thanh toán về khi đơn đã hủy** | Ghi khoản thu một lần theo mã tham chiếu; không mở lại đơn; đưa đơn vào danh sách Tiền chờ hoàn để NV bán hàng lập đề nghị, Kế toán duyệt (UC21). |
| **Nhiều đề nghị hoàn trên cùng đơn** | Khóa đơn khi lập, duyệt đề nghị và tạo HOAN. Tổng so_tien của các đề nghị Chờ duyệt, Đã duyệt, Đã hoàn không vượt tổng THU Thành công; mỗi đề nghị chỉ tính một lần, không cộng giao dịch HOAN thêm lần nữa. Khi thực hiện, kiểm tra phần còn được hoàn của đề nghị và từng THU gốc theo UC21. |
| **Webhook giao thành công gửi lặp** | Kiểm tra trạng thái và khóa ghi nhận theo đơn; chỉ một bút toán bán hàng và một khoản phải thu được tạo. |
| **Nhập trả hàng hoặc hoàn tiền lặp** | Mỗi phiếu nhập chỉ xác nhận một lần. Chốt trả, đổi chỉ sau khi nhận đủ hoặc đóng thiếu; khóa yêu cầu và UNIQUE (yeu_cau_huy_tra_id, loai) cho TRA_HANG, DOI_HANG chặn bút toán lặp. Giảm nợ và xác định nghĩa vụ hoàn trong cùng giao dịch chốt; đề nghị mới không được vượt nghĩa vụ còn lại. |
| **Lập và duyệt đề nghị hoàn tiền** | NV bán hàng lập (nguoi_lap_id); chỉ người có vai trò KE_TOAN và khác người lập mới được duyệt và thực hiện hoàn (UC21). Áp dụng tương tự cho phiếu kiểm kê. |
| **Trả hàng có hàng lỗi sản xuất** | Mỗi đợt lưu phân loại trên phiếu nhập; chỉ Đạt tăng tồn bán. Lỗi SX ghi HANG_HONG một lần theo phieu_nhap_id, kể cả phiếu không có hàng Đạt. Khi chốt yêu cầu, TRA_HANG đảo giá vốn của cả Đạt và Lỗi SX lũy kế; không ghi lại tồn hoặc chi phí các đợt trước. |
| **Đơn quá hạn giữ hàng** | Tác vụ định kỳ và thao tác của NV cùng khóa bản ghi đơn; chỉ thao tác đến trước được đổi trạng thái, thao tác sau kiểm tra lại trạng thái và dừng. Khi NV giữ lại, ngay_vao_ngoai_le được đặt về rỗng nên tác vụ tự hủy 72 giờ không còn áp dụng cho đơn. |
| **Truy cập dữ liệu khác chủ sở hữu** | Kiểm tra vai trò và chủ sở hữu ở tầng nghiệp vụ cho mọi yêu cầu; không dựa vào nút bị ẩn trên giao diện. |
| **Nhập, xuất trong lượt kiểm kê** | Tạm dừng di chuyển và xác nhận nhập, xuất của riêng SKU từ lúc chụp tồn đến chốt số đếm. Sau đó cho hoạt động lại; lúc duyệt cộng chênh lệch vào tồn hiện tại. Lượt đếm bị gián đoạn hoặc có di chuyển ngoài quy trình phải làm lại. |

## 4.8. Kiến trúc hệ thống

Theo cách tổ chức tầng trong [5], hệ thống dùng kiến trúc web ba tầng: tầng trình bày (cổng khách hàng và trang quản trị nội bộ), tầng nghiệp vụ chia theo 7 module chức năng M1–M7, và tầng dữ liệu là một cơ sở dữ liệu quan hệ 31 bảng. Các quy tắc BR chỉ nằm ở tầng nghiệp vụ nên mọi giao diện dùng chung một cách kiểm tra.

**Bảng 4.38. ***Kiến trúc ba tầng*

| **Tầng** | **Thành phần** | **Công nghệ gợi ý** |
| --- | --- | --- |
| **Trình bày** | Cổng khách hàng (responsive), trang quản trị nội bộ | HTML/CSS/JavaScript, framework front-end |
| **Nghiệp vụ** | 7 module M1 Tài khoản, M2 Sản phẩm – giá sỉ, M3 Bán hàng, M4 Kho và giao hàng (gồm hai thành phần Kho và GiaoHang), M5 Tài chính – công nợ, M6 Hậu bán hàng, M7 Báo cáo; tác vụ định kỳ | REST API trên một framework back-end (Node.js, Java Spring, PHP Laravel…) |
| **Dữ liệu** | Cơ sở dữ liệu quan hệ có giao dịch | MySQL hoặc PostgreSQL |
| **Tích hợp** | Adapter cổng thanh toán, adapter vận chuyển | Gọi API và nhận webhook có chữ ký |

![Hình 4.3. Biểu đồ thành phần](bieu-do/hinh-4-03-bieu-do-thanh-phan.png)

**Hình 4.3. ***Biểu đồ thành phần*

Bán hàng phụ thuộc Sản phẩm – giá sỉ (giá, MOQ), Kho (giữ hàng) và Tài chính – công nợ (hạn mức); Báo cáo chỉ đọc dữ liệu. Tác vụ định kỳ chạy hết hạn giữ hàng, đối soát cổng, chuyển nợ quá hạn và xét hạng.

![Hình 4.4. Biểu đồ triển khai](bieu-do/hinh-4-04-bieu-do-trien-khai.png)

**Hình 4.4. ***Biểu đồ triển khai*

Máy chủ cơ sở dữ liệu chỉ nhận kết nối từ máy chủ ứng dụng; người dùng và hệ thống ngoài chỉ đi qua HTTPS.

# CHƯƠNG 5. THIẾT KẾ CƠ SỞ DỮ LIỆU

Chương 5 chuyển 31 lớp thực thể thành 31 bảng quan hệ, mô tả chi tiết cột, khóa và ràng buộc toàn vẹn, kèm hai sơ đồ thực thể liên kết.

## 5.1. Chuyển đổi biểu đồ lớp thành mô hình quan hệ

### 5.1.1. Quy tắc chuyển đổi

**Bảng 5.1. ***Quy tắc chuyển đổi từ biểu đồ lớp sang cơ sở dữ liệu*

| **Thành phần mô hình lớp** | **Cách chuyển đổi** |
| --- | --- |
| **Lớp thực thể** | Mỗi lớp thành đúng một bảng, tên viết snake_case, số ít |
| **Kế thừa NguoiDung** | Một bảng cho mỗi lớp, khóa chính chung: khach_hang.id và nhan_vien.id đồng thời là khóa ngoại tới nguoi_dung.id |
| **Liên kết 1 – *** | Khóa ngoại đặt ở bảng phía nhiều |
| **Liên kết 1 – 0..1** | Khóa ngoại có ràng buộc UNIQUE ở bảng phụ thuộc |
| **Hợp thành** | Khóa ngoại NOT NULL; bản ghi con không tồn tại khi không có bản ghi cha |
| **Lớp liên kết ChiTietDonHang** | Bảng riêng có khóa ngoại tới hai bảng, UNIQUE theo cặp |
| **Thuộc tính suy diễn** | Không lưu thành cột; tính khi truy vấn (mục 5.5) |
| **Enumeration** | VARCHAR kèm CHECK theo danh sách ở mục 4.6 |

### 5.1.2. Quy ước đặt tên và kiểu dữ liệu

**Bảng 5.2. ***Quy ước đặt tên và kiểu dữ liệu*

| **Đối tượng** | **Quy tắc** | **Ví dụ** |
| --- | --- | --- |
| **Ảnh sản phẩm, ảnh bằng chứng** | Lưu trên kho lưu trữ tệp của máy chủ ứng dụng hoặc dịch vụ lưu trữ đối tượng; CSDL chỉ lưu đường dẫn thư mục (VARCHAR), không lưu BLOB | san_pham.duong_dan_anh |
| **Lớp trong biểu đồ** | Tiếng Việt không dấu, PascalCase | DonHang, ChiTietDonHang |
| **Bảng** | Tên lớp viết snake_case, chữ thường | don_hang, chi_tiet_don_hang |
| **Khóa chính** | id, số nguyên tự tăng | id |
| **Khóa ngoại** | <tên_bảng>_id | don_hang_id, bien_the_id |
| **Mã nghiệp vụ** | ma_<đối tượng>, UNIQUE | ma_don, ma_phieu |
| **Thời gian** | created_at, updated_at hoặc ngay_<sự kiện> | ngay_giao_thanh_cong |
| **Trạng thái, loại** | VARCHAR + CHECK | trang_thai |
| **Tiền** | DECIMAL(15,0), đơn vị đồng | tong_thanh_toan |
| **Giá vốn đơn vị** | DECIMAL(15,2) | gia_von_binh_quan |

## 5.2. Danh sách các bảng

**Bảng 5.3. ***Danh sách 31 bảng của cơ sở dữ liệu*

| **STT** | **Bảng** | **Module** | **Mục đích** |
| --- | --- | --- | --- |
| 1 | nguoi_dung | M1 | Tài khoản và thông tin xác thực |
| 2 | khach_hang | M1 | Hồ sơ khách hàng và hạng hiện tại |
| 3 | nhan_vien | M1 | Hồ sơ nhân viên và vai trò |
| 4 | hang_khach_hang | M2 | Danh mục Đồng, Bạc, Vàng |
| 5 | chinh_sach_hang | M2 | Phiên bản ngưỡng và quyền lợi hạng |
| 6 | lich_su_hang | M1 | Lịch sử đổi hạng |
| 7 | danh_muc | M2 | Phân loại sản phẩm |
| 8 | san_pham | M2 | Mẫu quần áo và MOQ |
| 9 | bien_the | M2 | SKU theo màu và kích thước |
| 10 | bac_gia_si | M2 | Đơn giá theo tổng lượng sản phẩm |
| 11 | ton_kho | M4 | Tồn thực tế, tồn giữ, giá vốn của SKU |
| 12 | gio_hang | M3 | Giỏ hiện tại của khách |
| 13 | dong_gio_hang | M3 | SKU và số lượng trong giỏ |
| 14 | don_hang | M3 | Đơn bán và bản chụp giá, chính sách |
| 15 | chi_tiet_don_hang | M3 | Biến thể, số lượng, đơn giá đã chốt |
| 16 | giu_hang | M3 | Số lượng SKU giữ theo đơn |
| 17 | lich_su_trang_thai_don | M3 | Nhật ký trạng thái đơn |
| 18 | phieu_nhap | M4 | Chứng từ tăng tồn |
| 19 | chi_tiet_phieu_nhap | M4 | Chi tiết SKU và giá nhập |
| 20 | phieu_xuat | M4 | Chứng từ giảm tồn |
| 21 | chi_tiet_phieu_xuat | M4 | Chi tiết SKU và giá vốn xuất |
| 22 | phieu_kiem_ke | M4 | Phiếu kiểm đếm và duyệt |
| 23 | chi_tiet_kiem_ke | M4 | Chênh lệch kiểm đếm theo SKU |
| 24 | van_don | M4 | Vận đơn bán hàng hoặc đổi hàng |
| 25 | giao_dich_thanh_toan | M5 | Khoản thu, khoản hoàn và đối soát |
| 26 | khoan_phai_thu | M5 | Nợ đã ghi nhận của đơn mua chịu |
| 27 | but_toan_ghi_nhan | M5 | Doanh thu, giảm trừ và giá vốn |
| 28 | chi_phi | M5 | Chi phí hoạt động và tổn thất |
| 29 | yeu_cau_huy_tra | M6 | Yêu cầu hủy, trả, đổi |
| 30 | chi_tiet_yeu_cau | M6 | Số lượng nhận và phân loại |
| 31 | de_nghi_hoan_tien | M6 | Đề nghị duyệt hoàn tiền |

## 5.3. Sơ đồ thực thể liên kết (ERD)

ERD được chia hai hình theo hai cụm của biểu đồ lớp, dùng ký pháp chân chim; DON_HANG, BIEN_THE, NHAN_VIEN, KHACH_HANG và CHI_TIET_DON_HANG xuất hiện ở cả hai hình để nối hai cụm.

![Hình 5.1. ERD cụm Người dùng – Sản phẩm – Đơn hàng](bieu-do/hinh-5-01-erd-cum-nguoi-dung-san-pham-don-hang.png)

**Hình 5.1. ***ERD cụm Người dùng – Sản phẩm – Đơn hàng*

![Hình 5.2. ERD cụm Kho – Giao hàng – Tài chính – Hậu bán hàng (a: các quan hệ nghiệp vụ)](bieu-do/hinh-5-02-a-erd-cum-kho-giao-hang-tai-chinh-hau-ban-hang-a-cac-quan-he-nghiep-vu.png)

**Hình 5.2. ERD cụm Kho – Giao hàng – Tài chính – Hậu bán hàng (a: các quan hệ nghiệp vụ)**

![Hình 5.2. ERD cụm Kho – Giao hàng – Tài chính – Hậu bán hàng (b: các vai trò nhân viên)](bieu-do/hinh-5-02-b-erd-cum-kho-giao-hang-tai-chinh-hau-ban-hang-b-cac-vai-tro-nhan-vien.png)

**Hình 5.2. ERD cụm Kho – Giao hàng – Tài chính – Hậu bán hàng (b: các vai trò nhân viên)**

## 5.4. Chi tiết các bảng và cột

### 5.4.1. Nhóm tài khoản và khách hàng

**Bảng 5.4. ***Chi tiết bảng – nhóm tài khoản và khách hàng*

| **Cột** | **Kiểu** | **Ràng buộc** | **Mô tả** |
| --- | --- | --- | --- |
| **Bảng nguoi_dung – Tài khoản và thông tin xác thực** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| ten_dang_nhap | VARCHAR(100) | UNIQUE, NOT NULL |  |
| mat_khau_bam | VARCHAR(255) | NOT NULL | Không lưu mật khẩu rõ |
| ho_ten | VARCHAR(150) | NOT NULL |  |
| email | VARCHAR(150) | UNIQUE |  |
| so_dien_thoai | VARCHAR(20) | UNIQUE |  |
| trang_thai | VARCHAR(20) | CHECK (HOAT_DONG, BI_KHOA) |  |
| so_lan_sai | INT | NOT NULL, DEFAULT 0 | Số lần đăng nhập sai liên tiếp |
| khoa_den | DATETIME | NULL | Hết khóa tạm |
| created_at, updated_at | DATETIME | NOT NULL |  |
| **Bảng khach_hang – Hồ sơ khách hàng và hạng hiện tại** |  |  |  |
| id | INT | PK, FK, NOT NULL → nguoi_dung.id | Khóa chung với người dùng |
| ma_khach_hang | VARCHAR(20) | UNIQUE, NOT NULL | Ví dụ KH-00125 |
| ten_cua_hang | VARCHAR(150) | NOT NULL |  |
| ma_so_thue | VARCHAR(20) | NULL |  |
| dia_chi | VARCHAR(255) | NOT NULL | Địa chỉ nhận hàng mặc định |
| hang_khach_hang_id | INT | FK, NOT NULL | Hạng hiện tại, mặc định Đồng |
| ngay_xet_hang | DATE | NULL | Lần xét hạng gần nhất |
| **Bảng nhan_vien – Hồ sơ nhân viên và vai trò** |  |  |  |
| id | INT | PK, FK, NOT NULL → nguoi_dung.id |  |
| ma_nhan_vien | VARCHAR(20) | UNIQUE |  |
| vai_tro | VARCHAR(20) | NOT NULL, CHECK | BAN_HANG, KHO, KE_TOAN, QUAN_TRI |
| **Bảng hang_khach_hang – Danh mục Đồng, Bạc, Vàng** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| ma_hang | VARCHAR(10) | UNIQUE | DONG, BAC, VANG |
| ten_hang | VARCHAR(30) | NOT NULL |  |
| **Bảng chinh_sach_hang – Phiên bản ngưỡng và quyền lợi hạng** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| hang_khach_hang_id | INT | FK, NOT NULL |  |
| nguong_tu | DECIMAL(15,0) | NOT NULL, ≥ 0 | Doanh số 12 tháng từ |
| nguong_den | DECIMAL(15,0) | NULL | NULL = không giới hạn |
| ty_le_chiet_khau | DECIMAL(5,2) | CHECK 0–100 | Phần trăm |
| han_muc | DECIMAL(15,0) | NOT NULL, ≥ 0 |  |
| so_ngay_no | INT | NOT NULL, ≥ 0 | 0 = trả trước |
| ngay_hieu_luc | DATE | NOT NULL |  |
| **Bảng lich_su_hang – Lịch sử đổi hạng** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| khach_hang_id | INT | FK, NOT NULL |  |
| hang_cu_id, hang_moi_id | INT | FK, NOT NULL → hang_khach_hang.id |  |
| thoi_diem | DATETIME | NOT NULL |  |
| ly_do | VARCHAR(255) | NULL |  |
| nguoi_thuc_hien_id | INT | NULL, FK → nguoi_dung.id | Rỗng khi xét tự động |

### 5.4.2. Nhóm sản phẩm và giá

**Bảng 5.5. ***Chi tiết bảng – nhóm sản phẩm và giá*

| **Cột** | **Kiểu** | **Ràng buộc** | **Mô tả** |
| --- | --- | --- | --- |
| **Bảng danh_muc – Phân loại sản phẩm** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| ma_danh_muc | VARCHAR(20) | UNIQUE |  |
| ten_danh_muc | VARCHAR(100) | NOT NULL |  |
| trang_thai | VARCHAR(20) | NOT NULL |  |
| **Bảng san_pham – Mẫu quần áo và MOQ** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| ma_san_pham | VARCHAR(20) | UNIQUE |  |
| ten_san_pham | VARCHAR(150) | NOT NULL |  |
| danh_muc_id | INT | FK, NOT NULL |  |
| moq | INT | CHECK > 0 | Bản sao để hiển thị; kiểm tra MOQ dùng bậc thấp nhất của phiên bản giá hiệu lực |
| mo_ta | TEXT | NULL |  |
| trang_thai | VARCHAR(15) | CHECK (DANG_BAN, NGUNG_BAN) |  |
| duong_dan_anh | VARCHAR(255) | NULL | Thư mục ảnh sản phẩm trên kho lưu trữ tệp; ảnh không lưu trong CSDL |
| **Bảng bien_the – SKU theo màu và kích thước** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| san_pham_id | INT | FK, NOT NULL |  |
| sku | VARCHAR(30) | UNIQUE |  |
| mau_sac | VARCHAR(30) | NOT NULL |  |
| kich_thuoc | VARCHAR(10) | NOT NULL | UNIQUE (san_pham_id, mau_sac, kich_thuoc) |
| trang_thai | VARCHAR(15) | CHECK |  |
| **Bảng bac_gia_si – Đơn giá theo tổng lượng sản phẩm** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| san_pham_id | INT | FK, NOT NULL |  |
| so_luong_tu | INT | NOT NULL, CHECK > 0 |  |
| so_luong_den | INT | NULL; CHECK ≥ so_luong_tu | NULL = không giới hạn |
| don_gia | DECIMAL(15,0) | CHECK > 0 |  |
| ngay_hieu_luc | DATE | NOT NULL | Không chồng lấn trong cùng ngày hiệu lực |
| **Bảng ton_kho – Tồn thực tế, tồn giữ, giá vốn của SKU** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| bien_the_id | INT | FK, NOT NULL, UNIQUE |  |
| ton_thuc_te | INT | NOT NULL, ≥ 0 |  |
| ton_da_giu | INT | NOT NULL, ≥ 0 | CHECK ton_da_giu ≤ ton_thuc_te |
| gia_von_binh_quan | DECIMAL(15,2) | NOT NULL |  |
| updated_at | DATETIME | NOT NULL |  |

### 5.4.3. Nhóm bán hàng

**Bảng 5.6. ***Chi tiết bảng – nhóm bán hàng*

| **Cột** | **Kiểu** | **Ràng buộc** | **Mô tả** |
| --- | --- | --- | --- |
| **Bảng gio_hang – Giỏ hiện tại của khách** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| khach_hang_id | INT | FK, UNIQUE, NOT NULL |  |
| updated_at | DATETIME | NOT NULL |  |
| **Bảng dong_gio_hang – SKU và số lượng trong giỏ** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| gio_hang_id | INT | FK, NOT NULL |  |
| bien_the_id | INT | FK, NOT NULL | UNIQUE (gio_hang_id, bien_the_id) |
| so_luong | INT | CHECK > 0 |  |
| **Bảng don_hang – Đơn bán và bản chụp giá, chính sách** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| ma_don | VARCHAR(20) | UNIQUE |  |
| khach_hang_id | INT | FK, NOT NULL |  |
| hinh_thuc_tt | VARCHAR(10) | CHECK (TRA_TRUOC, MUA_CHIU) | Không đổi sau khi tạo |
| trang_thai | VARCHAR(25) | CHECK theo 9 mã |  |
| trang_thai_tt | VARCHAR(20) | CHECK (CHUA_THU, THU_MOT_PHAN, DA_THU_DU, DA_HOAN_MOT_PHAN, DA_HOAN) |  |
| ten_nguoi_nhan, sdt_nhan, dia_chi_nhan | VARCHAR | NOT NULL |  |
| ma_hang_ap_dung | VARCHAR(10) | NOT NULL | Bản chụp hạng |
| ty_le_chiet_khau | DECIMAL(5,2) | NOT NULL |  |
| so_ngay_no | INT | NOT NULL |  |
| tien_hang, tien_chiet_khau, phi_van_chuyen, tong_thanh_toan | DECIMAL(15,0) | NOT NULL, ≥ 0 | tong = tien_hang − ck + phí |
| han_giu_hang | DATETIME | NULL | Chỉ đơn trả trước |
| ly_do_ngoai_le | VARCHAR(30) | NULL, CHECK (QUA_HAN_GIU, THIEU_HANG_KHI_XUAT, DA_TT_THIEU_HANG) | QUA_HAN_GIU, THIEU_HANG_KHI_XUAT, DA_TT_THIEU_HANG |
| so_lan_giu_lai | INT | NOT NULL, DEFAULT 0, CHECK 0–1 | BR08 |
| ngay_vao_ngoai_le | DATETIME | NULL | Mốc tính 72 giờ của đợt ngoại lệ hiện tại; đặt về NULL khi NV giữ lại |
| ngay_giao_thanh_cong | DATETIME | NULL | Mốc BR14 |
| created_at | DATETIME | NOT NULL |  |
| **Bảng chi_tiet_don_hang – Biến thể, số lượng, đơn giá đã chốt** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| don_hang_id | INT | FK, NOT NULL |  |
| bien_the_id | INT | FK, NOT NULL | UNIQUE (don_hang_id, bien_the_id) |
| so_luong | INT | CHECK > 0 |  |
| don_gia_si | DECIMAL(15,0) | NOT NULL | Bản chụp |
| thanh_tien | DECIMAL(15,0) | NOT NULL |  |
| **Bảng giu_hang – Số lượng SKU giữ theo đơn** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| don_hang_id | INT | NULL, FK | Giữ cho đơn bán |
| yeu_cau_huy_tra_id | INT | NULL, FK | Giữ hàng thay thế cho yêu cầu đổi; đúng một trong hai FK khác NULL |
| bien_the_id | INT | FK, NOT NULL | Chỉ mục duy nhất có điều kiện: UNIQUE (don_hang_id, bien_the_id) và UNIQUE (yeu_cau_huy_tra_id, bien_the_id) chỉ trên các bản ghi trang_thai = DANG_GIU |
| so_luong | INT | CHECK > 0 |  |
| trang_thai | VARCHAR(15) | CHECK (DANG_GIU, DA_XUAT, DA_GIAI_PHONG) |  |
| het_han_luc | DATETIME | NULL | NULL = không có hạn (mua chịu, đã thu đủ, hàng thay thế) |
| **Bảng lich_su_trang_thai_don – Nhật ký trạng thái đơn** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| don_hang_id | INT | FK, NOT NULL |  |
| trang_thai_cu, trang_thai_moi | VARCHAR(25) |  |  |
| ly_do | VARCHAR(255) | NULL |  |
| nguoi_thuc_hien_id | INT | NULL, FK → nguoi_dung.id |  |
| thoi_diem | DATETIME | NOT NULL | Chỉ thêm, không sửa |

### 5.4.4. Nhóm kho và giao hàng

**Bảng 5.7. ***Chi tiết bảng – nhóm kho và giao hàng*

| **Cột** | **Kiểu** | **Ràng buộc** | **Mô tả** |
| --- | --- | --- | --- |
| **Bảng phieu_nhap – Chứng từ tăng tồn** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| ma_phieu | VARCHAR(20) | UNIQUE |  |
| loai | VARCHAR(20) | CHECK (THANH_PHAM, HOAN_NHAP, HANG_TRA, DIEU_CHINH_TANG) |  |
| ngay_nhap | DATETIME | NOT NULL |  |
| nhan_vien_id | INT | FK, NOT NULL |  |
| yeu_cau_huy_tra_id | INT | NULL, FK | Khi nhập lại hàng trả |
| phieu_xuat_goc_id | INT | NULL, FK → phieu_xuat.id | Bắt buộc khi loai = HOAN_NHAP hoặc HANG_TRA; giá vốn nhập lại lấy theo phiếu xuất gốc |
| trang_thai | VARCHAR(15) | CHECK (NHAP, DA_XAC_NHAN) | Chỉ phiếu đã xác nhận làm thay đổi tồn và vào báo cáo |
| ngay_xac_nhan | DATETIME | NULL | Mốc dùng cho báo cáo tồn tại ngày chốt |
| **Bảng chi_tiet_phieu_nhap – Chi tiết SKU và giá nhập** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| phieu_nhap_id | INT | FK, NOT NULL |  |
| bien_the_id | INT | FK, NOT NULL |  |
| so_luong | INT | CHECK ≥ 0 | Số lượng nhập tồn (phần Đạt với hàng trả, hàng hoàn) |
| gia_von_don_vi | DECIMAL(15,2) | CHECK > 0 |  |
| so_luong_loi | INT | NOT NULL, DEFAULT 0 | Lỗi SX hoặc hỏng; không nhập tồn |
| so_luong_khong_nhan | INT | NOT NULL, DEFAULT 0 |  |
| gia_von_binh_quan_sau | DECIMAL(15,2) | NOT NULL | Giá vốn bình quân của SKU sau dòng nhập; dùng cho báo cáo quá khứ |
| **Bảng phieu_xuat – Chứng từ giảm tồn** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| ma_phieu | VARCHAR(20) | UNIQUE |  |
| loai | VARCHAR(20) | CHECK (BAN_HANG, DOI_HANG, DIEU_CHINH_GIAM) |  |
| don_hang_id | INT | NULL, FK | UNIQUE khi loai = BAN_HANG |
| yeu_cau_huy_tra_id | INT | NULL, FK | Khi xuất đổi |
| ngay_xuat | DATETIME | NOT NULL |  |
| tong_gia_von | DECIMAL(15,0) | NOT NULL |  |
| nhan_vien_id | INT | FK, NOT NULL |  |
| trang_thai | VARCHAR(15) | CHECK (NHAP, DA_XAC_NHAN) | Chỉ phiếu đã xác nhận làm thay đổi tồn và vào báo cáo |
| ngay_xac_nhan | DATETIME | NULL | Mốc dùng cho báo cáo tồn tại ngày chốt |
| **Bảng chi_tiet_phieu_xuat – Chi tiết SKU và giá vốn xuất** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| phieu_xuat_id | INT | FK, NOT NULL |  |
| bien_the_id | INT | FK, NOT NULL |  |
| so_luong | INT | CHECK > 0 |  |
| gia_von_don_vi | DECIMAL(15,2) | NOT NULL | Chốt tại thời điểm xuất |
| **Bảng phieu_kiem_ke – Phiếu kiểm đếm và duyệt** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| ma_phieu | VARCHAR(20) | UNIQUE |  |
| trang_thai | VARCHAR(15) | CHECK (NHAP, CHO_DUYET, DA_DUYET, TU_CHOI) |  |
| nguoi_lap_id | INT | FK, NOT NULL → nhan_vien.id |  |
| nguoi_duyet_id | INT | NULL, FK → nhan_vien.id | CHECK khác nguoi_lap_id |
| created_at | DATETIME | NOT NULL |  |
| **Bảng chi_tiet_kiem_ke – Chênh lệch kiểm đếm theo SKU** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| phieu_kiem_ke_id | INT | FK, NOT NULL |  |
| bien_the_id | INT | FK, NOT NULL |  |
| ton_so_sach | INT | NOT NULL |  |
| ton_thuc_dem | INT | NOT NULL, ≥ 0 | Chênh lệch là giá trị suy diễn |
| **Bảng van_don – Vận đơn bán hàng hoặc đổi hàng** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| ma_van_don | VARCHAR(40) | UNIQUE |  |
| don_hang_id | INT | NULL, FK, UNIQUE | Vận đơn chính; mỗi đơn tối đa một vận đơn chính |
| yeu_cau_huy_tra_id | INT | NULL, FK | Vận đơn đổi; đúng một trong hai FK khác NULL |
| don_vi_van_chuyen | VARCHAR(50) | NOT NULL |  |
| trang_thai | VARCHAR(20) | CHECK |  |
| ngay_ban_giao, ngay_giao_thanh_cong | DATETIME | NULL |  |

### 5.4.5. Nhóm tài chính

**Bảng 5.8. ***Chi tiết bảng – nhóm tài chính*

| **Cột** | **Kiểu** | **Ràng buộc** | **Mô tả** |
| --- | --- | --- | --- |
| **Bảng giao_dich_thanh_toan – Khoản thu, khoản hoàn và đối soát** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| ma_tham_chieu | VARCHAR(50) | UNIQUE | Chống ghi trùng |
| loai | VARCHAR(5) | CHECK (THU, HOAN) |  |
| phuong_thuc | VARCHAR(15) | CHECK (ONLINE, CHUYEN_KHOAN, TIEN_MAT) |  |
| so_tien | DECIMAL(15,0) | CHECK > 0 |  |
| trang_thai | VARCHAR(15) | CHECK (KHOI_TAO, CHO_XAC_MINH, CAN_DOI_SOAT, THANH_CONG, THAT_BAI) |  |
| don_hang_id | INT | NULL, FK |  |
| khoan_phai_thu_id | INT | NULL, FK |  |
| de_nghi_hoan_tien_id | INT | NULL, FK | Đúng một trong ba FK khác NULL |
| giao_dich_goc_id | INT | NULL, FK → giao_dich_thanh_toan.id | Bắt buộc với loai = HOAN: khoản thu được hoàn |
| chung_tu | VARCHAR(255) | NULL |  |
| nguoi_xac_nhan_id | INT | NULL, FK → nhan_vien.id |  |
| thoi_diem | DATETIME | NOT NULL |  |
| **Bảng khoan_phai_thu – Nợ đã ghi nhận của đơn mua chịu** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| don_hang_id | INT | FK, NOT NULL, UNIQUE |  |
| khach_hang_id | INT | FK, NOT NULL |  |
| so_tien_goc | DECIMAL(15,0) | NOT NULL |  |
| so_du | DECIMAL(15,0) | CHECK 0 ≤ so_du ≤ so_tien_goc |  |
| ngay_ghi_nhan, ngay_den_han | DATE | NOT NULL |  |
| trang_thai | VARCHAR(15) | CHECK (CHUA_DEN_HAN, QUA_HAN, TAT_TOAN) |  |
| **Bảng but_toan_ghi_nhan – Doanh thu, giảm trừ và giá vốn** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| don_hang_id | INT | FK, NOT NULL |  |
| yeu_cau_huy_tra_id | INT | NULL, FK | Bắt buộc với TRA_HANG, DOI_HANG; NULL với BAN_HANG |
| loai | VARCHAR(10) | CHECK (BAN_HANG, TRA_HANG, DOI_HANG) | Một BAN_HANG mỗi đơn |
| ngay_ghi_nhan | DATE | NOT NULL |  |
| doanh_thu, chiet_khau, hang_tra_lai, gia_von | DECIMAL(15,0) | NOT NULL | Quy ước dấu ở mục 5.5 |
| giam_cong_no | DECIMAL(15,0) | NOT NULL, DEFAULT 0 | Phần TRA_HANG thực trừ vào khoản phải thu; ≤ số dư lúc ghi |
| **Bảng chi_phi – Chi phí hoạt động và tổn thất** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| loai_chi_phi | VARCHAR(20) | CHECK |  |
| so_tien | DECIMAL(15,0) | CHECK > 0 |  |
| ngay_phat_sinh | DATE | NOT NULL |  |
| mo_ta | VARCHAR(255) | NULL |  |
| chung_tu | VARCHAR(255) | NULL |  |
| nhan_vien_id | INT | FK, NOT NULL | Người ghi |
| phieu_kiem_ke_id | INT | NULL, FK; UNIQUE khi HAO_HUT | Chi phí hao hụt tự sinh |
| yeu_cau_huy_tra_id | INT | NULL, FK | Yêu cầu liên quan (một yêu cầu có thể có nhiều dòng nếu nhận hàng nhiều đợt) |
| phieu_nhap_id | INT | NULL, FK; UNIQUE khi HANG_HONG | Mỗi phiếu nhập hàng trả, hàng hoàn tối đa một dòng chi phí hàng hỏng |

### 5.4.6. Nhóm hậu bán hàng

**Bảng 5.9. ***Chi tiết bảng – nhóm hậu bán hàng*

| **Cột** | **Kiểu** | **Ràng buộc** | **Mô tả** |
| --- | --- | --- | --- |
| **Bảng yeu_cau_huy_tra – Yêu cầu hủy, trả, đổi** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| ma_yeu_cau | VARCHAR(20) | UNIQUE |  |
| don_hang_id | INT | FK, NOT NULL |  |
| loai | VARCHAR(5) | CHECK (HUY, TRA, DOI) |  |
| ly_do | VARCHAR(255) | NOT NULL |  |
| trang_thai | VARCHAR(15) | CHECK theo 8 mã |  |
| nguoi_xu_ly_id | INT | NULL, FK → nhan_vien.id |  |
| duong_dan_anh_bang_chung | VARCHAR(255) | NULL | Thư mục ảnh khách gửi kèm yêu cầu trả, đổi |
| created_at | DATETIME | NOT NULL |  |
| **Bảng chi_tiet_yeu_cau – Số lượng nhận và phân loại** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| yeu_cau_huy_tra_id | INT | FK, NOT NULL |  |
| chi_tiet_don_hang_id | INT | FK, NOT NULL | Dòng gốc |
| so_luong_yeu_cau | INT | CHECK > 0 | ≤ số đã mua − số đã trả |
| so_luong_dat, so_luong_loi_sx, so_luong_khong_nhan | INT | ≥ 0 | Tổng ≤ so_luong_yeu_cau |
| gia_von_don_vi | DECIMAL(15,2) | NULL; NOT NULL khi đã kiểm hàng | Giá vốn gốc của SKU, lấy từ chi_tiet_phieu_xuat của đơn |
| bien_the_doi_id | INT | NULL, FK → bien_the.id | Khi đổi hàng |
| **Bảng de_nghi_hoan_tien – Đề nghị duyệt hoàn tiền** |  |  |  |
| id | INT | PK, tự tăng | Khóa chính |
| don_hang_id | INT | FK, NOT NULL |  |
| yeu_cau_huy_tra_id | INT | NULL, FK | NULL khi hoàn do ngoại lệ, giao thất bại |
| nguon_phat_sinh | VARCHAR(15) | CHECK (NGOAI_LE, GIAO_THAT_BAI, HUY_DON, TRA_HANG, DOI_HANG, THU_SAU_HUY) | Nguồn phát sinh đề nghị |
| so_tien | DECIMAL(15,0) | CHECK > 0 |  |
| trang_thai | VARCHAR(15) | CHECK (CHO_DUYET, DA_DUYET, DA_HOAN, TU_CHOI) |  |
| nguoi_lap_id | INT | FK, NOT NULL → nhan_vien.id | Người lập đề nghị |
| nguoi_duyet_id | INT | NULL, FK → nhan_vien.id; ≠ nguoi_lap_id | Kế toán duyệt |
| created_at | DATETIME | NOT NULL |  |
| ngay_duyet | DATETIME | NULL |  |

## 5.5. Khóa và ràng buộc toàn vẹn

### 5.5.1. Khóa chính và khóa ngoại

Mọi bảng dùng khóa chính id tự tăng, trừ khach_hang và nhan_vien dùng khóa chính chung với nguoi_dung. Bảng dưới liệt kê các khóa ngoại cần lưu ý.

**Bảng 5.10. ***Danh sách khóa ngoại*

| **Bảng** | **Cột khóa ngoại** | **Tham chiếu** | **Tính bắt buộc** |
| --- | --- | --- | --- |
| khach_hang | hang_khach_hang_id | hang_khach_hang.id | Bắt buộc |
| chinh_sach_hang | hang_khach_hang_id | hang_khach_hang.id | Bắt buộc |
| lich_su_hang | khach_hang_id | khach_hang.id | Bắt buộc |
| lich_su_hang | hang_cu_id, hang_moi_id | hang_khach_hang.id | Bắt buộc |
| lich_su_hang | nguoi_thuc_hien_id | nguoi_dung.id | Có thể NULL |
| san_pham | danh_muc_id | danh_muc.id | Bắt buộc |
| bien_the | san_pham_id | san_pham.id | Bắt buộc |
| bac_gia_si | san_pham_id | san_pham.id | Bắt buộc |
| ton_kho | bien_the_id | bien_the.id | Bắt buộc |
| gio_hang | khach_hang_id | khach_hang.id | Bắt buộc |
| dong_gio_hang | gio_hang_id | gio_hang.id | Bắt buộc |
| dong_gio_hang | bien_the_id | bien_the.id | Bắt buộc |
| don_hang | khach_hang_id | khach_hang.id | Bắt buộc |
| chi_tiet_don_hang | don_hang_id | don_hang.id | Bắt buộc |
| chi_tiet_don_hang | bien_the_id | bien_the.id | Bắt buộc |
| giu_hang | don_hang_id | don_hang.id | Có thể NULL |
| giu_hang | yeu_cau_huy_tra_id | yeu_cau_huy_tra.id | Có thể NULL |
| giu_hang | bien_the_id | bien_the.id | Bắt buộc |
| lich_su_trang_thai_don | don_hang_id | don_hang.id | Bắt buộc |
| lich_su_trang_thai_don | nguoi_thuc_hien_id | nguoi_dung.id | Có thể NULL |
| phieu_nhap | nhan_vien_id | nhan_vien.id | Bắt buộc |
| phieu_nhap | yeu_cau_huy_tra_id | yeu_cau_huy_tra.id | Có thể NULL |
| phieu_nhap | phieu_xuat_goc_id | phieu_xuat.id | Có thể NULL |
| chi_tiet_phieu_nhap | phieu_nhap_id | phieu_nhap.id | Bắt buộc |
| chi_tiet_phieu_nhap | bien_the_id | bien_the.id | Bắt buộc |
| phieu_xuat | don_hang_id | don_hang.id | Có thể NULL |
| phieu_xuat | yeu_cau_huy_tra_id | yeu_cau_huy_tra.id | Có thể NULL |
| phieu_xuat | nhan_vien_id | nhan_vien.id | Bắt buộc |
| chi_tiet_phieu_xuat | phieu_xuat_id | phieu_xuat.id | Bắt buộc |
| chi_tiet_phieu_xuat | bien_the_id | bien_the.id | Bắt buộc |
| phieu_kiem_ke | nguoi_lap_id | nhan_vien.id | Bắt buộc |
| phieu_kiem_ke | nguoi_duyet_id | nhan_vien.id | Có thể NULL |
| chi_tiet_kiem_ke | phieu_kiem_ke_id | phieu_kiem_ke.id | Bắt buộc |
| chi_tiet_kiem_ke | bien_the_id | bien_the.id | Bắt buộc |
| van_don | don_hang_id | don_hang.id | Có thể NULL |
| van_don | yeu_cau_huy_tra_id | yeu_cau_huy_tra.id | Có thể NULL |
| giao_dich_thanh_toan | don_hang_id | don_hang.id | Có thể NULL |
| giao_dich_thanh_toan | khoan_phai_thu_id | khoan_phai_thu.id | Có thể NULL |
| giao_dich_thanh_toan | de_nghi_hoan_tien_id | de_nghi_hoan_tien.id | Có thể NULL |
| giao_dich_thanh_toan | giao_dich_goc_id | giao_dich_thanh_toan.id | Có thể NULL |
| giao_dich_thanh_toan | nguoi_xac_nhan_id | nhan_vien.id | Có thể NULL |
| khoan_phai_thu | don_hang_id | don_hang.id | Bắt buộc |
| khoan_phai_thu | khach_hang_id | khach_hang.id | Bắt buộc |
| but_toan_ghi_nhan | don_hang_id | don_hang.id | Bắt buộc |
| but_toan_ghi_nhan | yeu_cau_huy_tra_id | yeu_cau_huy_tra.id | Có thể NULL |
| chi_phi | nhan_vien_id | nhan_vien.id | Bắt buộc |
| chi_phi | phieu_kiem_ke_id | phieu_kiem_ke.id | Có thể NULL |
| chi_phi | yeu_cau_huy_tra_id | yeu_cau_huy_tra.id | Có thể NULL |
| chi_phi | phieu_nhap_id | phieu_nhap.id | Có thể NULL |
| yeu_cau_huy_tra | don_hang_id | don_hang.id | Bắt buộc |
| yeu_cau_huy_tra | nguoi_xu_ly_id | nhan_vien.id | Có thể NULL |
| chi_tiet_yeu_cau | yeu_cau_huy_tra_id | yeu_cau_huy_tra.id | Bắt buộc |
| chi_tiet_yeu_cau | chi_tiet_don_hang_id | chi_tiet_don_hang.id | Bắt buộc |
| chi_tiet_yeu_cau | bien_the_doi_id | bien_the.id | Có thể NULL |
| de_nghi_hoan_tien | don_hang_id | don_hang.id | Bắt buộc |
| de_nghi_hoan_tien | yeu_cau_huy_tra_id | yeu_cau_huy_tra.id | Có thể NULL |
| de_nghi_hoan_tien | nguoi_lap_id | nhan_vien.id | Bắt buộc |
| de_nghi_hoan_tien | nguoi_duyet_id | nhan_vien.id; | Có thể NULL |

### 5.5.2. Ràng buộc UNIQUE, CHECK và quy ước dữ liệu

**Bảng 5.11. ***Các ràng buộc toàn vẹn quan trọng*

| **Ràng buộc** | **Ý nghĩa** |
| --- | --- |
| **ton_kho: CHECK 0 ≤ ton_da_giu ≤ ton_thuc_te** | Tồn khả dụng không âm (BR07) |
| **Khóa chính: mọi bảng có id tự tăng; khach_hang.id và nhan_vien.id vừa là PK vừa là FK → nguoi_dung.id** | Mỗi bản ghi xác định duy nhất; kế thừa dùng chung khóa |
| **bac_gia_si: CHECK so_luong_den ≥ so_luong_tu; UNIQUE (san_pham_id, ngay_hieu_luc, so_luong_tu)** | Mỗi bậc là một khoảng hợp lệ và không trùng điểm bắt đầu; riêng việc các khoảng không chồng lấn được kiểm tra ở mục 5.5.3 (BR02) |
| **don_hang: CHECK so_lan_giu_lai ≤ 1** | Đơn chưa thanh toán chỉ được giữ lại một lần (BR08) |
| **chi_phi: UNIQUE (phieu_nhap_id) khi HANG_HONG** | Mỗi phiếu nhập hàng trả, hàng hoàn tối đa một dòng chi phí hàng hỏng; hỗ trợ nhận hàng nhiều đợt |
| **giu_hang: đúng một trong don_hang_id, yeu_cau_huy_tra_id khác NULL; UNIQUE (don_hang_id, bien_the_id) và UNIQUE (yeu_cau_huy_tra_id, bien_the_id) chỉ trên bản ghi DANG_GIU (chỉ mục duy nhất có điều kiện)** | Mỗi SKU có tối đa một lượng đang giữ; giữ lại sau khi giải phóng tạo bản ghi mới, bản ghi cũ giữ làm lịch sử |
| **giao_dich_thanh_toan: HOAN có de_nghi_hoan_tien_id và giao_dich_goc_id NOT NULL; giao dịch gốc là THU; THU không gắn đề nghị hoàn** | Mỗi HOAN thuộc đúng một đề nghị và một khoản thu gốc; không tạo khoản hoàn ngoài đề nghị. |
| **bien_the: UNIQUE (san_pham_id, mau_sac, kich_thuoc)** | Không trùng tổ hợp biến thể |
| **chi_tiet_don_hang: UNIQUE (don_hang_id, bien_the_id)** | Mỗi SKU một dòng trong đơn |
| **phieu_xuat: UNIQUE (don_hang_id) khi loai = BAN_HANG** | Xuất nguyên đơn một lần (BR09) |
| **giao_dich_thanh_toan: UNIQUE (ma_tham_chieu); đúng một trong ba khóa ngoại khác NULL** | Chống ghi trùng; mỗi giao dịch có đúng một đối tượng (BR13) |
| **khoan_phai_thu: UNIQUE (don_hang_id); 0 ≤ so_du ≤ so_tien_goc** | Một khoản phải thu mỗi đơn |
| **van_don: đúng một trong don_hang_id, yeu_cau_huy_tra_id khác NULL; UNIQUE (don_hang_id)** | Phân biệt vận đơn chính và vận đơn đổi; mỗi đơn tối đa một vận đơn chính (BR12) |
| **phieu_nhap: loai = HOAN_NHAP thì phieu_xuat_goc_id NOT NULL** | Hàng hoàn nhập theo đúng giá vốn của phiếu xuất gốc (BR10) |
| **de_nghi_hoan_tien: nguoi_duyet_id ≠ nguoi_lap_id** | Tách nhiệm khi hoàn tiền |
| **phieu_kiem_ke: nguoi_duyet_id ≠ nguoi_lap_id** | Tách nhiệm (BR11) |
| **chi_tiet_yeu_cau: tổng ba số lượng phân loại ≤ so_luong_yeu_cau** | Không nhận quá số yêu cầu |
| **but_toan_ghi_nhan: một dòng BAN_HANG mỗi đơn** | Ghi nhận doanh thu một lần (BR14) |
| **but_toan_ghi_nhan: UNIQUE (yeu_cau_huy_tra_id, loai) khi loai IN (TRA_HANG, DOI_HANG); FK yêu cầu NOT NULL với hai loại này** | Mỗi yêu cầu chốt tối đa một TRA_HANG và một DOI_HANG; chống chốt, giảm công nợ hoặc ghi giá vốn lặp. |

Quy ước sổ ghi nhận: dòng BAN_HANG có doanh_thu là tiền hàng trước chiết khấu, chiet_khau dương, hang_tra_lai bằng 0 và gia_von dương. Dòng TRA_HANG có doanh_thu và chiet_khau bằng 0, hang_tra_lai là tiền hàng sau chiết khấu của lượng trả được chấp nhận và gia_von là số đảo âm tương ứng. Phần Lỗi SX không làm thay đổi bút toán: chi phí hàng hỏng được ghi ở bảng chi_phi (loại HANG_HONG), không ghi vào but_toan_ghi_nhan, nên báo cáo kết quả kinh doanh tính nó vào chi phí kinh doanh chứ không vào giá vốn. Dòng DOI_HANG được ghi lúc xuất hàng đổi, chỉ có gia_von = Σ (giá vốn hàng mới − giá vốn gốc của hàng cũ được chấp nhận đổi), áp dụng cho cả hàng cũ Đạt và Lỗi SX; các cột tiền khác bằng 0. Cột giam_cong_no của dòng TRA_HANG lưu phần thực trừ vào khoản phải thu.

Ví dụ kiểm chứng (một áo, giá vốn gốc 70, giá vốn áo mới 75, giá bán 100). Khi bán, BAN_HANG ghi giá vốn 70.

**Bảng 5.12. ***Ví dụ số cho đổi hàng và đổi hàng giao thất bại*

| **Tình huống** | **Bút toán và chi phí** | **Tồn kho** | **Tổng giá vốn + chi phí hỏng** |
| --- | --- | --- | --- |
| Đổi, áo cũ Đạt | DOI_HANG: gia_von +5 | Áo cũ nhập lại 70; áo mới xuất 75 | 70 + 5 = 75 (đúng giá vốn áo khách đang giữ) |
| Đổi, áo cũ Lỗi SX | DOI_HANG: gia_von +5; chi phí hàng hỏng 70 | Áo cũ không nhập tồn; áo mới xuất 75 | 70 + 5 + 70 = 145 = 75 (áo mới) + 70 (áo hỏng) |
| Đổi (áo cũ Đạt) rồi giao đổi thất bại, khách không nhận | Thêm TRA_HANG: hang_tra_lai 100, gia_von −75 | Áo mới nhập lại theo phiếu xuất đổi 75 | 70 + 5 − 75 = 0; doanh thu thuần 0 |
| Đổi (áo cũ Lỗi SX) rồi giao đổi thất bại | Như trên; chi phí hỏng 70 giữ nguyên | Áo mới nhập lại 75 | Giá vốn 0; chi phí hỏng 70 (tổn thất thật của áo lỗi) |

Như vậy DOI_HANG chỉ thay giá vốn áo cũ bằng giá vốn áo mới; phần áo cũ bị hủy được ghi một lần duy nhất ở chi phí hàng hỏng, không bị giữ lại trong giá vốn và không tính trùng.

### 5.5.3. Kiểm soát toàn vẹn cho các nghiệp vụ trọng yếu

Các ràng buộc ở mục 5.5.1–5.5.2 là lớp bảo vệ cuối cùng trong cơ sở dữ liệu. Với các nghiệp vụ dễ sai khi có nhiều yêu cầu cùng lúc, tầng nghiệp vụ còn dùng giao dịch dữ liệu và khóa bản ghi như bảng dưới.

**Bảng 5.13. ***Cơ chế bảo đảm toàn vẹn cho các nghiệp vụ trọng yếu*

| **Nghiệp vụ** | **Ràng buộc trong CSDL** | **Xử lý ở tầng nghiệp vụ** |
| --- | --- | --- |
| Chống ghi nhận thanh toán trùng và thu vượt | UNIQUE (giao_dich_thanh_toan.ma_tham_chieu) chỉ chặn ghi hai lần cùng một mã; CHECK so_tien > 0; CHECK đúng một trong ba khóa ngoại khác NULL; CHECK 0 ≤ khoan_phai_thu.so_du ≤ so_tien_goc | Khóa đơn hoặc khoản phải thu trong cùng giao dịch, kiểm tra lại mã tham chiếu và số còn phải thu. Đơn còn hiệu lực và khoản phải thu chỉ nhận số tiền không vượt phần còn thiếu. Riêng tiền thực nhận của đơn Đã hủy vẫn ghi một lần theo chứng từ, đưa vào Tiền chờ hoàn, không khôi phục đơn và không chạy giữ hàng. Mã đã ghi thành công trả kết quả cũ. |
| Bậc giá không chồng lấn | CHECK so_luong_tu > 0 và (so_luong_den IS NULL hoặc so_luong_den ≥ so_luong_tu); UNIQUE (san_pham_id, ngay_hieu_luc, so_luong_tu). UNIQUE trên điểm bắt đầu không đủ ngăn hai khoảng chồng lấn (ví dụ 50–199 và 100–299) | Kiểm tra toàn bộ khoảng: trong một giao dịch đã khóa bản ghi san_pham, bậc mới [a, b] (b rỗng là vô hạn) bị từ chối nếu đã có bậc [a′, b′] cùng san_pham_id và ngay_hieu_luc thỏa a ≤ b′ và a′ ≤ b. Đồng thời kiểm tra bậc đầu bằng MOQ, các bậc liên tục, chỉ bậc cuối có so_luong_den rỗng. Với PostgreSQL có thể thay bằng ràng buộc EXCLUDE trên int4range(so_luong_tu, so_luong_den, '[]'). |
| Tồn kho khi nhiều khách đặt đồng thời | CHECK 0 ≤ ton_da_giu ≤ ton_thuc_te; UNIQUE (ton_kho.bien_the_id); UNIQUE (giu_hang.don_hang_id, bien_the_id) trên các bản ghi DANG_GIU. CHECK chỉ chặn khi một lệnh cập nhật làm tồn vượt giới hạn, không điều phối hai giao dịch đọc cùng một số tồn | Ngăn đặt vượt bằng khóa: SELECT … FOR UPDATE trên ton_kho theo thứ tự bien_the_id tăng dần (tránh khóa chết), kiểm tra rồi tăng ton_da_giu trong cùng giao dịch; hoặc cập nhật có điều kiện UPDATE ton_kho SET ton_da_giu = ton_da_giu + :sl WHERE bien_the_id = :id AND ton_thuc_te − ton_da_giu ≥ :sl, 0 dòng cập nhật nghĩa là thiếu hàng và toàn bộ giao dịch bị hoàn tác. |
| Ghi nhận doanh thu một lần cho một đơn | UNIQUE (but_toan_ghi_nhan.don_hang_id) với loai = BAN_HANG (chỉ mục duy nhất có điều kiện; MySQL dùng cột sinh); UNIQUE (khoan_phai_thu.don_hang_id) | Chuyển trạng thái có điều kiện: UPDATE don_hang SET trang_thai = HOAN_THANH WHERE id = ? AND trang_thai = DANG_GIAO. Chỉ khi cập nhật được một dòng mới ghi bút toán và khoản phải thu, nên webhook gửi lặp không ghi lần hai; nếu vẫn chen được, chỉ mục duy nhất làm giao dịch thứ hai thất bại. |
| Chi phí hàng hỏng, hao hụt không trùng | UNIQUE (chi_phi.phieu_nhap_id) với loai_chi_phi = HANG_HONG; UNIQUE (chi_phi.phieu_kiem_ke_id) với loai_chi_phi = HAO_HUT; chi_tiet_phieu_nhap.gia_von_don_vi lưu giá vốn gốc từng SKU | Chi phí hàng hỏng của một phiếu = Σ so_luong_loi × gia_von_don_vi của các dòng phiếu nhập đó, ghi trong cùng giao dịch xác nhận phiếu; phiếu đã xác nhận không xác nhận lại được nên không sinh dòng thứ hai. |
| Tách nhiệm lập – duyệt | CHECK nguoi_duyet_id ≠ nguoi_lap_id trên phieu_kiem_ke và de_nghi_hoan_tien | Kiểm tra thêm vai trò KE_TOAN của người duyệt. |
| Chốt trả, đổi một lần | UNIQUE (but_toan_ghi_nhan.yeu_cau_huy_tra_id, loai) cho TRA_HANG, DOI_HANG; FK yêu cầu bắt buộc với hai loại. | Khóa yêu cầu, kiểm tra đã nhận đủ hoặc đã đóng phần thiếu theo UC14 và chưa có bút toán cùng loại. Ghi bút toán, giảm nợ và nghĩa vụ hoàn trong một giao dịch. Thao tác lặp trả kết quả đã chốt; tồn và HANG_HONG của từng phiếu không ghi lại. |
| Giới hạn nghĩa vụ và thực hiện hoàn | HOAN bắt buộc gắn đề nghị và THU gốc; mã tham chiếu duy nhất. | Tính tổng đề nghị Chờ duyệt, Đã duyệt, Đã hoàn của đơn đúng một lần; không cộng HOAN của chúng lần nữa. Tổng không vượt thu hợp lệ và nghĩa vụ của yêu cầu. Khi tạo HOAN, khóa đơn, đề nghị, khoản thu gốc; tổng thành công và đang xử lý cộng lần mới không vượt từng giới hạn. Chỉ thử lại sau khi xác nhận lần trước thất bại. |

### 5.5.4. Thuộc tính dẫn xuất không lưu thành cột

**Bảng 5.14. ***Thuộc tính dẫn xuất và cách tính*

| **Thuộc tính** | **Cách tính** |
| --- | --- |
| **Tồn khả dụng** | ton_kho.ton_thuc_te − ton_kho.ton_da_giu |
| **Dư nợ của khách** | Tổng khoan_phai_thu.so_du của khách |
| **Cam kết mua chịu** | Tổng don_hang.tong_thanh_toan với hinh_thuc_tt = MUA_CHIU, trạng thái khác HOAN_THANH và DA_HUY |
| **Hạn mức còn khả dụng** | chinh_sach_hang.han_muc − dư nợ − cam kết |
| **Chênh lệch kiểm kê** | ton_thuc_dem − ton_so_sach; hai số được chốt trong cùng lượt tạm dừng di chuyển của SKU. Khi duyệt, cộng chênh lệch vào tồn hiện tại. |
| **Đã thu của đơn trả trước** | Σ so_tien của giao_dich_thanh_toan loại THU, Thành công, theo don_hang_id; còn phải thu = tong_thanh_toan − đã thu |
| **Công nợ tại ngày chốt D** | Σ so_tien_goc (ngay_ghi_nhan ≤ D) − Σ giao dịch THU Thành công có thoi_diem ≤ D − Σ giam_cong_no của bút toán TRA_HANG có ngay ≤ D; tính riêng từng khoản phải thu, chỉ lấy khoản thu có khoan_phai_thu_id của khoản đó và bút toán TRA_HANG của đúng đơn sinh ra khoản đó (UC23.2); kết quả không âm |
| **Tồn tại ngày chốt D** | ton_thuc_te − Σ số lượng phiếu nhập xác nhận sau D + Σ số lượng phiếu xuất xác nhận sau D |
| **Doanh thu thuần** | Σ doanh_thu − Σ chiet_khau − Σ hang_tra_lai của but_toan_ghi_nhan trong kỳ |
| **Lợi nhuận gộp, kết quả kinh doanh** | Doanh thu thuần − Σ gia_von; trừ tiếp Σ chi_phi.so_tien trong kỳ |

### 5.5.5. Chuẩn hóa

Các dạng chuẩn được xét theo [6]. Dạng chuẩn 1NF: mỗi ô chứa một giá trị nguyên tố; biến thể, dòng đơn và dòng chứng từ được tách thành bản ghi riêng. Dạng chuẩn 2NF: với chi_tiet_don_hang, cặp (don_hang_id, bien_the_id) xác định số lượng và đơn giá đã chốt; tên sản phẩm và thuộc tính biến thể nằm ở bảng gốc. Dạng chuẩn 3NF: thông tin hạng và chính sách tách khỏi hồ sơ khách, thông tin sản phẩm tách khỏi đơn. Bản chụp giá, hạng và tổng tiền trên đơn là dữ liệu lịch sử được lưu có chủ đích.

# CHƯƠNG 6. THIẾT KẾ GIAO DIỆN

Chương 6 trình bày quy ước thiết kế, danh mục màn hình và phác thảo giao diện cho từng vai trò. Các hình là phác thảo đề xuất dùng dữ liệu minh họa từ ví dụ xuyên suốt, chưa phải kết quả triển khai.

## 6.1. Quy ước thiết kế giao diện

**Bảng 6.1. ***Quy ước thiết kế giao diện*

| **Nội dung** | **Quy ước** |
| --- | --- |
| **Bố cục** | Thanh trên cùng cố định; khu vực nội bộ có menu trái theo module của vai trò |
| **Màu sắc** | Xanh đậm cho thanh điều hướng, xanh dương cho nút chính; nhãn trạng thái dùng màu xanh lá (đạt), vàng (cảnh báo), đỏ (lỗi, quá hạn) |
| **Trạng thái tiền và tồn** | Luôn hiển thị bằng nhãn rõ ràng, kèm thời điểm cập nhật và lịch sử |
| **Thông báo lỗi** | Đặt ngay tại trường hoặc dòng lỗi, nêu lý do và cách sửa |
| **Nút nguy hiểm** | Hủy đơn, từ chối dùng viền đỏ và yêu cầu xác nhận |
| **Phân quyền** | Màn hình chỉ hiện chức năng của vai trò; tầng nghiệp vụ vẫn kiểm tra quyền |

## 6.2. Danh mục màn hình

**Bảng 6.2. ***Danh mục màn hình của website*

| **Mã** | **Màn hình** | **Vai trò** | **Use Case** | **Module** |
| --- | --- | --- | --- | --- |
| KH-01 | Đăng nhập | Người dùng | UC02 | M1 |
| KH-02 | Danh sách sản phẩm | Khách hàng | UC04 | M3 |
| KH-03 | Chi tiết sản phẩm | Khách hàng | UC05 | M3 |
| KH-04 | Giỏ hàng và đặt hàng | Khách hàng | UC06, UC07 | M3 |
| KH-05 | Đơn hàng và thanh toán | Khách hàng | UC08, UC09 | M3, M5 |
| NB-01 | Hàng đợi bán hàng – đơn ngoại lệ | NV bán hàng | UC12, UC14 | M3, M6 |
| NB-02 | Xuất kho theo đơn | NV kho | UC16 | M4 |
| NB-03 | Công nợ và ghi nhận thu | Kế toán | UC19, UC20 | M5 |
| NB-04 | Chính sách hạng | Quản trị viên | UC27 | M2 |
| NB-05 | Dashboard | Kế toán, Quản trị viên | UC24 | M7 |

## 6.3. Giao diện phía khách hàng

### KH-01 – Đăng nhập (module M1)

Form đăng nhập dùng chung cho mọi vai trò. Thông báo lỗi chung "thông tin không đúng" kèm số lần thử còn lại trước khi khóa tạm.

![Hình 6.1. Giao diện KH-01 – Đăng nhập](bieu-do/hinh-6-01-giao-dien-kh-01-dang-nhap.png)

**Hình 6.1. ***Giao diện KH-01 – Đăng nhập*

### KH-02 – Danh sách sản phẩm (module M3)

Lưới thẻ sản phẩm có ảnh, MOQ, giá bậc thấp nhất và nhãn tình trạng hàng; menu trái lọc theo danh mục, màu, kích thước, khoảng giá.

![Hình 6.2. Giao diện KH-02 – Danh sách sản phẩm](bieu-do/hinh-6-02-giao-dien-kh-02-danh-sach-san-pham.png)

**Hình 6.2. ***Giao diện KH-02 – Danh sách sản phẩm*

### KH-03 – Chi tiết sản phẩm (module M3)

Bảng bậc giá kèm giá sau chiết khấu theo hạng; lưới màu × kích thước để nhập số lượng, tự cộng tổng và báo đạt MOQ trước khi thêm vào giỏ.

![Hình 6.3. Giao diện KH-03 – Chi tiết sản phẩm](bieu-do/hinh-6-03-giao-dien-kh-03-chi-tiet-san-pham.png)

**Hình 6.3. ***Giao diện KH-03 – Chi tiết sản phẩm*

### KH-04 – Giỏ hàng và đặt hàng (module M3)

Giỏ hàng nhóm theo sản phẩm để kiểm tra MOQ; khung phải hiển thị hình thức thanh toán, hạn mức còn khả dụng và bảng tổng tiền theo đúng ví dụ xuyên suốt.

![Hình 6.4. Giao diện KH-04 – Giỏ hàng và đặt hàng](bieu-do/hinh-6-04-giao-dien-kh-04-gio-hang-va-dat-hang.png)

**Hình 6.4. ***Giao diện KH-04 – Giỏ hàng và đặt hàng*

### KH-05 – Đơn hàng và thanh toán (module M3, M5)

Chi tiết đơn với nhãn trạng thái, hạn giữ hàng còn lại, lịch sử trạng thái, giao dịch thanh toán và nút "Thanh toán ngay".

![Hình 6.5. Giao diện KH-05 – Đơn hàng và thanh toán](bieu-do/hinh-6-05-giao-dien-kh-05-don-hang-va-thanh-toan.png)

**Hình 6.5. ***Giao diện KH-05 – Đơn hàng và thanh toán*

## 6.4. Giao diện nội bộ

### NB-01 – Hàng đợi bán hàng – đơn ngoại lệ (module M3, M6)

Thẻ đếm theo lý do ngoại lệ và bảng đơn cần xử lý với tồn khả dụng hiện tại; NV chỉ có hai hành động giữ lại hàng hoặc hủy.

![Hình 6.6. Giao diện NB-01 – Hàng đợi bán hàng – đơn ngoại lệ](bieu-do/hinh-6-06-giao-dien-nb-01-hang-doi-ban-hang-don-ngoai-le.png)

**Hình 6.6. ***Giao diện NB-01 – Hàng đợi bán hàng – đơn ngoại lệ*

### NB-02 – Xuất kho theo đơn (module M4)

Bảng SKU theo đơn và số đã quét; nút xác nhận xuất chỉ mở khi đủ toàn bộ, nếu không phải chọn "Báo thiếu hàng".

![Hình 6.7. Giao diện NB-02 – Xuất kho theo đơn](bieu-do/hinh-6-07-giao-dien-nb-02-xuat-kho-theo-don.png)

**Hình 6.7. ***Giao diện NB-02 – Xuất kho theo đơn*

### NB-03 – Công nợ và ghi nhận thu (module M5)

Thẻ hạn mức, dư nợ, cam kết, hạn mức còn khả dụng; danh sách khoản phải thu theo trạng thái và form ghi thu có mã tham chiếu, chứng từ.

![Hình 6.8. Giao diện NB-03 – Công nợ và ghi nhận thu](bieu-do/hinh-6-08-giao-dien-nb-03-cong-no-va-ghi-nhan-thu.png)

**Hình 6.8. ***Giao diện NB-03 – Công nợ và ghi nhận thu*

### NB-04 – Chính sách hạng (module M2)

Bảng chính sách đang hiệu lực của ba hạng và form tạo phiên bản mới có ngày hiệu lực.

![Hình 6.9. Giao diện NB-04 – Chính sách hạng](bieu-do/hinh-6-09-giao-dien-nb-04-chinh-sach-hang.png)

**Hình 6.9. ***Giao diện NB-04 – Chính sách hạng*

### NB-05 – Dashboard (module M7)

Thẻ chỉ số doanh thu thuần, lợi nhuận gộp, kết quả kinh doanh, dư nợ, giá trị tồn; biểu đồ doanh thu 6 tháng và số đơn theo trạng thái, ghi rõ thời điểm dữ liệu.

![Hình 6.10. Giao diện NB-05 – Dashboard](bieu-do/hinh-6-10-giao-dien-nb-05-dashboard.png)

**Hình 6.10. ***Giao diện NB-05 – Dashboard*

## 6.5. Ánh xạ chức năng tới màn hình

Không phải Use Case nào cũng có màn hình riêng; nhiều chức năng là tab, hộp thoại hoặc tác vụ nền của một màn hình chính.

**Bảng 6.3. ***Ánh xạ Use Case tới màn hình, tab và hộp thoại*

| **Module** | **Use Case** | **Màn hình, tab hoặc hộp thoại** |
| --- | --- | --- |
| M1 | UC01, UC02, UC03 | KH-01 Đăng nhập; liên kết Đăng ký (form); hộp thoại Đổi mật khẩu trong menu tài khoản |
| M1 | UC28 | Trang quản trị: tab Người dùng (danh sách, form tạo, phân quyền) |
| M2 | UC25, UC26 | Trang quản trị: tab Sản phẩm (form sản phẩm, biến thể) và tab Bảng giá (phiên bản, bậc giá) |
| M2 | UC27 | NB-04 Chính sách hạng |
| M3 | UC04, UC05, UC06, UC07 | KH-02, KH-03, KH-04 |
| M3 | UC09 | KH-05 tab Chi tiết đơn, Lịch sử trạng thái |
| M3 | UC12 | NB-01 Hàng đợi bán hàng – đơn ngoại lệ (hộp thoại Giữ lại, Hủy) |
| M4 | UC15, UC16, UC17, UC18, UC29 | NB-02 Xuất kho và các tab Nhập thành phẩm, Nhận hàng trả/hoàn, Kiểm kê, Tra cứu tồn |
| M4 | UC13 | NB-01 tab Giao hàng (tạo vận đơn, xác nhận bàn giao); webhook vận chuyển là tác vụ nền |
| M5 | UC08, UC11 | KH-05 nút Thanh toán ngay; trang Công nợ của khách |
| M5 | UC19, UC20, UC21, UC22 | NB-03 Công nợ và ghi nhận thu, các tab Tiền chờ hoàn – Đề nghị hoàn, Chi phí |
| M6 | UC10 | KH-05 hộp thoại Gửi yêu cầu hủy, trả, đổi |
| M6 | UC14 | NB-01 tab Yêu cầu hủy, trả, đổi (hộp thoại Duyệt, Từ chối, Lập đề nghị hoàn) |
| M7 | UC23, UC23.4, UC24 | NB-05 Dashboard và trang Báo cáo (chọn loại, kỳ, ngày chốt, xuất file) |

## 6.6. Kiểm tra tính nhất quán của giao diện

**Bảng 6.4. ***Kiểm tra tính nhất quán của giao diện*

| **Điểm kiểm tra** | **Quy tắc trên màn hình** |
| --- | --- |
| **MOQ và giá theo bậc** | Gộp lượng biến thể trong cùng sản phẩm; chỉ chốt giá sau xác nhận. |
| **Công nợ** | Hiển thị riêng dư nợ, cam kết, hạn mức còn lại; không cộng cùng đơn hai lần. |
| **Thanh toán và xuất kho** | Đơn trả trước đủ tiền mới sẵn sàng xuất; kho chặn xuất thiếu. |
| **Trả hàng và hoàn tiền** | Yêu cầu được duyệt chưa có nghĩa đã nhập kho hoặc đã hoàn tiền. |
| **Báo cáo** | Thẻ Dashboard cùng kỳ khớp báo cáo; doanh thu không lấy từ tổng đơn mới tạo. |
| **Quyền truy cập** | Màn hình và API cùng kiểm tra vai trò; người lập khác người duyệt khi nghiệp vụ yêu cầu. |

# KẾT LUẬN

Nhóm đã xây dựng mô hình phân tích và thiết kế website quản lý bán sỉ quần áo cho doanh nghiệp tự sản xuất. Phạm vi đi từ nhập thành phẩm đến bán hàng, thu tiền và báo cáo, không đưa quy trình sản xuất vào hệ thống. Bộ yêu cầu gồm 16 quy tắc nghiệp vụ và 29 Use Case chia thành 7 module chức năng, trong đó nhóm báo cáo UC23 được phân rã thành bốn báo cáo chi tiết.

Kết quả thiết kế gồm sơ đồ phân rã chức năng, các biểu đồ Use Case, hoạt động, tuần tự, giao tiếp và trạng thái, mô hình 31 lớp, kiến trúc ba tầng, cơ sở dữ liệu 31 bảng và bộ giao diện đề xuất. Quy trình đặt hàng, giữ và xuất nguyên đơn được liên kết với kiểm soát hạn mức mua chịu. Doanh thu và giá vốn chỉ được ghi nhận khi giao thành công; tiền thu, khoản phải thu và doanh thu được theo dõi riêng.

Giới hạn hiện tại là mô hình chưa có số liệu đo hiệu năng và kết quả tích hợp thực tế. Bước tiếp theo là xây dựng chức năng theo từng module, kiểm thử các tình huống đồng thời và đối soát, rồi tích hợp cổng thanh toán và đơn vị vận chuyển. Hướng mở rộng gồm cập nhật Dashboard theo sự kiện, liên thông quản lý sản xuất và hóa đơn điện tử.

# PHỤ LỤC. TÌNH HUỐNG KIỂM THỬ NGHIỆP VỤ ĐỀ XUẤT

Các tình huống dưới đây là tiêu chí dùng khi hiện thực phần mềm, chưa phải kết quả kiểm thử đã thực hiện.

**Bảng PL.1. ***Tình huống kiểm thử nghiệp vụ*

| **Mã** | **Tình huống** | **Kết quả mong đợi** |
| --- | --- | --- |
| TC01 | Khách đặt 49 áo A khi MOQ của A là 50 | Không tạo đơn; báo sản phẩm A còn thiếu 1 áo. |
| TC02 | Đặt 50 áo A đen và 50 áo A trắng | Cộng gộp thành 100 áo của sản phẩm A; áp dụng bậc giá 100–299. |
| TC03 | Đặt 30 áo A và 30 áo B, cả hai có MOQ 50 | Không cộng chéo giữa hai sản phẩm; cả A và B đều chưa đạt MOQ. |
| TC04 | Khách Bạc đặt đơn theo ví dụ xuyên suốt | Tổng 10.820.000 đ; nghĩa vụ sau đặt 19.320.000 đ; hạn mức còn 680.000 đ. |
| TC05 | Khách có nợ quá hạn chọn mua chịu | Từ chối mua chịu; vẫn cho chọn trả trước. |
| TC06 | Hai khách cùng lúc đặt vượt số tồn của một SKU | Chỉ đơn đến trước được giữ hàng; tồn khả dụng không âm. |
| TC07 | Hai đơn mua chịu của cùng khách gửi đồng thời | Xử lý lần lượt theo khóa hồ sơ tín dụng; không chấp nhận cả hai nếu tổng vượt hạn mức. |
| TC08 | Chính sách hạng thay đổi sau khi khách đã đặt đơn | Đơn cũ giữ nguyên tỷ lệ chiết khấu và thời hạn nợ đã chụp. |
| TC09 | Cổng thanh toán gửi cùng một kết quả hai lần | Chỉ một khoản thu; trạng thái đơn không đổi lần hai. |
| TC10 | Khách chuyển 6 triệu cho đơn trả trước 10 triệu | Đơn ở Thu một phần, chưa được xuất kho; hiển thị còn phải thu 4 triệu. |
| TC11 | Khách đã chuyển 6 triệu cho đơn 10 triệu rồi đơn bị hủy | NV lập đề nghị hoàn 6 triệu; Kế toán khác người lập mới được duyệt. |
| TC12 | Khách thanh toán đủ sau khi đơn đã quá hạn giữ | Tạo bản ghi giữ hàng mới; đủ hàng thì đơn sẵn sàng xuất, thiếu hàng chuyển ngoại lệ. |
| TC13 | Kết quả thanh toán về sau khi đơn đã hủy | Ghi nhận khoản thu, không khôi phục đơn; đơn vào danh sách Tiền chờ hoàn. |
| TC14 | Ghi thu 2 triệu cho khoản phải thu còn 1 triệu | Chặn số tiền vượt số dư; số dư không âm. |
| TC15 | Hoàn qua cổng không nhận được kết quả | Giao dịch HOAN Chờ xác minh; không cho hoàn lại đến khi đối soát xác nhận chưa hoàn. |
| TC16 | Quét thiếu một SKU khi xuất kho | Chặn xuất nguyên đơn; không trừ tồn SKU nào. |
| TC17 | Nhấn xác nhận xuất kho hai lần | Trả phiếu đã có; không trừ tồn lần hai. |
| TC18 | Đơn vị vận chuyển báo giao thành công hai lần | Một bút toán BAN_HANG; một khoản phải thu nếu mua chịu. |
| TC19 | Kiểm kê thiếu hàng đang được giữ cho đơn | Giải phóng phần giữ bị ảnh hưởng trong cùng giao dịch; đơn chuyển ngoại lệ. |
| TC20 | Chốt đếm xong, cho SKU hoạt động lại rồi xuất thêm trước khi duyệt | Cộng chênh lệch vào tồn hiện tại, không ghi đè; duyệt lần hai bị chặn. Không cho di chuyển SKU trong lượt đếm. |
| TC21 | Người lập phiếu kiểm kê tự duyệt | Chặn thao tác theo kiểm soát tách nhiệm. |
| TC22 | Khách trả 10 áo của đơn trong ví dụ xuyên suốt | Giảm tiền hàng 1.067.000 đ; đảo giá vốn 700.000 đ; không hoàn phí vận chuyển. |
| TC23 | Trả hàng trị giá 5 triệu khi khoản phải thu còn 2 triệu | Giảm nợ 2 triệu về 0; NV lập đề nghị hoàn 3 triệu. |
| TC24 | Đổi hàng, áo cũ bị lỗi sản xuất | DOI_HANG +5; chi phí hỏng 70; tổng 145 theo Bảng 5.12. |
| TC25 | Giao hàng đổi thất bại, khách không nhận | Áo mới nhập lại theo phiếu xuất đổi; TRA_HANG đảo giá vốn 75; giảm nợ hoặc lập đề nghị hoàn. |
| TC26 | Khách gửi yêu cầu trả vào ngày thứ 7, NV duyệt ngày thứ 9 | Yêu cầu vẫn hợp lệ vì hạn được xét tại thời điểm gửi. |
| TC27 | Khách mở đơn của khách khác | Từ chối truy cập và ghi nhật ký. |
| TC28 | Lập báo cáo tồn tại một ngày trước khi giá vốn thay đổi | Dùng giá vốn bình quân sau dòng nhập cuối cùng trước ngày chốt. |
| TC29 | Đối chiếu Dashboard với báo cáo cùng kỳ | Các chỉ tiêu cùng kỳ khớp nhau. |
| TC30 | Đã thu 1.000.000 đ; đề nghị A 600.000 đ đã hoàn 400.000 đ; đề nghị B 400.000 đ | Tổng nghĩa vụ A + B = 1.000.000 đ; B hợp lệ. Không cộng lại 400.000 đ HOAN của A. Phần A còn thực hiện tối đa 200.000 đ. |
| TC31 | Nhận trả 10 áo thành hai đợt 4 và 6 áo; giá trả 100.000 đ/áo | Đợt đầu chưa chốt tài chính. Sau đợt hai, TRA_HANG và nghĩa vụ trả = 1.000.000 đ một lần; gọi chốt lại không tăng số tiền. |
| TC32 | Giao hàng đổi thành công hoặc thất bại rồi thu hồi | Thành công không ghi TRA_HANG. Thất bại chưa thu hồi giữ Đang giao hàng đổi; xử lý đủ hàng mới chốt TRA_HANG và nghĩa vụ hoàn nếu có. |
| TC33 | Đơn đã hủy nhận thêm một khoản chuyển tiền có chứng từ hợp lệ | Ghi THU một lần và đưa vào Tiền chờ hoàn; đơn vẫn Đã hủy, không có giữ hàng mới hoặc lệnh Sẵn sàng xuất kho. |
| TC34 | Bắt đầu đếm SKU có 100 áo; yêu cầu xuất 20 áo đến trong lượt đếm | Yêu cầu xuất chờ đến khi chốt số đếm 100. Sau đó xuất 20, tồn còn 80; chênh lệch kiểm kê bằng 0. |

# TÀI LIỆU THAM KHẢO

[1] Trần Đình Quế (2013), Giáo trình Phân tích và thiết kế hệ thống thông tin, Học viện Công nghệ Bưu chính Viễn thông, Hà Nội.

[2] Bộ Tài chính (2025), Thông tư số 99/2025/TT-BTC ngày 27/10/2025 hướng dẫn Chế độ kế toán doanh nghiệp, Điều 9, Điều 31 và các Phụ lục I, II kèm theo.

[3] Object Management Group (2017), OMG Unified Modeling Language (OMG UML), Version 2.5.1.

[4] Fowler, M. (2003), UML Distilled: A Brief Guide to the Standard Object Modeling Language, 3rd ed., Addison-Wesley.

[5] Dennis, A., Wixom, B. H., Tegarden, D. (2015), Systems Analysis and Design: An Object-Oriented Approach with UML, 5th ed., Wiley.

[6] Elmasri, R., Navathe, S. B. (2016), Fundamentals of Database Systems, 7th ed., Pearson.

[7] Laudon, K. C., Laudon, J. P. (2020), Management Information Systems: Managing the Digital Firm, 16th ed., Pearson.

		1

		1

		

		1
