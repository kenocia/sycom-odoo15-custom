# -*- coding: utf-8 -*-
# Part of SysNeo. See LICENSE file for full copyright and licensing details.

from odoo import _, api, exceptions, fields, models
from odoo.exceptions import UserError, ValidationError

import logging
_logger = logging.getLogger(__name__)

class SaleOrder(models.Model):
    _inherit = 'sale.order'
    
    def validate_user_discount(self):
        message = []
        discount_max = self.env.user.discount_max
        
        for line in self.order_line:
            if line.discount > discount_max:
                message.append("El descuento del {} % no es válido para {}".format(line.discount, line.name))
                               
        if not message:
            return
        
        message.append( "El usuario solo puede dar descuento hasta el {} %".format(discount_max))
        
        raise UserError( "\n".join(message) )
    
    def action_confirm(self):
        for order in self:
            order.validate_user_discount()
            
        return super(SaleOrder, self).action_confirm()
    
class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    @api.onchange('discount')
    def _onchange_discount_user(self):
        
        for line in self:
            discount_max = self.env.user.discount_max
            
            if line.discount > discount_max:
                raise UserError("Descuento no válido. El usuario solo puede dar descuento hasta el {} %".format(discount_max))
                # return {
                #     'warning': {
                #         'title': 'Advertencia',
                #         'message': "Descuento no válido. El usuario solo puede dar descuento hasta el {} %".format(discount_max)
                #     },
                # }