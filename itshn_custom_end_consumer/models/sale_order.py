from odoo import models, fields, api

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    final_consumer_name = fields.Char(string="Nombre consumidor final")
    final_consumer_rtn = fields.Char(string="RTN consumidor final")
    is_special_customer = fields.Boolean(
        string="Es cliente especial",
        related='partner_id.is_special_customer',
        store=True,
    )

    def _prepare_invoice(self):
        """
        Sobreescribir para transferir los campos de consumidor final a la factura.
        """
        invoice_vals = super(SaleOrder, self)._prepare_invoice()
        invoice_vals.update({
            'final_consumer_name': self.final_consumer_name,
            'final_consumer_rtn': self.final_consumer_rtn,
        })
        return invoice_vals
