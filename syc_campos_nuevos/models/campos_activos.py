from odoo import models, fields, api


class camposactivos(models.Model):
    _inherit = 'account.asset'

    serie_activo = fields.Char(string="No Serie")
    marca_activo = fields.Char(string="Marca")
    modelo_activo = fields.Char(string="Modelo")
    asignado_a = fields.Many2one('hr.employee', string="Asignado a")
    departamento = fields.Char(string="Departamento")
    localidad = fields.Char(string="Localidad")