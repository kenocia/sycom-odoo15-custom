# -*- coding: utf-8 -*-
# Part of SysNeo. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api
from odoo.exceptions import UserError

import logging
_logger = logging.getLogger(__name__)

class AccountPayment(models.Model):
    _inherit = 'account.payment'
    
    reference_transfer_click = fields.Char(
        string="Referencia",
        help="Referencia de la transferencia o compra click. La validación será insensible a mayúsculas/minúsculas.",
    )
    is_transfer = fields.Boolean(string="Es Transferencia", related='journal_id.is_transfer', store=True)
    is_click_purchase = fields.Boolean(string="Es Compra Click", related='journal_id.is_click_purchase', store=True)

    def set_validate_reference_transfer_click(self):
        """ Verifica si el diario es de tipo transferencia o compra click. """
        return self.journal_id.is_transfer or self.journal_id.is_click_purchase

    @api.constrains('reference_transfer_click')
    def _check_reference_transfer_click(self):
        for record in self:
            if not record.set_validate_reference_transfer_click():
                return

            if not record.reference_transfer_click:
                raise UserError("Usted debe ingresar la referencia de la transferencia o compra click")

            # Convertimos la referencia ingresada a mayúsculas
            reference_upper = record.reference_transfer_click.upper()

            # Buscamos todas las referencias en el mismo diario
            domain = [('journal_id', '=', record.journal_id.id)]
            payments = self.env['account.payment'].search(domain)

            # Convertimos cada referencia encontrada a mayúsculas y verificamos duplicados
            for payment in payments:
                if payment.id != record.id and payment.reference_transfer_click and payment.reference_transfer_click.upper() == reference_upper:
                    raise UserError("La referencia de la transferencia o compra click ya existe")

            _logger.error("Validación completada para referencia: %s", reference_upper)

    @api.model_create_multi
    def create(self, vals_list):
        """ Asegura que los valores de la referencia se almacenen tal como los ingresa el usuario. """
        return super().create(vals_list)

    def write(self, vals):
        """ Mantiene el valor de la referencia tal como lo ingresa el usuario. """
        return super().write(vals)
