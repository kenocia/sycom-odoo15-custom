from odoo import _, api, fields, models
from odoo.exceptions import UserError


class Stockmove(models.Model):
    _inherit = 'stock.move'

    @api.model
    def default_standard_price(self):
        return self.product_id.standard_price
    
    costo = fields.Float(string="Costo")

    
    @api.onchange('product_id')
    def onchange_product_id(self):
        self.costo = self.product_id.standard_price

    @api.model
    def create(self,vals):
        res = super(Stockmove,self).create(vals)
        res.onchange_product_id()
        return res