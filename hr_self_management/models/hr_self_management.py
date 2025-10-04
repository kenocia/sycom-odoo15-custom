from odoo import models, fields, api, _


class HrSelfManagement(models.Model):
    _name = 'hr.self.management'
    _description = _('Hr Self Management')

    name = fields.Char(string="Nombre", default="Name")
    