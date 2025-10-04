from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from odoo.osv import expression
from datetime import datetime, timedelta, time
import io
#import openpyxl
import base64

class HrHnAssignBenefitDeduction(models.TransientModel):
    _name = 'hr.hn.assign.benefit.deduction'
    _description = "Asignación de beneficios y deduicciones"
    _rec_name = "rule_id"


    department_id = fields.Many2one(string="Departamento", comodel_name="hr.department")
    type = fields.Selection(string="Tipo", selection=[('fixed','Fijo'),('variable','Variable')])
    amount = fields.Float(string="Monto")
    schedule_pay = fields.Selection(string="Pago programado", selection=[('annually', 'Anualmente'),('semi-annually', 'Semestralmente'),('quarterly', 'Trimestral'),('bi-monthly', 'Bimestral'),('monthly', 'Mensual'),('bi-weekly', 'Quincenal'),('weekly', 'Semanalmente')])
    category = fields.Selection(string="Categoría", selection=[('DED','Deducción'),('ALW','Beneficio')], required=True)
    rule_id = fields.Many2one(string="Regla", comodel_name="hr.salary.rule", required=True)
    apply_in = fields.Selection([('first', 'Primera quincena'),('second', 'Segunda quincena'),('both', 'Ambas quincenas')], string="Aplicar en", default="both")
    periodicity = fields.Selection(string="Periodicidad", selection=[('finite','Finito'),('infinite','Infinito')], required=True)
    start_date = fields.Date(string="Fecha de inicio")
    fee_numbers = fields.Integer(string="Número de cuotas", help="Cantidad de cuotas totales que se deducirán. (cuotas segun la periodicidad de pago)")
    line_ids = fields.One2many(string="Lineas de asignación de beneficios y deducciones", comodel_name="hr.hn.assign.benefit.deduction.line", inverse_name="assign_id")
    state = fields.Selection(string=_('State'), selection=[('draft', _('Borrador')),('done', _('Aplicado')),], default='draft',)
    file = fields.Binary(string='Archivo', help="El formato de excel requerido debe contener 2 columnas, en la primera un encabezado de nombre de empleado y en la segunda monto")

    def process_file(self):
        if not self.file:
            raise ValidationError('Debe cargar el archivo para poder procesarlo')
        
        try:
            excel_data = base64.b64decode(self.file)
            excel_buffer = io.BytesIO(excel_data)
            workbook = openpyxl.load_workbook(excel_buffer)
            worksheet = workbook.active
            line = self.env['hr.hn.assign.benefit.deduction.line']
            vals = []
            for row in worksheet.iter_rows(min_row=2, values_only=True):
                try:
                    employee = self.env['hr.employee'].search([('name','=',row[0])], limit=1)
                        
                    if not employee:
                        raise ValidationError(f'No se encontró el empleado con el nombre: {row[0]}')
                    
                    vals.append({
                        'employee_id': employee.id,
                        'amount': (float(row[1])),
                        'assign_id': self.id
                    })
                except ValueError as e:
                    raise ValidationError(f"Error al procesar: {e}")
            if len(vals) > 0:
                line.create(vals)
            else:
                raise ValidationError('No se encontraron registros válidos en el archivo Excel.')
        except Exception as e:
                raise ValidationError(f"Error al procesar el archivo Excel: {e}")
    
    def action_draft(self):
        self.write({'state': 'draft'})
    
    def action_done(self):
        self.write({'state': 'done'})

    def get_employees(self):
        line = self.env['hr.hn.assign.benefit.deduction.line']
        line.search([('assign_id','=',self.id)]).unlink()
        
        employees = []
        domain = [('company_id','=',self.env.company.id)]
        if self.department_id:
            domain = expression.AND([
                domain,
                [('department_id', 'child_of', self.department_id.id)]
            ])
        if self.schedule_pay:
            domain = expression.AND([
                domain,
                [('contract_ids.schedule_pay', '=', self.schedule_pay)]
            ])
        employee_ids = self.env['hr.employee'].search(domain)
        if self.type == 'fixed':
            amount = self.amount
        else:
            amount = 0
        for employee in employee_ids:
            vals = {
                'assign_id': self.id,
                'employee_id': employee.id,
                'amount': amount
            }
            employees.append(vals)

        return line.create(employees)


    def apply_assignment(self):
        frequency_multiplier = {
            'annually': 12,
            'semi-annually': 6,
            'quarterly': 4,
            'bi-monthly': 2,
            'bi-weekly': 0.5,
        }
        values = []
        bd = self.env['hr.hn.benefit.deduction']
        for line in self.line_ids:
            amount = 0
            contract_id = self.env['hr.contract'].search([('employee_id','=',line.employee_id.id),('state','=','open')], limit=1)
            if not contract_id:
                raise ValidationError(f"El empleado {line.employee_id.name} no cuenta con un contrato vigente.")
            
            benefit_deduction = bd.search([('contract_id','=',contract_id.id),('rule_id','=',self.rule_id.id)])
            if benefit_deduction:
                raise ValidationError(f"Ya existe un beneficio/deduccion creada de {self.rule_id.name} para el contrato de {line.employee_id.name}.")
            
            if self.schedule_pay != contract_id.schedule_pay:
                raise ValidationError(f"El empleado {line.employee_id.name} cuenta con un pago programado distinto al que se quiere aplicar.")
            
            if line.amount < 1:
                raise ValidationError(f"El monto del empleado {line.employee_id.name} debe de ser mayor a cero.")
            
            if self.schedule_pay == 'weekly':
                fee_amount_apply = line.amount / (1/4)
            else:
                fee_amount_apply = line.amount / frequency_multiplier.get(self.schedule_pay, 1)

            if self.schedule_pay == 'bi-weekly':
                if self.apply_in == 'both':
                    amount = fee_amount_apply
                else:
                    amount = fee_amount_apply / 2
            else:
                amount = fee_amount_apply
            
            vals = {
                'category': self.category,
                'rule_id': self.rule_id.id,
                'state': 'progress',
                'periodicity': self.periodicity,
                'fee_amount': amount,
                'fee_amount_apply': line.amount,
                'description': line.description,
                'schedule_pay': self.schedule_pay,
                'apply_in': self.apply_in,
                'contract_id': contract_id.id,
                'start_date': self.start_date,
                'fee_numbers': self.fee_numbers
            }
            values.append(vals)

        bd.create(values)
        self.action_done()

class HrHnAssignBenefitDeduction(models.TransientModel):
    _name = 'hr.hn.assign.benefit.deduction.line'
    _description = "Lineas de asignación de beneficios y deduicciones"


    employee_id = fields.Many2one(string="Empleado", comodel_name="hr.employee")
    description = fields.Char(string="Descripción")
    amount = fields.Float(string="Monto")
    assign_id = fields.Many2one(string="", comodel_name="hr.hn.assign.benefit.deduction")