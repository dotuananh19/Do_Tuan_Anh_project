# -*- coding: utf-8 -*-
# Mở rộng model nhan_vien để thêm liên kết Telegram
from odoo import models, fields


class NhanVienTelegram(models.Model):
    _inherit = 'nhan_vien'

    telegram_chat_id = fields.Char(
        'Telegram Chat ID',
        help='ID chat Telegram để nhận thông báo đặt phòng. '
             'Dùng lệnh /dangky trong bot để liên kết tự động.'
    )
