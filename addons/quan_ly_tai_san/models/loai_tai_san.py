# -*- coding: utf-8 -*-
from odoo import models, fields, api


class LoaiTaiSan(models.Model):
    _name = 'quan_ly_tai_san.loai_tai_san'
    _description = 'Loại tài sản'
    _rec_name = 'ten_loai'
    _order = 'ten_loai asc'

    ten_loai = fields.Char('Tên loại tài sản', required=True)
    ma_loai = fields.Char('Mã loại')
    mo_ta = fields.Text('Mô tả')
    tai_san_ids = fields.One2many(
        'quan_ly_tai_san.tai_san', 'loai_tai_san_id',
        string='Danh sách tài sản'
    )
    so_luong_tai_san = fields.Integer(
        'Số lượng tài sản',
        compute='_compute_so_luong',
        store=True
    )

    @api.depends('tai_san_ids')
    def _compute_so_luong(self):
        for r in self:
            r.so_luong_tai_san = len(r.tai_san_ids)
