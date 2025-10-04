from odoo import models, api, exceptions

class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'
    
    @api.onchange('product_id')
    def _onchange_product_id(self):
        super(AccountMoveLine, self)._onchange_product_id()
        if not self.env.user.can_modify_product_price:
            self.price_unit = self.product_id.lst_price
            
    @api.onchange('price_unit')
    def _onchange_price_unit(self):
        if self.product_id.type == 'product':
            if not self.env.user.can_modify_product_price and self.price_unit != self.product_id.lst_price:
                original_price = self.price_unit
                self.price_unit = self.product_id.lst_price
                return {
                    'warning': {
                        'title': "Permission Denied",
                        'message': f"You do not have permission to modify the product price. The price has been reset from {original_price} to {self.product_id.lst_price}.",
                    },
                }
        return {}
