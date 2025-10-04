from odoo import fields, models

class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    hr_password = fields.Char(string="Contraseña")
    is_self_management = fields.Boolean(string="Habilitado para autogestión", default=False)
    is_accumulate_vacations = fields.Boolean(string="Acumula vacaciones", default=False)