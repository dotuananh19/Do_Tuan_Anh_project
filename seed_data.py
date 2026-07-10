#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
import os
import logging
from datetime import datetime, timedelta

# Thiết lập Odoo environment
sys.path.insert(0, '/usr/lib/python3/dist-packages')
import odoo
from odoo import api, SUPERUSER_ID

logging.basicConfig(level=logging.WARNING)
_logger = logging.getLogger('seed')

DB_NAME = 'odoo15_qlphonghop'

odoo.tools.config['db_host'] = 'db'
odoo.tools.config['db_port'] = 5432
odoo.tools.config['db_user'] = 'odoo'
odoo.tools.config['db_password'] = 'odoo'

registry = odoo.registry(DB_NAME)

with registry.cursor() as cr:
    env = api.Environment(cr, SUPERUSER_ID, {})

    print("=" * 60)
    print("  SEED DỮ LIỆU HỆ THỐNG QUẢN LÝ PHÒNG HỌP")
    print("=" * 60)

    # ===================================================
    # 1. NHÂN VIÊN (lấy từ HRM)
    # ===================================================
    print("\n[1/6] Tạo nhân viên...")
    nv_data = [
        ('nguyenvanA',  'Nguyễn Văn',   'An',      '1990-03-15', 'Hà Nội',      'nguyenvana@company.vn',   '0901234501'),
        ('tranThiB',    'Trần Thị',     'Bích',    '1992-07-22', 'Hồ Chí Minh', 'tranthib@company.vn',     '0901234502'),
        ('leVanC',      'Lê Văn',       'Cường',   '1988-11-08', 'Đà Nẵng',     'levanc@company.vn',       '0901234503'),
        ('phamThiD',    'Phạm Thị',     'Dung',    '1995-05-30', 'Hà Nội',      'phamthid@company.vn',     '0901234504'),
        ('hoangVanE',   'Hoàng Văn',    'Em',      '1991-09-18', 'Cần Thơ',     'hoangvane@company.vn',    '0901234505'),
        ('vuThiF',      'Vũ Thị',       'Phương',  '1993-01-25', 'Hải Phòng',   'vuthif@company.vn',       '0901234506'),
        ('dangVanG',    'Đặng Văn',     'Giang',   '1987-06-12', 'Nghệ An',     'dangvang@company.vn',     '0901234507'),
        ('bùiThiH',    'Bùi Thị',      'Hoa',     '1996-12-03', 'Hà Nội',      'buithih@company.vn',      '0901234508'),
        ('doVanI',      'Đỗ Văn',       'Khoa',    '1989-04-20', 'Quảng Ninh',  'dovani@company.vn',       '0901234509'),
        ('nguyenThiJ',  'Nguyễn Thị',   'Lan',     '1994-08-14', 'Hà Nội',      'nguyenthij@company.vn',   '0901234510'),
    ]

    nhan_vien_ids = []
    for ma, ho_ten_dem, ten, ngay_sinh, que_quan, email, sdt in nv_data:
        existing = env['nhan_vien'].search([('ma_dinh_danh', '=', ma)])
        if existing:
            nhan_vien_ids.append(existing[0])
            continue
        nv = env['nhan_vien'].create({
            'ma_dinh_danh': ma,
            'ho_ten_dem': ho_ten_dem,
            'ten': ten,
            'ngay_sinh': ngay_sinh,
            'que_quan': que_quan,
            'email': email,
            'so_dien_thoai': sdt,
        })
        nhan_vien_ids.append(nv)

    print(f"  {len(nhan_vien_ids)} nhân viên")

    # ===================================================
    # 2. LOẠI TÀI SẢN
    # ===================================================
    print("\n[2/6] Tạo loại tài sản...")
    loai_data = [
        ('THIET_BI_CHIEU', 'Thiết bị chiếu'),
        ('MAY_TINH',       'Máy tính & Laptop'),
        ('AM_THANH',       'Âm thanh & Micro'),
        ('NOI_THAT',       'Nội thất phòng họp'),
        ('MANG_LUOI',      'Mạng & Kết nối'),
    ]
    loai_ids = {}
    for ma, ten in loai_data:
        existing = env['quan_ly_tai_san.loai_tai_san'].search([('ma_loai', '=', ma)])
        if existing:
            loai_ids[ma] = existing[0]
            continue
        loai = env['quan_ly_tai_san.loai_tai_san'].create({
            'ma_loai': ma,
            'ten_loai': ten,
        })
        loai_ids[ma] = loai

    print(f"  {len(loai_ids)} loại tài sản")

    # ===================================================
    # 3. PHÒNG HỌP
    # ===================================================
    print("\n[3/6] Tạo phòng họp...")
    phong_data = [
        ('P01', 'Phòng Sáng Tạo',   'Tầng 1 - Khu A', 10,
         'Phòng họp nhỏ, phù hợp nhóm làm việc',
         'Máy chiếu, bảng trắng, điều hoà, WiFi'),
        ('P02', 'Phòng Hội Đồng',   'Tầng 2 - Khu A', 20,
         'Phòng họp lớn dành cho ban lãnh đạo',
         'Màn hình LED 85 inch, hội nghị truyền hình, điều hoà, WiFi cao tốc'),
        ('P03', 'Phòng Đào Tạo',    'Tầng 3 - Khu B', 30,
         'Phòng đào tạo và hội thảo nội bộ',
         'Máy chiếu, bảng thông minh, micro không dây, điều hoà'),
        ('P04', 'Phòng Brainstorm', 'Tầng 1 - Khu B', 8,
         'Phòng nhỏ cho buổi brainstorm sáng tạo',
         'Bảng trắng lớn, bút dạ, điều hoà'),
        ('P05', 'Phòng VIP',        'Tầng 4 - Khu A', 15,
         'Phòng họp cao cấp dành cho đối tác',
         'Màn hình 75 inch, camera hội nghị Logitech, micro Jabra, điều hoà 2 chiều'),
        ('P06', 'Phòng Dự Án',      'Tầng 2 - Khu B', 12,
         'Phòng làm việc dự án và scrum daily',
         'Màn hình dual, bảng Kanban, điều hoà'),
    ]

    phong_ids = {}
    for ma, ten, vi_tri, so_cho, mo_ta, thiet_bi in phong_data:
        existing = env['quan_ly_phong_hop.phong_hop'].search([('ma_phong', '=', ma)])
        if existing:
            phong_ids[ma] = existing[0]
            continue
        phong = env['quan_ly_phong_hop.phong_hop'].create({
            'ma_phong': ma,
            'ten_phong': ten,
            'vi_tri': vi_tri,
            'so_cho': so_cho,
            'mo_ta': mo_ta,
            'trang_thiet_bi': thiet_bi,
            'trang_thai': 'trong',
        })
        phong_ids[ma] = phong

    print(f"  {len(phong_ids)} phòng họp")

    # ===================================================
    # 4. TÀI SẢN
    # ===================================================
    print("\n[4/6] Tạo tài sản...")
    tai_san_data = [
        # (ma, ten, loai, gia_tri, ngay_mua, ncc, bao_hanh, phong, trang_thai)
        ('TS001', 'Máy chiếu Epson EB-X49',      'THIET_BI_CHIEU', 15000000, '2023-01-15', 'Epson VN',     '2025-01-15', 'P01', 'san_sang'),
        ('TS002', 'Máy chiếu Optoma HD28HDR',    'THIET_BI_CHIEU', 22000000, '2022-06-10', 'Optoma VN',    '2024-06-10', 'P03', 'san_sang'),
        ('TS003', 'Màn hình LED Samsung 85 inch','THIET_BI_CHIEU', 85000000, '2023-03-20', 'Samsung VN',   '2026-03-20', 'P02', 'san_sang'),
        ('TS004', 'Màn hình LG 75 inch',         'THIET_BI_CHIEU', 65000000, '2023-08-05', 'LG Việt Nam',  '2026-08-05', 'P05', 'san_sang'),
        ('TS005', 'Laptop Dell XPS 15',           'MAY_TINH',       35000000, '2023-05-12', 'Dell VN',      '2025-05-12', 'P02', 'san_sang'),
        ('TS006', 'Laptop MacBook Pro M2',        'MAY_TINH',       48000000, '2023-09-01', 'Apple VN',     '2025-09-01', 'P05', 'san_sang'),
        ('TS007', 'Máy tính để bàn HP ProDesk',  'MAY_TINH',       18000000, '2022-11-20', 'HP VN',        '2024-11-20', 'P06', 'san_sang'),
        ('TS008', 'Micro không dây Shure SM58',  'AM_THANH',        8500000, '2022-04-18', 'Shure VN',     '2024-04-18', 'P03', 'san_sang'),
        ('TS009', 'Bộ hội nghị Jabra PanaCast',  'AM_THANH',       25000000, '2023-07-15', 'Jabra VN',     '2026-07-15', 'P05', 'san_sang'),
        ('TS010', 'Loa Bluetooth JBL Eon615',    'AM_THANH',        6500000, '2022-09-30', 'JBL VN',       '2024-09-30', 'P03', 'san_sang'),
        ('TS011', 'Bàn họp 8 chỗ',              'NOI_THAT',        12000000, '2021-06-01', 'Nội thất HN',  None,         'P01', 'san_sang'),
        ('TS012', 'Bàn họp 20 chỗ dài',         'NOI_THAT',        45000000, '2021-06-01', 'Nội thất HN',  None,         'P02', 'san_sang'),
        ('TS013', 'Ghế họp xoay cao cấp (bộ 20)','NOI_THAT',       60000000, '2021-07-15', 'Hòa Phát',     None,         'P02', 'san_sang'),
        ('TS014', 'Bảng trắng từ 1.2x2.4m',     'NOI_THAT',        3200000, '2022-02-10', 'Việt Tiến',    None,         'P04', 'san_sang'),
        ('TS015', 'Bảng thông minh Samsung Flip','NOI_THAT',       55000000, '2023-04-22', 'Samsung VN',   '2026-04-22', 'P03', 'san_sang'),
        ('TS016', 'Router WiFi Cisco Meraki',    'MANG_LUOI',       18000000, '2022-08-05', 'Cisco VN',     '2025-08-05', 'P02', 'san_sang'),
        ('TS017', 'Switch TP-Link 24 cổng',      'MANG_LUOI',        4500000, '2022-03-15', 'TP-Link VN',   '2025-03-15', 'P06', 'san_sang'),
        ('TS018', 'Camera hội nghị Logitech C930','THIET_BI_CHIEU',  3800000, '2023-01-08', 'Logitech VN',  '2025-01-08', 'P05', 'san_sang'),
        ('TS019', 'Máy chiếu Epson EB-2250U',    'THIET_BI_CHIEU', 32000000, '2022-10-20', 'Epson VN',     '2024-10-20', None,  'bao_tri'),
        ('TS020', 'Micro Rode Wireless GO II',   'AM_THANH',        9500000, '2023-02-28', 'Rode VN',      '2025-02-28', 'P01', 'san_sang'),
    ]

    ts_ids = {}
    for ma, ten, loai_ma, gia_tri, ngay_mua, ncc, bao_hanh, phong_ma, tt in tai_san_data:
        existing = env['quan_ly_tai_san.tai_san'].search([('ma_tai_san', '=', ma)])
        if existing:
            ts_ids[ma] = existing[0]
            continue
        vals = {
            'ma_tai_san': ma,
            'ten_tai_san': ten,
            'loai_tai_san_id': loai_ids[loai_ma].id,
            'gia_tri': gia_tri,
            'ngay_mua': ngay_mua,
            'don_vi_cung_cap': ncc,
            'trang_thai': tt,
            'ghi_chu': f'Tài sản được quản lý bởi phòng IT',
        }
        if bao_hanh:
            vals['bao_hanh_den'] = bao_hanh
        if phong_ma and phong_ma in phong_ids:
            vals['phong_id'] = phong_ids[phong_ma].id
        ts = env['quan_ly_tai_san.tai_san'].create(vals)
        ts_ids[ma] = ts

    print(f"  {len(ts_ids)} tài sản")

    # ===================================================
    # 5. ĐẶT PHÒNG
    # ===================================================
    print("\n[5/6] Tạo lịch đặt phòng...")
    now = datetime.now()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)

    # Helper để tính datetime
    def dt(delta_days, hour, minute=0):
        return today + timedelta(days=delta_days, hours=hour, minutes=minute)

    bookings = [
        # Quá khứ - đã kết thúc
        {
            'ten_cuoc_hop': 'Họp tổng kết Q2/2026',
            'nhan_vien_id': nhan_vien_ids[0].id,
            'phong_id': phong_ids['P02'].id,
            'ngay_gio_bat_dau': dt(-7, 9),
            'ngay_gio_ket_thuc': dt(-7, 11),
            'muc_dich': 'Tổng kết kết quả kinh doanh quý 2 và đề ra mục tiêu Q3',
            'trang_thai': 'ket_thuc',
        },
        {
            'ten_cuoc_hop': 'Đào tạo kỹ năng mềm',
            'nhan_vien_id': nhan_vien_ids[2].id,
            'phong_id': phong_ids['P03'].id,
            'ngay_gio_bat_dau': dt(-5, 8, 30),
            'ngay_gio_ket_thuc': dt(-5, 17),
            'muc_dich': 'Khóa đào tạo kỹ năng giao tiếp và làm việc nhóm',
            'trang_thai': 'ket_thuc',
        },
        {
            'ten_cuoc_hop': 'Review sản phẩm Sprint 12',
            'nhan_vien_id': nhan_vien_ids[4].id,
            'phong_id': phong_ids['P06'].id,
            'ngay_gio_bat_dau': dt(-3, 14),
            'ngay_gio_ket_thuc': dt(-3, 16),
            'muc_dich': 'Demo và review kết quả sprint 12',
            'trang_thai': 'ket_thuc',
        },
        {
            'ten_cuoc_hop': 'Phỏng vấn ứng viên Senior Dev',
            'nhan_vien_id': nhan_vien_ids[1].id,
            'phong_id': phong_ids['P05'].id,
            'ngay_gio_bat_dau': dt(-2, 10),
            'ngay_gio_ket_thuc': dt(-2, 11, 30),
            'muc_dich': 'Phỏng vấn kỹ thuật vòng 2',
            'trang_thai': 'ket_thuc',
        },
        {
            'ten_cuoc_hop': 'Brainstorm chiến lược marketing',
            'nhan_vien_id': nhan_vien_ids[3].id,
            'phong_id': phong_ids['P04'].id,
            'ngay_gio_bat_dau': dt(-1, 15),
            'ngay_gio_ket_thuc': dt(-1, 17),
            'muc_dich': 'Lên ý tưởng chiến dịch marketing cho Q3',
            'trang_thai': 'ket_thuc',
        },
        # Hôm nay - đã xác nhận / đang họp
        {
            'ten_cuoc_hop': 'Daily Standup - Nhóm Dev',
            'nhan_vien_id': nhan_vien_ids[4].id,
            'phong_id': phong_ids['P06'].id,
            'ngay_gio_bat_dau': dt(0, 9),
            'ngay_gio_ket_thuc': dt(0, 9, 30),
            'muc_dich': 'Daily scrum meeting nhóm phát triển phần mềm',
            'trang_thai': 'ket_thuc',
        },
        {
            'ten_cuoc_hop': 'Họp ban giám đốc',
            'nhan_vien_id': nhan_vien_ids[0].id,
            'phong_id': phong_ids['P02'].id,
            'ngay_gio_bat_dau': dt(0, 14),
            'ngay_gio_ket_thuc': dt(0, 16),
            'muc_dich': 'Họp định kỳ ban lãnh đạo - phương hướng 6 tháng cuối năm',
            'trang_thai': 'xac_nhan',
        },
        {
            'ten_cuoc_hop': 'Workshop UX Design',
            'nhan_vien_id': nhan_vien_ids[3].id,
            'phong_id': phong_ids['P03'].id,
            'ngay_gio_bat_dau': dt(0, 13, 30),
            'ngay_gio_ket_thuc': dt(0, 17),
            'muc_dich': 'Workshop thiết kế trải nghiệm người dùng sản phẩm mới',
            'trang_thai': 'xac_nhan',
        },
        # Tương lai - đã xác nhận
        {
            'ten_cuoc_hop': 'Họp kế hoạch Q3/2026',
            'nhan_vien_id': nhan_vien_ids[0].id,
            'phong_id': phong_ids['P02'].id,
            'ngay_gio_bat_dau': dt(1, 9),
            'ngay_gio_ket_thuc': dt(1, 11),
            'muc_dich': 'Lập kế hoạch kinh doanh quý 3 năm 2026',
            'trang_thai': 'xac_nhan',
        },
        {
            'ten_cuoc_hop': 'Thuyết trình dự án cho đối tác Nhật',
            'nhan_vien_id': nhan_vien_ids[1].id,
            'phong_id': phong_ids['P05'].id,
            'ngay_gio_bat_dau': dt(1, 14),
            'ngay_gio_ket_thuc': dt(1, 16, 30),
            'muc_dich': 'Demo sản phẩm và đàm phán hợp đồng với đối tác Nhật Bản',
            'trang_thai': 'xac_nhan',
        },
        {
            'ten_cuoc_hop': 'Sprint Planning - Sprint 13',
            'nhan_vien_id': nhan_vien_ids[4].id,
            'phong_id': phong_ids['P06'].id,
            'ngay_gio_bat_dau': dt(2, 9),
            'ngay_gio_ket_thuc': dt(2, 11),
            'muc_dich': 'Lên kế hoạch sprint 13, phân chia task cho team',
            'trang_thai': 'xac_nhan',
        },
        {
            'ten_cuoc_hop': 'Tập huấn hệ thống ERP mới',
            'nhan_vien_id': nhan_vien_ids[2].id,
            'phong_id': phong_ids['P03'].id,
            'ngay_gio_bat_dau': dt(3, 8),
            'ngay_gio_ket_thuc': dt(3, 17),
            'muc_dich': 'Đào tạo toàn bộ nhân viên sử dụng hệ thống ERP Odoo',
            'trang_thai': 'xac_nhan',
        },
        {
            'ten_cuoc_hop': 'Họp nhóm sáng tạo nội dung',
            'nhan_vien_id': nhan_vien_ids[5].id,
            'phong_id': phong_ids['P04'].id,
            'ngay_gio_bat_dau': dt(4, 10),
            'ngay_gio_ket_thuc': dt(4, 12),
            'muc_dich': 'Lên ý tưởng nội dung mạng xã hội tháng 7',
            'trang_thai': 'xac_nhan',
        },
        # Nháp
        {
            'ten_cuoc_hop': 'Họp tổng kết dự án Alpha',
            'nhan_vien_id': nhan_vien_ids[6].id,
            'phong_id': phong_ids['P01'].id,
            'ngay_gio_bat_dau': dt(5, 15),
            'ngay_gio_ket_thuc': dt(5, 17),
            'muc_dich': 'Tổng kết và rút kinh nghiệm sau khi go-live dự án Alpha',
            'trang_thai': 'nhap',
        },
        {
            'ten_cuoc_hop': 'Phỏng vấn thực tập sinh kỳ 2/2026',
            'nhan_vien_id': nhan_vien_ids[1].id,
            'phong_id': phong_ids['P01'].id,
            'ngay_gio_bat_dau': dt(7, 13),
            'ngay_gio_ket_thuc': dt(7, 17),
            'muc_dich': 'Vòng phỏng vấn thực tập sinh đợt 2 năm 2026',
            'trang_thai': 'nhap',
        },
    ]

    dat_phong_list = []
    for i, booking in enumerate(bookings):
        existing = env['quan_ly_phong_hop.dat_phong'].search([
            ('ten_cuoc_hop', '=', booking['ten_cuoc_hop'])
        ])
        if existing:
            dat_phong_list.append(existing[0])
            continue

        trang_thai_target = booking.pop('trang_thai')

        # Tạo ở trạng thái nhập trước
        booking['trang_thai'] = 'nhap'
        dp = env['quan_ly_phong_hop.dat_phong'].create(booking)

        # Chuyển trạng thái phù hợp
        if trang_thai_target in ('xac_nhan', 'dang_hop', 'ket_thuc'):
            dp.action_xac_nhan()
        if trang_thai_target in ('dang_hop', 'ket_thuc'):
            dp.action_bat_dau_hop()
        if trang_thai_target == 'ket_thuc':
            dp.action_ket_thuc_hop()

        dat_phong_list.append(dp)

    print(f"  {len(dat_phong_list)} đặt phòng")

    # ===================================================
    # 6. THÀNH VIÊN THAM DỰ
    # ===================================================
    print("\n[6/6] Thêm thành viên tham dự...")
    for i, dp in enumerate(dat_phong_list[:8]):
        # Thêm 2-4 thành viên cho mỗi buổi họp
        thanh_vien = nhan_vien_ids[i+1:i+4] if i+4 <= len(nhan_vien_ids) else nhan_vien_ids[1:3]
        try:
            dp.write({'thanh_vien_ids': [(4, nv.id) for nv in thanh_vien]})
        except Exception:
            pass

    print("  Thành viên tham dự")

    print(f" Đăng nhập: admin / admin")
    print()

    cr.commit()
    print(" Đã commit vào database.")
