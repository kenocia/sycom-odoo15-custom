from odoo import api, fields, models

class HnAccountTaxInherit(models.Model):
    _inherit = 'account.tax'

    exonerated_amount = fields.Boolean(string="Impuesto de Exoneración",
                                       help="Marca esta casilla para que los productos marcados con este impuesto afecten el cálculo del monto exonerado en los documentos fiscales")

    exempt_amount = fields.Boolean(string="Importe Exento",
                                   help="Marca esta casilla para que los productos marcados con este impuesto afecten el cálculo del monto exento en los documentos fiscales")

    taxed_amount_15 = fields.Boolean(string="Gravado 15%",
                                     help="Marca esta casilla para que los productos marcados con este impuesto afecten el cálculo del monto gravado al 15% en los documentos fiscales")

    taxed_amount_18 = fields.Boolean(string="Gravado 18%",
                                     help="Marca esta casilla para que los productos marcados con este impuesto afecten el cálculo del monto gravado al 18% en los documentos fiscales")

    taxed_boletin = fields.Boolean(string="Impuesto Boletin")