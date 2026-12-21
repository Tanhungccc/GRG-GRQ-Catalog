# Đối chiếu bổ sung SIMBAD

Trạng thái trực tuyến SERVICE_ERROR. Không đọc được log gốc casda_p5_simbad_tap_44.json trong workspace. Các phép thử mới độc lập với ảnh chụp. CDS và u-strasbg trả HTML 404, CfA trả 504 sau 60,7 s, IDIA trả 503 (upstream timeout). Xem https://cds.unistra.fr/ và bản lưu cds.html ngày cập nhật 07/12/2026. CfA được CDS ghi có dữ liệu đến 14/10/2026. probe.py chỉ kiểm tra M31 công khai, yêu cầu QUERY_STATUS=OK và có M31. Chỉ dùng khi cần kiểm tra dịch vụ đã hồi phục. Không tự truy vấn dữ liệu nghiên cứu.

Kết quả dự phòng SNAPSHOT_ONLY. Bản Parquet của phanerozoic/SIMBAD, bên thứ ba ghi thu từ CfA ngày 28/10/2026. Ngày thu không phải ngày cập nhật dữ liệu. URL cố định và SHA-256 trong offline_log.json. Kiểm tra SHA-256 theo LFS và số dòng khớp mô tả, không xác thực độc lập toàn bộ nội dung so với CDS. Nguồn CDS/SIMBAD, ODbL 1.0 theo trang bộ dữ liệu, xem readme.md. This research has made use of the SIMBAD database, operated at CDS, Strasbourg, France.

hosts.csv lấy từ audit/nearest.csv và summary44.csv. Giữ nguyên z_csv để phát hiện sai khác, kể cả J234258. Không gửi các tọa độ đi. Đối chiếu hình cầu ICRS theo vị trí host danh định với basic, không hiệu chỉnh chuyển động riêng. 22.163.492 dòng, 72.910 thiếu hoặc sai tọa độ. Tách hai đối chứng M31 và PKS. 220 số đếm khớp giữa KD-tree trên vector đơn vị và lọc declination kết hợp khoảng cách góc. Hai thuật toán dùng cùng dữ liệu. 5″ chỉ là ngưỡng sàng lọc. 120″ là vùng tìm rộng để so với VizieR. Không coi mọi kết quả là đối ứng vật lý, nguồn khổng lồ hay công bố GRG trước đây. Đây là bảng basic, chưa rà hết ident, otypes, has_ref hay thư mục tài liệu.

offline_summary.csv có 44 dòng. main_id là mục gần nhất trong 120″, cần xem sep_as và status. offline_candidates.csv có toàn bộ 133 đối tượng. 23 vị trí có ít nhất một mục trong 5″, 38 trong 120″. Không gộp hai bảng đỏ dịch. Không ghi đè kết quả TAP.

Ưu tiên rà soát
- J034021.6−311352, [BPM2022] J0340−3113 cách 2,087″. Đã xác nhận Bhukta, Pal & Mondal, DOI 10.1093/mnras/stac447, arXiv:2006.07219v2, bảng 1 dòng 10a. Đã biết hình thái ứng viên chữ X. A1/A2 188,2/126,5 arcsec, không ghi z hay D. Kiểm tra riêng tính mới của phân loại giant, bổ sung trích dẫn.
- B4_1, QSO cách 1,209″ có z=3,316317 trong bản lưu (2017A&A...597A..79P), so DR16Q 0,880 và zPipe 0,885701. Kiểm tra phổ và cờ chất lượng trước khi chốt. #29 là ClG gần vị trí, không lấy redshift cụm thay cho phổ thiên hà. J234258 có z=0,817 gần phổ 2QZ 0,8157, khác CSV 0,964.
- Khi TAP phục hồi, truy vấn lại nếu được phép, giữ nguyên các cờ lỗi cho đến khi đã kiểm tra phản hồi, lưu riêng các lần chạy.

Chạy trong thư mục giải nén với Python 3.12 trên Linux bằng sh reproduce.sh. Script tải bảng công khai khoảng 943 MB nếu chưa có, không gửi danh sách nguồn. Chạy tiếp env/bin/python check_counts.py. Nếu đã có bảng và môi trường, chỉ cần env/bin/python offline.py rồi env/bin/python check_counts.py. Kết quả tái chạy ghi đè các CSV offline, hãy dùng thư mục riêng. Tệp Parquet và môi trường ảo không đóng trong zip.
