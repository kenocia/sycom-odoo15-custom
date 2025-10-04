# -*- coding: utf-8 -*-
import datetime
from odoo.tools import DEFAULT_SERVER_DATETIME_FORMAT
from odoo import models, api, fields, _
from datetime import datetime
import io
import base64
from odoo.exceptions import ValidationError

class EmployeeBankAccountXls(models.AbstractModel):
    _name = 'report.report_bank_movements_xls.xlsx'
    _description = 'Bank Movements Report'
    _inherit = 'report.report_xlsx.abstract'

    def generate_xlsx_report(self, workbook, data, lines):
        ids = data.get('context').get('active_ids')
        sheet = workbook.add_worksheet(_('Bank Movements'))

        format1 = workbook.add_format({'font_size': 12, 'bottom': False, 'right': False, 'left': False, 'top': False, 'align': 'vcenter', 'bold': True})
        format11 = workbook.add_format({'font_size': 15, 'align': 'center', 'right': False, 'left': False, 'bottom': False, 'top': False, 'bold': True})
        format21 = workbook.add_format({'font_size': 10, 'align': 'center', 'right': True, 'left': True,'bottom': True, 'top': True, 'bold': True, 'font_color':'#ffff','bg_color':'#5A86F4'})
        format23 = workbook.add_format({'font_size': 8, 'align': 'center', 'right': False, 'left': False,'bottom': False, 'top': False, 'bold': False})

        ########### NUMBER FORMAT #######################################
        format3 = workbook.add_format({'align':'right','left':False,'right':False,'bottom': False, 'top': False, 'font_size': 8,'num_format': '#,##0.00'})
        format5 = workbook.add_format({'align':'right','left':True,'right':True,'bottom': True, 'top': True, 'bold':True ,'font_size': 12,'num_format': '#,##0.00', 'font_color':'#ffff','bg_color':'#5A86F4'})
        font_size_8 = workbook.add_format({'bottom': True, 'top': True, 'right': True, 'left': True, 'font_size': 8})
        red_mark = workbook.add_format({'bottom': True, 'top': True, 'right': True, 'left': True, 'font_size': 8,
                                        'bg_color': 'red'})
        justify = workbook.add_format({'bottom': True, 'top': True, 'right': True, 'left': True, 'font_size': 12})
        format_date = workbook.add_format({'align': 'right', 'left': False, 'right': False, 'bottom': False, 'top': False, 'bold': False, 'font_size': 8, 'num_format': 'dd/mm/yyyy'})

        font_size_8.set_align('center')
        justify.set_align('justify')
        format1.set_align('center')
        red_mark.set_align('center')

        sheet.set_column(0, 0, 15)
        sheet.set_column(1, 1, 32)
        sheet.set_column(2, 2, 15)
        sheet.set_column(3, 3, 15)
        sheet.set_column(4, 4, 15)
        sheet.set_column(5, 5, 42)
        sheet.set_column(6, 6, 15)
        sheet.set_column(7, 7, 15)
        sheet.set_column(8, 8, 15)
        company_id = self.env.user.company_id

        sheet.merge_range('A2:E2', company_id.name, format11)
        sheet.merge_range('A3:E3', _('Reporte de Movimientos Bancarios'), format11)
        buf_image = io.BytesIO(base64.b64decode(self.env.user.company_id.logo))
        sheet.insert_image('F1', "any_name.png", {'image_data': buf_image, 'x_scale': 1.1, 'y_scale': 0.5,})
        sheet.write(8, 0, _('Tipo de Transaccion'), format21)
        sheet.write(8, 1, _('Nombre'), format21)
        sheet.write(8, 2, _('Diario'), format21)
        sheet.write(8, 3, _('Fecha'), format21)
        sheet.write(8, 4, _('Pagado A'), format21)
        sheet.write(8, 5, _('Descripción'), format21)
        sheet.write(8, 6, _('Moneda'), format21)
        sheet.write(8, 7, _('Tasa de Cambio'), format21)
        sheet.write(8, 8, _('Total'), format21)
        pos = 9
        num=1

        ## data {'date_from': '2023-04-11', 'date_to': '2023-04-18', 'journal_id': 1, 'type_transaction': 'debit'}
        # Create a domain from the data
        domain = [('move_date', '>=', data['form']['date_from']), ('move_date', '<=', data['form']['date_to'])]

        if data['form']['journal_id']:
            domain.append(('journal_id', '=', data['form']['journal_id']))

        if data['form']['type_transaction']:
            domain.append(('type_transaction', '=', data['form']['type_transaction']))

        # Get the records
        bank_moves = self.env['bank'].search(domain)

        #Total in USD
        total_usd = sum(bank_moves.filtered(lambda x: x.currency_id.name == 'USD').mapped('total_amount'))

        #Total in HNL
        total_hnl = sum(bank_moves.filtered(lambda x: x.currency_id.name == 'HNL').mapped('total_amount'))

        for move in bank_moves:
            sheet.write(pos, 0, self.get_transaction(move.type_transaction), format23)
            sheet.write(pos, 1, move.name, format23)
            sheet.write(pos, 2, move.journal_id.name, format23)
            sheet.write(pos, 3, move.move_date, format_date)
            sheet.write(pos, 4, move.paid_to_id.name if move.paid_to_id else 'N/A', format23)
            sheet.write(pos, 5, move.desription, format23)
            sheet.write(pos, 6, move.currency_id.name, format23)
            sheet.write(pos, 7, move.currency_rate, format3)
            sheet.write(pos, 8, move.total_amount, format3)
            pos+=1
            num+=1

        sheet.write(pos+2, 0, ('Total HNL'), format21)
        sheet.write(pos+2, 1, total_hnl, format5)
        sheet.write(pos+2, 2, ('Total USD'), format21)
        sheet.write(pos+2, 3, total_usd, format5)

    #Translate type transaction to spanish
    def get_transaction(self, type_transaction):
        if type_transaction == 'debit':
            return 'Débito'
        elif type_transaction == 'credit':
            return 'Crédito'
        elif type_transaction == 'transference':
            return 'Transferencia'
        elif type_transaction == 'check':
            return 'Cheque'
        elif type_transaction == 'deposit':
            return 'Depósito'
        else:
            return 'N/A'