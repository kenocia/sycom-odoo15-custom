# -*- coding: utf-8 -*-
# Part of SysNeo. See LICENSE file for full copyright and licensing details.

from odoo import _, api, exceptions, fields, models
from odoo.exceptions import UserError, ValidationError

import logging
_logger = logging.getLogger(__name__)

class SaleOrder(models.Model):
    _inherit = 'sale.order'
    
    def validate_cost_price_min(self):
        message = []
        
        for line in self.order_line:
            product_price_cost_line = line.get_product_price_cost_line()
            if line.price_unit < product_price_cost_line:
                message.append("El precio de venta no debe ser menor al precio de coste del producto {}".format(line.product_id.name))
                               
        if not message:
            return
        
        raise UserError( "\n".join(message) )
    
    def action_confirm(self):
        for order in self:
            order.validate_cost_price_min()
            
        return super(SaleOrder, self).action_confirm()
    
class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'
    
    def get_product_price_cost_line(self):
        product_cost_price = self.product_id.standard_price
        product_qty_unit = self.product_uom._compute_quantity(1, self.product_id.uom_id)
        product_price_cost_line_unit = product_qty_unit * product_cost_price
        return product_price_cost_line_unit

    @api.onchange('price_unit')
    def _onchange_price_unit_min(self):
        
        for line in self:
            product_price_cost_line = line.get_product_price_cost_line()
            
            if line.price_unit < product_price_cost_line:
                return {
                    'warning': {
                        'title': 'Advertencia',
                        'message': "El precio de venta no debe ser menor al precio de coste del producto {}".format(line.product_id.name)
                    },
                }