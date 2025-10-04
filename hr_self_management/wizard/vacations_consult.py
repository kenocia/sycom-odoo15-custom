from odoo import api, fields, models, _
from datetime import date
from odoo.exceptions import AccessError, UserError, ValidationError

class VacationsConsult(models.TransientModel):
    _name = 'vacations.consult'
    _description = _('Consulta de vacaciones')

    employee_id = fields.Many2one(string="Empleado", comodel_name="hr.employee", domain=[('is_self_management','=',True)])
    password = fields.Char(string="Contraseña")
    years_of_service = fields.Integer(string="Años de servicio")
    vacation_days = fields.Integer(string="Dias de vacaciones")
    taken_vacation_days = fields.Integer(string="Dias de vacaciones gozadas")
    available_vacation_days = fields.Integer(string="Dias de vacaciones disponibles")
    
    def vacation_consult(self):
        self.years_of_service = 0
        self.vacation_days = 0
        self.taken_vacation_days = 0
        self.available_vacation_days = 0
        
        employee_validation = self.env['hr.employee'].search([('id','=',self.employee_id.id),('hr_password','=',self.password)])
        if not len(employee_validation) > 0:
            raise ValidationError('Credenciales invalidas')

        today = date.today()
        contract = self.env['hr.contract'].search([
            ('employee_id', '=', self.employee_id.id),
            ('state', '=', 'open'),
            ('date_start', '!=', False)
        ], limit=1)
        
        vacation_data = []

        if contract:
            emp = contract.employee_id
            years_of_service = today.year - contract.date_start.year

            if (today.month, today.day) < (contract.date_start.month, contract.date_start.day):
                years_of_service -= 1  # Restar un año si la fecha actual es antes de la fecha de inicio
            
            # Calcular días de vacaciones basados en años completos
            if years_of_service == 1:
                vacation_days = 10
            elif years_of_service == 2:
                if emp.is_accumulate_vacations:
                    vacation_days = min(10 + 12, 22)  # Acumulación permitida hasta 2 años
                else:
                    vacation_days = 12
            elif years_of_service == 3:
                if emp.is_accumulate_vacations:
                    vacation_days = min(12 + 15, 27)  # Acumulación permitida hasta 3 años
                else:
                    vacation_days = 15
            elif years_of_service >= 4:
                if emp.is_accumulate_vacations:
                    vacation_days = min(15 + 20, 35)  # Acumulación permitida hasta 4 años
                else:
                    vacation_days = 20
            else:
                vacation_days = 0
            
            # Restar días de vacaciones tomados (año actual y anterior si acumula)
            leave_type = self.env.ref('hr_self_management.leave_type_vacations')
            
            domain = [
                ('employee_id', '=', emp.id),
                ('holiday_status_id', '=', leave_type.id),
                ('state', '=', 'validate'),
            ]
            
            if emp.is_accumulate_vacations:
                # Considerar vacaciones tomadas en el año actual y el anterior
                domain.append(('date_from', '>=', date(today.year - 1, 1, 1)))
                domain.append(('date_to', '<=', date(today.year, 12, 31)))
            else:
                # Solo considerar vacaciones tomadas en el año actual
                domain.append(('date_from', '>=', date(today.year, 1, 1)))
                domain.append(('date_to', '<=', date(today.year, 12, 31)))
            
            taken_vacations = self.env['hr.leave'].search(domain).mapped('number_of_days')
            
            total_taken_vacations = sum(taken_vacations)
            available_vacation_days = max(vacation_days - total_taken_vacations, 0)
            
            vacation_data.append({
                'employee_id': emp.id,
                'employee_name': emp.name,
                'contract_id': contract.id,
                'contract_start_date': contract.date_start,
                'years_of_service': years_of_service,
                'vacation_days': vacation_days,
                'taken_vacation_days': total_taken_vacations,
                'available_vacation_days': available_vacation_days,
            })
            
            self.years_of_service = years_of_service
            self.vacation_days = vacation_days
            self.taken_vacation_days = total_taken_vacations
            self.available_vacation_days = available_vacation_days
        
        return {
            'context': self.env.context,
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'vacations.consult',
            'res_id': self.id,
            'view_id': False,
            'type': 'ir.actions.act_window',
            'target': 'new',
        }