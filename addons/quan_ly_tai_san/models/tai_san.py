# -*- coding: utf-8 -*-
from odoo import models, fields, api


class TaiSan(models.Model):
    _name = 'quan_ly_tai_san.tai_san'
    _description = 'Tài sản'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'ten_tai_san'
    _order = 'ten_tai_san asc'

    ten_tai_san = fields.Char('Tên tài sản', required=True, tracking=True)
    ma_tai_san = fields.Char('Mã tài sản', copy=False)
    loai_tai_san_id = fields.Many2one(
        'quan_ly_tai_san.loai_tai_san',
        string='Loại tài sản',
        ondelete='set null',
        tracking=True
    )
    mo_ta = fields.Text('Mô tả')
    hinh_anh = fields.Image('Hình ảnh', max_width=1024, max_height=1024)
    gia_tri = fields.Float('Giá trị (VNĐ)', digits=(18, 0))
    ngay_mua = fields.Date('Ngày mua')
    don_vi_cung_cap = fields.Char('Nhà cung cấp')
    bao_hanh_den = fields.Date('Bảo hành đến')
    trang_thai = fields.Selection([
        ('san_sang', 'Sẵn sàng'),
        ('dang_su_dung', 'Đang sử dụng'),
        ('bao_tri', 'Bảo trì'),
        ('hong', 'Hỏng'),
    ], default='san_sang', string='Trạng thái', required=True, tracking=True)
    color = fields.Integer('Màu kanban', compute='_compute_color')
    ghi_chu = fields.Text('Ghi chú')

    @api.depends('trang_thai')
    def _compute_color(self):
        color_map = {
            'san_sang': 10,
            'dang_su_dung': 1,
            'bao_tri': 3,
            'hong': 9,
        }
        for r in self:
            r.color = color_map.get(r.trang_thai, 0)

    def action_san_sang(self):
        for r in self:
            r.write({'trang_thai': 'san_sang'})
            r.message_post(body="Tài sản đã được đặt về trạng thái Sẵn sàng.")

    def action_bao_tri(self):
        for r in self:
            r.write({'trang_thai': 'bao_tri'})
            r.message_post(body="Tài sản chuyển sang trạng thái Bảo trì.")

    def action_hong(self):
        for r in self:
            r.write({'trang_thai': 'hong'})
            r.message_post(body="Tài sản được ghi nhận là Hỏng.")
