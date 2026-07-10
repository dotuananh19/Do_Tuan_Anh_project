# -*- coding: utf-8 -*-
from odoo import models, fields, api


class PhongHop(models.Model):
    _name = 'quan_ly_phong_hop.phong_hop'
    _description = 'Phòng họp'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'ten_phong'
    _order = 'ten_phong asc'

    ten_phong = fields.Char('Tên phòng', required=True, tracking=True)
    ma_phong = fields.Char('Mã phòng', copy=False)
    so_cho = fields.Integer('Sức chứa (người)', default=10)
    vi_tri = fields.Char('Vị trí / Tầng')
    mo_ta = fields.Text('Mô tả')
    hinh_anh = fields.Image('Hình ảnh phòng', max_width=1024, max_height=1024)
    trang_thai = fields.Selection([
        ('trong', 'Trống'),
        ('dang_su_dung', 'Đang sử dụng'),
        ('bao_tri', 'Bảo trì'),
    ], default='trong', string='Trạng thái', required=True, tracking=True)
    trang_thiet_bi = fields.Text('Trang thiết bị cố định', help='Mô tả thiết bị sẵn có trong phòng')

    # Tài sản trong phòng (được thêm bởi model kế thừa tai_san_phong)
    tai_san_ids = fields.One2many(
        'quan_ly_tai_san.tai_san', 'phong_id',
        string='Tài sản trong phòng'
    )

    # Lịch đặt phòng
    dat_phong_ids = fields.One2many(
        'quan_ly_phong_hop.dat_phong', 'phong_id',
        string='Lịch sử đặt phòng'
    )

    # Thống kê
    so_lan_dat = fields.Integer(
        'Tổng số lần đặt',
        compute='_compute_thong_ke',
        store=True
    )
    so_tai_san = fields.Integer(
        'Số tài sản',
        compute='_compute_thong_ke',
        store=True
    )
    dat_phong_hien_tai_id = fields.Many2one(
        'quan_ly_phong_hop.dat_phong',
        string='Lịch họp hiện tại',
        compute='_compute_dat_phong_hien_tai'
    )
    color = fields.Integer('Màu kanban', compute='_compute_color')

    @api.depends('trang_thai')
    def _compute_color(self):
        color_map = {'trong': 10, 'dang_su_dung': 1, 'bao_tri': 3}
        for r in self:
            r.color = color_map.get(r.trang_thai, 0)

    @api.depends('dat_phong_ids', 'tai_san_ids')
    def _compute_thong_ke(self):
        for r in self:
            r.so_lan_dat = len(r.dat_phong_ids)
            r.so_tai_san = len(r.tai_san_ids)

    def _compute_dat_phong_hien_tai(self):
        now = fields.Datetime.now()
        for r in self:
            current = r.dat_phong_ids.filtered(
                lambda d: d.trang_thai == 'dang_hop' or (
                    d.trang_thai == 'xac_nhan' and
                    d.ngay_gio_bat_dau <= now <= d.ngay_gio_ket_thuc
                )
            )
            r.dat_phong_hien_tai_id = current[:1]

    def action_bao_tri(self):
        for r in self:
            r.write({'trang_thai': 'bao_tri'})
            r.message_post(body="Phòng họp chuyển sang trạng thái Bảo trì.")

    def action_san_sang(self):
        for r in self:
            r.write({'trang_thai': 'trong'})
            r.message_post(body="Phòng họp đã sẵn sàng sử dụng.")

    def action_dat_phong_moi(self):
        """Mở form tạo đặt phòng mới cho phòng này."""
        return {
            'type': 'ir.actions.act_window',
            'name': f'Đặt phòng - {self.ten_phong}',
            'res_model': 'quan_ly_phong_hop.dat_phong',
            'view_mode': 'form',
            'context': {'default_phong_id': self.id},
        }

    def action_xem_lich_dat(self):
        """Xem lịch đặt phòng của phòng này."""
        return {
            'type': 'ir.actions.act_window',
            'name': f'Lịch đặt - {self.ten_phong}',
            'res_model': 'quan_ly_phong_hop.dat_phong',
            'view_mode': 'list,calendar,form',
            'domain': [('phong_id', '=', self.id)],
        }

    def action_xem_tai_san(self):
        """Xem tài sản trong phòng này."""
        return {
            'type': 'ir.actions.act_window',
            'name': f'Tài sản - {self.ten_phong}',
            'res_model': 'quan_ly_tai_san.tai_san',
            'view_mode': 'list,kanban,form',
            'domain': [('phong_id', '=', self.id)],
            'context': {'default_phong_id': self.id},
        }
