from odoo import models, fields, api

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    # Campos requeridos para reportes
    tiempo_entrega = fields.Integer( string='Tiempo de entrega', default=90 )
    porcentaje_seguridad = fields.Float(string='Porcentaje de seguridad')