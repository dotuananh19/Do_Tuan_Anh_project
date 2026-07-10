# -*- coding: utf-8 -*-
{
    'name': 'Quản Lý Phòng Họp',
    'summary': 'Đặt phòng họp, tích hợp HRM và Telegram bot',
    'description': """
        Module Quản Lý Phòng Họp:
        - Nhân viên đặt phòng từ hồ sơ HRM
        - Kiểm tra tự động phòng trống theo khung giờ
        - Tự động tạo lịch sử đặt phòng khi xác nhận
        - Ghi nhận tài sản đi kèm khi đặt phòng
        - Cập nhật trạng thái phòng/tài sản khi kết thúc
        - Tích hợp Telegram Bot thông báo và đặt phòng
    """,
    'author': 'Company',
    'category': 'Operations/Meeting',
    'version': '15.0.1.0.0',
    'depends': ['base', 'mail', 'nhan_su', 'quan_ly_tai_san'],
    'data': [
        'security/ir.model.access.csv',
        'data/ir_sequence.xml',
        'data/ir_cron.xml',
        'views/phong_hop_views.xml',
        'views/dat_phong_views.xml',
        'views/su_dung_tai_san_views.xml',
        'views/nhan_vien_views.xml',
        'views/menu.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
    'sequence': 11,
}
