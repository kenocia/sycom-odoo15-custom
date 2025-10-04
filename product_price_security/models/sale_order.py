from odoo import models, api, exceptions

class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'
    
    @api.onchange('product_id')
    def product_id_change(self):
        res = super(SaleOrderLine, self).product_id_change()
        if not self.env.user.can_modify_product_price:
            self.price_unit = self.product_id.lst_price
        return res

    @api.onchange('price_unit')
    def price_unit_change(self):
        if self.product_id.type == 'product':
            if not self.env.user.can_modify_product_price and self.price_unit != self.product_id.lst_price:
                self.price_unit = self.product_id.lst_price
                return {
                    'warning': {
                        'title': "Permiso Denegado",
                        'message': "No tienes permiso para modificar el precio del producto. El precio se ha restablecido al precio de venta del producto.",
                    },
                }
        return {}
