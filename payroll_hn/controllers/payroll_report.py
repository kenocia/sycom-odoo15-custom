from odoo import http
from odoo.http import request
import random
import json
import tempfile
import os
import base64


class PayrollReport(http.Controller):

    @http.route('/payroll_hn/export_xlsx', auth='public', type='json', methods=['POST'])
    def export_xlsx(self, **kw):
        data = json.loads(kw['data'])
        lot_text = data.get('lot_text', '')

        payslip_run_id = request.env['hr.payslip.run'].search([], limit=1)
        file_content = payslip_run_id.generate_xlsx_file(lot_text)

        # Convertir el contenido del archivo a base64 y almacenarlo en la base de datos
        attachment = request.env['ir.attachment'].create({
            'name': 'payslip.xlsx',
            'type': 'binary',
            'datas': base64.b64encode(file_content),
            'mimetype': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            'res_model': 'hr.payslip.run',
            'res_id': payslip_run_id.id,
        })

        # Generar una URL para la descarga del archivo
        base_url = request.env['ir.config_parameter'].sudo().get_param('web.base.url')
        download_url = f'{base_url}/web/content/{attachment.id}?download=true'

        return {'url': download_url}

    @http.route('/web/content/<int:id>', type='http', auth='public')
    def download_xlsx_file(self, id, **kwargs):
        attachment = request.env['ir.attachment'].sudo().browse(id)
        if not attachment.exists():
            return request.not_found()

        file_content = base64.b64decode(attachment.datas)
        return request.make_response(file_content, [
            ('Content-Type', attachment.mimetype),
            ('Content-Disposition', f'attachment; filename={attachment.name}')
        ])


    @http.route('/payroll_hn/lot_search', auth='public', type='json')
    def lot_search(self, **kw):
        data = kw['data']
        lot_text = data['lot_text']

        payslips = request.env['hr.payslip'].search([('payslip_run_id.name','=',lot_text)])
        

        benefits = []
        benefits_name = []
        deductions = []
        deductions_name = []

        for payslip in payslips:
            benefit_lines = payslip.line_ids.filtered(lambda x: x.amount != 0 and x.category_id.category == 'ALW')
            for line in benefit_lines:
                if line.salary_rule_id not in benefits:
                    benefits.append(line.salary_rule_id)
                    benefits_name.append(line.salary_rule_id.name)

            deduction_lines = payslip.line_ids.filtered(lambda x: x.amount != 0 and x.category_id.category == 'DED')
            for line in deduction_lines:
                if line.salary_rule_id not in deductions:
                    deductions.append(line.salary_rule_id)
                    deductions_name.append(line.salary_rule_id.name)

        employees = []

        for payslip in payslips:
            payslip_line = request.env['hr.payslip.line'].search([('category_id.category','=','BASIC'),('slip_id','=',payslip.id),('contract_id','=',payslip.contract_id.id)], limit=1)

            rules = []
            rules_benefits = []
            rules_deductions = []
            total_deductions = 0
            total_benefits = 0

            for rule in benefits:
                line = payslip.line_ids.filtered(lambda x: x.salary_rule_id.id == rule.id)

                if line:
                    amount = line.amount
                else:
                    amount = 0
                
                total_benefits += amount

                rules_benefits.append({'rule': rule.name, 'amount':amount})

            for rule in deductions:
                line = payslip.line_ids.filtered(lambda x: x.salary_rule_id.id == rule.id)
                
                if line:
                    amount = line.amount
                else:
                    amount = 0
                
                total_deductions += amount

                rules_deductions.append({'rule': rule.name, 'amount':amount})
            
            rules.append({'benefits':rules_benefits, 'deductions':rules_deductions})

            employees.append({'employee':payslip.employee_id.name, 'salary':payslip_line.total, 'rules':rules, 'total_deductions':total_deductions, 'total_benefits':total_benefits})

        employees= sorted(employees, key=lambda x: x['employee'])

        return {
            'deductions': deductions_name,
            'benefits': benefits_name,
            'employees': employees,
        }
    
    @http.route('/payroll_hn/lot_deduction_search', auth='public', type='json')
    def lot_deduction_search(self, **kw):
        data = kw['data']
        lot_text = data['lot_text']
        payslips = request.env['hr.payslip'].search([('payslip_run_id.name','=',lot_text)])

        deductions = []
        deductions_name = []

        for payslip in payslips:
            lines = payslip.line_ids.filtered(lambda x: x.amount != 0 and x.category_id.category == 'DED')
            for line in lines:
                if line.salary_rule_id not in deductions:
                    deductions.append(line.salary_rule_id)
                    deductions_name.append(line.salary_rule_id.name)

        employees = []

        for payslip in payslips:
            rules = []
            total_deductions = 0
            for rule in deductions:
                line = payslip.line_ids.filtered(lambda x: x.salary_rule_id.id == rule.id)
                
                if line:
                    amount = line.amount
                else:
                    amount = 0
                
                total_deductions += amount

                rules.append({'rule': rule.name, 'amount':amount})

            employees.append({'employee':payslip.employee_id.name, 'rules':rules, 'total_deductions':total_deductions})

        employees= sorted(employees, key=lambda x: x['employee'])

        return {
            'deductions': deductions_name,
            'employees': employees,
        }