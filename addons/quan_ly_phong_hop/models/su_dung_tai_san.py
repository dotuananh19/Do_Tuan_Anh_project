# -*- coding: utf-8 -*-
from odoo import models, fields


class SuDungTaiSan(models.Model):
    _name = 'quan_ly_phong_hop.su_dung_tai_san'
    _description = 'Lịch sử tài sản sử dụng trong cuộc họp'
    _rec_name = 'tai_san_id'
    _order = 'dat_phong_id desc'

    dat_phong_id = fields.Many2one(
        'quan_ly_phong_hop.dat_phong',
        string='Đặt phòng',
        required=True,
        ondelete='cascade'
    )
    tai_san_id = fields.Many2one(
        'quan_ly_tai_san.tai_san',
        string='Tài sản',
        required=True,
        ondelete='restrict'
    )
    trang_thai_tai_san = fields.Selection(
        related='tai_san_id.trang_thai',
        string='Trạng thái tài sản',
        readonly=True
    )
    loai_tai_san = fields.Many2one(
        related='tai_san_id.loai_tai_san_id',
        string='Loại tài sản',
        readonly=True
    )
    ghi_chu = fields.Char('Ghi chú')
    phong_id = fields.Many2one(
        related='dat_phong_id.phong_id',
        string='Phòng họp',
        readonly=True,
        store=True
    )
    ngay_su_dung = fields.Datetime(
        related='dat_phong_id.ngay_gio_bat_dau',
        string='Ngày sử dụng',
        readonly=True,
        store=True
    )
