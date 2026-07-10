# -*- coding: utf-8 -*-
# Mở rộng model tai_san để thêm liên kết với phòng họp
from odoo import models, fields


class TaiSanPhongHop(models.Model):
    _inherit = 'quan_ly_tai_san.tai_san'

    phong_id = fields.Many2one(
        'quan_ly_phong_hop.phong_hop',
        string='Phòng họp sở hữu',
        ondelete='set null',
        tracking=True
    )
