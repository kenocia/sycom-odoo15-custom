from odoo import models, fields, api, _


class HrLeaveType(models.Model):
    _inherit = 'hr.leave.type'

    is_self_management = fields.Boolean(string="Habilitado para autogestión", default=False)
    