# -*- coding: utf-8 -*-
import logging
from odoo import models, fields, api
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)


class DatPhong(models.Model):
    _name = 'quan_ly_phong_hop.dat_phong'
    _description = 'Đặt phòng họp'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'ten_cuoc_hop'
    _order = 'ngay_gio_bat_dau desc'

    ma_dat_phong = fields.Char('Mã đặt phòng', readonly=True, copy=False, default='Mới')
    ten_cuoc_hop = fields.Char('Tên cuộc họp', required=True, tracking=True)
    nhan_vien_id = fields.Many2one(
        'nhan_vien', string='Nhân viên đặt phòng', required=True,
        tracking=True, ondelete='restrict'
    )
    phong_id = fields.Many2one(
        'quan_ly_phong_hop.phong_hop', string='Phòng họp', required=True,
        tracking=True, ondelete='restrict'
    )
    ngay_gio_bat_dau = fields.Datetime('Thời gian bắt đầu', required=True, tracking=True)
    ngay_gio_ket_thuc = fields.Datetime('Thời gian kết thúc', required=True, tracking=True)
    muc_dich = fields.Text('Mục đích cuộc họp')
    thanh_vien_ids = fields.Many2many(
        'nhan_vien',
        'dat_phong_thanh_vien_rel',
        'dat_phong_id', 'nhan_vien_id',
        string='Thành viên tham dự'
    )
    trang_thai = fields.Selection([
        ('nhap', 'Nháp'),
        ('xac_nhan', 'Đã xác nhận'),
        ('dang_hop', 'Đang họp'),
        ('ket_thuc', 'Kết thúc'),
        ('huy', 'Đã hủy'),
    ], default='nhap', string='Trạng thái', required=True, tracking=True)
    su_dung_tai_san_ids = fields.One2many(
        'quan_ly_phong_hop.su_dung_tai_san', 'dat_phong_id',
        string='Tài sản được sử dụng'
    )
    ghi_chu = fields.Text('Ghi chú')
    color = fields.Integer('Màu', compute='_compute_color')

    # Computed display fields
    ten_phong = fields.Char(related='phong_id.ten_phong', string='Tên phòng', store=True)
    ho_va_ten_nhan_vien = fields.Char(related='nhan_vien_id.ho_va_ten', string='Họ và tên', store=True)

    @api.depends('trang_thai')
    def _compute_color(self):
        color_map = {
            'nhap': 0, 'xac_nhan': 10, 'dang_hop': 2, 'ket_thuc': 4, 'huy': 9
        }
        for r in self:
            r.color = color_map.get(r.trang_thai, 0)

    @api.model
    def create(self, vals):
        if vals.get('ma_dat_phong', 'Mới') == 'Mới':
            vals['ma_dat_phong'] = self.env['ir.sequence'].next_by_code(
                'quan_ly_phong_hop.dat_phong'
            ) or 'Mới'
        return super().create(vals)

    @api.constrains('phong_id', 'ngay_gio_bat_dau', 'ngay_gio_ket_thuc', 'trang_thai')
    def _check_phong_trong(self):
        for record in self:
            if record.trang_thai in ('huy', 'ket_thuc'):
                continue
            if record.ngay_gio_bat_dau and record.ngay_gio_ket_thuc:
                if record.ngay_gio_bat_dau >= record.ngay_gio_ket_thuc:
                    raise ValidationError('Thời gian kết thúc phải sau thời gian bắt đầu!')
                domain = [
                    ('phong_id', '=', record.phong_id.id),
                    ('trang_thai', 'not in', ['huy', 'ket_thuc']),
                    ('id', '!=', record.id),
                    ('ngay_gio_bat_dau', '<', record.ngay_gio_ket_thuc),
                    ('ngay_gio_ket_thuc', '>', record.ngay_gio_bat_dau),
                ]
                conflicts = self.search(domain)
                if conflicts:
                    conflict_names = ', '.join(conflicts.mapped('ten_cuoc_hop'))
                    raise ValidationError(
                        f'Phòng "{record.phong_id.ten_phong}" đã được đặt trong khung giờ này!\n'
                        f'Xung đột với: {conflict_names}'
                    )

    def action_xac_nhan(self):
        for record in self:
            # Tự động ghi nhận tài sản trong phòng
            tai_san_san_sang = record.phong_id.tai_san_ids.filtered(
                lambda t: t.trang_thai == 'san_sang'
            )
            for tai_san in tai_san_san_sang:
                self.env['quan_ly_phong_hop.su_dung_tai_san'].create({
                    'dat_phong_id': record.id,
                    'tai_san_id': tai_san.id,
                    'ghi_chu': f'Tự động ghi nhận cho cuộc họp: {record.ten_cuoc_hop}',
                })
            record.write({'trang_thai': 'xac_nhan'})
            record.message_post(
                body=f'✅ Đặt phòng đã được xác nhận. Phòng: {record.phong_id.ten_phong}. '
                     f'Thời gian: {record.ngay_gio_bat_dau} - {record.ngay_gio_ket_thuc}'
            )
            record._send_telegram_notification('xac_nhan')

    def action_bat_dau_hop(self):
        for record in self:
            record.phong_id.write({'trang_thai': 'dang_su_dung'})
            for su_dung in record.su_dung_tai_san_ids:
                su_dung.tai_san_id.write({'trang_thai': 'dang_su_dung'})
            record.write({'trang_thai': 'dang_hop'})
            record.message_post(body='🚀 Cuộc họp đã bắt đầu.')

    def action_ket_thuc_hop(self):
        for record in self:
            record.phong_id.write({'trang_thai': 'trong'})
            for su_dung in record.su_dung_tai_san_ids:
                if su_dung.tai_san_id.trang_thai == 'dang_su_dung':
                    su_dung.tai_san_id.write({'trang_thai': 'san_sang'})
            record.write({'trang_thai': 'ket_thuc'})
            record.message_post(
                body=f'🏁 Cuộc họp kết thúc. Phòng "{record.phong_id.ten_phong}" '
                     f'và tài sản đã được trả về trạng thái sẵn sàng.'
            )
            record._send_telegram_notification('ket_thuc')

    def action_huy(self):
        for record in self:
            if record.phong_id.trang_thai == 'dang_su_dung' and record.trang_thai == 'dang_hop':
                record.phong_id.write({'trang_thai': 'trong'})
            record.write({'trang_thai': 'huy'})
            record.message_post(body='❌ Đặt phòng đã bị hủy.')

    def _send_telegram_notification(self, event_type):
        """Gửi thông báo Telegram tới nhân viên đặt phòng."""
        try:
            ICPSudo = self.env['ir.config_parameter'].sudo()
            bot_token = ICPSudo.get_param('quan_ly_phong_hop.telegram_bot_token', '')
            if not bot_token:
                return

            chat_id = getattr(self.nhan_vien_id, 'telegram_chat_id', None)
            if not chat_id:
                return

            start_str = self.ngay_gio_bat_dau.strftime('%d/%m/%Y %H:%M') if self.ngay_gio_bat_dau else ''
            end_str = self.ngay_gio_ket_thuc.strftime('%d/%m/%Y %H:%M') if self.ngay_gio_ket_thuc else ''

            if event_type == 'xac_nhan':
                tai_san_list = ', '.join(self.su_dung_tai_san_ids.mapped('tai_san_id.ten_tai_san'))
                message = (
                    f'✅ <b>Đặt phòng đã xác nhận!</b>\n'
                    f'📋 Cuộc họp: <b>{self.ten_cuoc_hop}</b>\n'
                    f'🏢 Phòng: {self.phong_id.ten_phong}\n'
                    f'⏰ Bắt đầu: {start_str}\n'
                    f'⏰ Kết thúc: {end_str}\n'
                    f'📦 Tài sản kèm theo: {tai_san_list or "Không có"}\n'
                    f'🔖 Mã đặt phòng: <code>{self.ma_dat_phong}</code>'
                )
            elif event_type == 'ket_thuc':
                message = (
                    f'🏁 <b>Cuộc họp đã kết thúc!</b>\n'
                    f'📋 Cuộc họp: <b>{self.ten_cuoc_hop}</b>\n'
                    f'🏢 Phòng: {self.phong_id.ten_phong} — Đã trả lại\n'
                    f'📦 Tài sản đã được hoàn trả trạng thái sẵn sàng.'
                )
            else:
                return

            import requests
            url = f'https://api.telegram.org/bot{bot_token}/sendMessage'
            requests.post(
                url,
                json={'chat_id': chat_id, 'text': message, 'parse_mode': 'HTML'},
                timeout=5
            )
        except Exception as e:
            _logger.warning('Telegram notification failed: %s', str(e))

    @api.model
    def action_tu_dong_cap_nhat_trang_thai(self):
        """Cron job: Tự động cập nhật trạng thái đặt phòng theo thời gian thực."""
        now = fields.Datetime.now()

        # Xác nhận -> Đang họp khi đến giờ bắt đầu
        da_den_gio = self.search([
            ('trang_thai', '=', 'xac_nhan'),
            ('ngay_gio_bat_dau', '<=', now),
            ('ngay_gio_ket_thuc', '>', now),
        ])
        for record in da_den_gio:
            record.action_bat_dau_hop()

        # Đang họp -> Kết thúc khi qua giờ kết thúc
        qua_gio = self.search([
            ('trang_thai', '=', 'dang_hop'),
            ('ngay_gio_ket_thuc', '<=', now),
        ])
        for record in qua_gio:
            record.action_ket_thuc_hop()
