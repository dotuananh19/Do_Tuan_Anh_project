# -*- coding: utf-8 -*-
import json
import logging
from datetime import datetime

from odoo import http
from odoo.http import request

_logger = logging.getLogger(__name__)


class TelegramBotController(http.Controller):
    """
    Telegram Webhook cho Quan ly Phong hop.
    Cau hinh trong Settings > Technical > System Parameters:
      - quan_ly_phong_hop.telegram_bot_token = <token>
      - quan_ly_phong_hop.telegram_webhook_secret = <secret>
    """

    @http.route(
        '/quan_ly_phong_hop/telegram/webhook',
        type='json', auth='public', methods=['POST'], csrf=False
    )
    def telegram_webhook(self, **kwargs):
        ICPSudo = request.env['ir.config_parameter'].sudo()
        expected_secret = ICPSudo.get_param(
            'quan_ly_phong_hop.telegram_webhook_secret', ''
        )
        if expected_secret:
            provided = request.httprequest.headers.get(
                'X-Telegram-Bot-Api-Secret-Token', ''
            )
            if provided != expected_secret:
                return {'ok': False, 'error': 'Unauthorized'}

        bot_token = ICPSudo.get_param('quan_ly_phong_hop.telegram_bot_token', '')
        if not bot_token:
            return {'ok': False, 'error': 'Bot token not configured'}

        try:
            data = json.loads(request.httprequest.data)
        except Exception:
            return {'ok': True}

        message = data.get('message', {})
        if not message:
            return {'ok': True}

        chat_id = str(message.get('chat', {}).get('id', ''))
        text = (message.get('text') or '').strip()
        if not text.startswith('/'):
            return {'ok': True}

        parts = text.split()
        command = parts[0].lower().split('@')[0]

        response_text = self._handle_command(command, parts, chat_id)
        if response_text:
            self._send_message(bot_token, chat_id, response_text)

        return {'ok': True}

    def _handle_command(self, command, parts, chat_id):
        if command in ('/start', '/help'):
            return (
                '<b>He thong Quan ly Phong hop</b>\n\n'
                'Cac lenh ho tro:\n\n'
                '/dangky &lt;ma_dinh_danh&gt;\n'
                '   Lien ket Telegram voi ho so nhan vien\n\n'
                '/danhsachphong\n'
                '   Xem danh sach phong va trang thai\n\n'
                '/kiemtra &lt;ma_phong&gt; &lt;dd/mm/yyyy&gt; &lt;HH:MM&gt; &lt;HH:MM&gt;\n'
                '   Kiem tra phong co trong khong\n\n'
                '/datphong &lt;ma_phong&gt; &lt;dd/mm/yyyy&gt; &lt;HH:MM&gt; &lt;HH:MM&gt; &lt;ten_cuoc_hop&gt;\n'
                '   Dat phong hop\n\n'
                '/lichcuatoi\n'
                '   Xem lich dat phong cua ban\n\n'
                '/huy &lt;ma_dat_phong&gt;\n'
                '   Huy dat phong\n\n'
                'Vi du:\n'
                '<code>/datphong P01 01/07/2026 09:00 10:30 Hop nhom</code>'
            )
        elif command == '/dangky':
            return self._cmd_dangky(parts, chat_id)
        elif command == '/danhsachphong':
            return self._cmd_danh_sach_phong()
        elif command == '/kiemtra':
            return self._cmd_kiem_tra(parts)
        elif command == '/datphong':
            return self._cmd_dat_phong(parts, chat_id)
        elif command == '/lichcuatoi':
            return self._cmd_lich_cua_toi(chat_id)
        elif command == '/huy':
            return self._cmd_huy_dat_phong(parts, chat_id)
        else:
            return 'Lenh khong hop le. Go /help de xem danh sach lenh.'

    def _cmd_dangky(self, parts, chat_id):
        if len(parts) < 2:
            return (
                'Cu phap: /dangky &lt;ma_dinh_danh&gt;\n'
                'Vi du: /dangky nguyenvana'
            )
        ma_dinh_danh = parts[1]
        nhan_vien = request.env['nhan_vien'].sudo().search(
            [('ma_dinh_danh', '=', ma_dinh_danh)], limit=1
        )
        if not nhan_vien:
            return f'Khong tim thay nhan vien voi ma: <code>{ma_dinh_danh}</code>'
        nhan_vien.sudo().write({'telegram_chat_id': chat_id})
        return (
            f'Dang ky thanh cong!\n'
            f'Nhan vien: <b>{nhan_vien.ho_va_ten}</b>\n'
            f'Ma: <code>{nhan_vien.ma_dinh_danh}</code>\n'
            f'Ban se nhan thong bao dat phong qua Telegram.'
        )

    def _cmd_danh_sach_phong(self):
        phong_list = request.env['quan_ly_phong_hop.phong_hop'].sudo().search([])
        if not phong_list:
            return 'Chua co phong hop nao trong he thong.'
        status_map = {
            'trong': 'Trong',
            'dang_su_dung': 'Dang dung',
            'bao_tri': 'Bao tri',
        }
        lines = ['<b>Danh sach phong hop:</b>\n']
        for p in phong_list:
            status = status_map.get(p.trang_thai, p.trang_thai)
            tai_san_count = len(p.tai_san_ids)
            lines.append(
                f'<b>{p.ten_phong}</b> (<code>{p.ma_phong}</code>)\n'
                f'   {p.vi_tri or "Khong ro"} | {p.so_cho} cho | '
                f'{tai_san_count} tai san | {status}'
            )
        return '\n'.join(lines)

    def _cmd_kiem_tra(self, parts):
        if len(parts) < 5:
            return (
                'Cu phap: /kiemtra &lt;ma_phong&gt; &lt;dd/mm/yyyy&gt; '
                '&lt;HH:MM&gt; &lt;HH:MM&gt;\n'
                'Vi du: /kiemtra P01 01/07/2026 09:00 10:30'
            )
        try:
            ma_phong = parts[1]
            ngay = parts[2]
            gio_bd = parts[3]
            gio_kt = parts[4]
            phong = request.env['quan_ly_phong_hop.phong_hop'].sudo().search(
                [('ma_phong', '=', ma_phong)], limit=1
            )
            if not phong:
                return f'Khong tim thay phong voi ma: <code>{ma_phong}</code>'
            dt_bd = datetime.strptime(f'{ngay} {gio_bd}', '%d/%m/%Y %H:%M')
            dt_kt = datetime.strptime(f'{ngay} {gio_kt}', '%d/%m/%Y %H:%M')
            conflicts = request.env['quan_ly_phong_hop.dat_phong'].sudo().search([
                ('phong_id', '=', phong.id),
                ('trang_thai', 'not in', ['huy', 'ket_thuc']),
                ('ngay_gio_bat_dau', '<', dt_kt),
                ('ngay_gio_ket_thuc', '>', dt_bd),
            ])
            if conflicts:
                info = '\n'.join([
                    f'  - {c.ten_cuoc_hop} '
                    f'({c.ngay_gio_bat_dau.strftime("%H:%M")}'
                    f' - {c.ngay_gio_ket_thuc.strftime("%H:%M")})'
                    for c in conflicts
                ])
                return (
                    f'Phong <b>{phong.ten_phong}</b> da co lich trong khung gio nay:\n'
                    f'{info}'
                )
            tai_san = ', '.join(phong.tai_san_ids.mapped('ten_tai_san')) or 'Khong co'
            return (
                f'Phong <b>{phong.ten_phong}</b> TRONG!\n'
                f'Thoi gian: {gio_bd} - {gio_kt} ngay {ngay}\n'
                f'Suc chua: {phong.so_cho} nguoi\n'
                f'Tai san: {tai_san}\n\n'
                f'Dung /datphong de dat phong nay!'
            )
        except ValueError:
            return (
                'Dinh dang ngay/gio khong hop le.\n'
                'Vi du: /kiemtra P01 01/07/2026 09:00 10:30'
            )

    def _cmd_dat_phong(self, parts, chat_id):
        if len(parts) < 6:
            return (
                'Cu phap: /datphong &lt;ma_phong&gt; &lt;dd/mm/yyyy&gt; '
                '&lt;HH:MM&gt; &lt;HH:MM&gt; &lt;ten_cuoc_hop&gt;\n'
                'Vi du: /datphong P01 01/07/2026 09:00 10:30 Hop du an'
            )
        nhan_vien = request.env['nhan_vien'].sudo().search(
            [('telegram_chat_id', '=', chat_id)], limit=1
        )
        if not nhan_vien:
            return (
                'Ban chua dang ky.\n'
                'Go /dangky &lt;ma_dinh_danh&gt; de lien ket tai khoan.'
            )
        try:
            ma_phong = parts[1]
            ngay = parts[2]
            gio_bd = parts[3]
            gio_kt = parts[4]
            ten_cuoc_hop = ' '.join(parts[5:])
            phong = request.env['quan_ly_phong_hop.phong_hop'].sudo().search(
                [('ma_phong', '=', ma_phong)], limit=1
            )
            if not phong:
                return f'Khong tim thay phong voi ma: <code>{ma_phong}</code>'
            dt_bd = datetime.strptime(f'{ngay} {gio_bd}', '%d/%m/%Y %H:%M')
            dt_kt = datetime.strptime(f'{ngay} {gio_kt}', '%d/%m/%Y %H:%M')
            booking = request.env['quan_ly_phong_hop.dat_phong'].sudo().create({
                'ten_cuoc_hop': ten_cuoc_hop,
                'nhan_vien_id': nhan_vien.id,
                'phong_id': phong.id,
                'ngay_gio_bat_dau': dt_bd,
                'ngay_gio_ket_thuc': dt_kt,
                'ghi_chu': 'Dat qua Telegram Bot',
            })
            booking.action_xac_nhan()
            tai_san = ', '.join(
                booking.su_dung_tai_san_ids.mapped('tai_san_id.ten_tai_san')
            ) or 'Khong co'
            return (
                f'Dat phong thanh cong!\n'
                f'Ma: <code>{booking.ma_dat_phong}</code>\n'
                f'Phong: {phong.ten_phong}\n'
                f'Ngay: {ngay}\n'
                f'Thoi gian: {gio_bd} - {gio_kt}\n'
                f'Tai san kem: {tai_san}\n\n'
                f'Dung /huy {booking.ma_dat_phong} de huy neu can.'
            )
        except Exception as e:
            error_msg = str(e)
            if 'da duoc dat' in error_msg or 'Xung dot' in error_msg or 'Phong' in error_msg:
                return f'Loi: {error_msg}'
            _logger.error('Dat phong error: %s', error_msg)
            return 'Loi dat phong. Vui long thu lai.'

    def _cmd_lich_cua_toi(self, chat_id):
        nhan_vien = request.env['nhan_vien'].sudo().search(
            [('telegram_chat_id', '=', chat_id)], limit=1
        )
        if not nhan_vien:
            return 'Ban chua dang ky. Go /dangky &lt;ma_dinh_danh&gt;'
        bookings = request.env['quan_ly_phong_hop.dat_phong'].sudo().search([
            ('nhan_vien_id', '=', nhan_vien.id),
            ('trang_thai', 'not in', ['huy', 'ket_thuc']),
        ], order='ngay_gio_bat_dau asc', limit=10)
        if not bookings:
            return f'{nhan_vien.ho_va_ten} chua co lich dat phong nao dang hoat dong.'
        status_map = {
            'nhap': 'Nhap',
            'xac_nhan': 'Da xac nhan',
            'dang_hop': 'Dang hop',
        }
        lines = [f'<b>Lich dat phong cua {nhan_vien.ho_va_ten}:</b>\n']
        for b in bookings:
            status = status_map.get(b.trang_thai, b.trang_thai)
            lines.append(
                f'- <code>{b.ma_dat_phong}</code> {b.ten_cuoc_hop}\n'
                f'  Phong: {b.phong_id.ten_phong} | '
                f'{b.ngay_gio_bat_dau.strftime("%d/%m %H:%M")}'
                f' - {b.ngay_gio_ket_thuc.strftime("%H:%M")}\n'
                f'  [{status}]'
            )
        return '\n'.join(lines)

    def _cmd_huy_dat_phong(self, parts, chat_id):
        if len(parts) < 2:
            return (
                'Cu phap: /huy &lt;ma_dat_phong&gt;\n'
                'Vi du: /huy DP202607001'
            )
        nhan_vien = request.env['nhan_vien'].sudo().search(
            [('telegram_chat_id', '=', chat_id)], limit=1
        )
        if not nhan_vien:
            return 'Ban chua dang ky. Go /dangky &lt;ma_dinh_danh&gt;'
        ma_dat_phong = parts[1]
        booking = request.env['quan_ly_phong_hop.dat_phong'].sudo().search([
            ('ma_dat_phong', '=', ma_dat_phong),
            ('nhan_vien_id', '=', nhan_vien.id),
        ], limit=1)
        if not booking:
            return f'Khong tim thay dat phong <code>{ma_dat_phong}</code> cua ban.'
        if booking.trang_thai in ('ket_thuc', 'huy'):
            return (
                f'Dat phong <code>{ma_dat_phong}</code> '
                f'da o trang thai {booking.trang_thai}.'
            )
        booking.action_huy()
        return (
            f'Da huy dat phong <code>{ma_dat_phong}</code>\n'
            f'Phong: {booking.phong_id.ten_phong} da duoc tra lai.'
        )

    def _send_message(self, bot_token, chat_id, text):
        try:
            import requests
            url = f'https://api.telegram.org/bot{bot_token}/sendMessage'
            requests.post(
                url,
                json={'chat_id': chat_id, 'text': text, 'parse_mode': 'HTML'},
                timeout=8
            )
        except Exception as e:
            _logger.warning('Telegram send failed: %s', str(e))
