# -*- coding: utf-8 -*-
{
    'name': 'Quản Lý Tài Sản',
    'summary': 'Quản lý tài sản công ty - theo dõi trạng thái, lịch sử sử dụng',
    'description': """
        Module Quản Lý Tài Sản:
        - Phân loại tài sản theo danh mục
        - Theo dõi trạng thái: Sẵn sàng / Đang sử dụng / Bảo trì / Hỏng
        - Ghi nhận thông tin: giá trị, ngày mua, nhà cung cấp, bảo hành
        - Tích hợp lịch sử sử dụng với module phòng họp
    """,
    'author': 'Company',
    'category': 'Operations/Assets',
    'version': '15.0.1.0.0',
    'depends': ['base', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'views/loai_tai_san_views.xml',
        'views/tai_san_views.xml',
        'views/menu.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
    'sequence': 10,
}
