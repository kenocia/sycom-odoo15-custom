from odoo import models, api
from odoo.exceptions import ValidationError

class AccountMove(models.Model):
    _inherit = 'account.move'

    def action_post(self):
        for move in self:
            # Verificar solo facturas de venta
            if move.move_type == 'out_invoice':
                fiscal_position = move.fiscal_position_id
                # Si la posición fiscal de la factura o algún impuesto requiere validación
                if (fiscal_position and fiscal_position.posicion_exonerada) or any(
                    tax.impuesto_exonerado for line in move.invoice_line_ids for tax in line.tax_ids):
                    if not move.l10n_hn_edi_exempt_order:
                        raise ValidationError(
                            "Validar los campos de registros de Exoneración."
                        )
                    if not move.l10n_hn_edi_exempt_certificate:
                        raise ValidationError(
                            "Validar los campos de registros de Exoneración."
                        )
                    if not move.l10n_hn_edi_sag:
                        raise ValidationError(
                            "Validar los campos de registros de Exoneración."
                        )
        # Llamar a la funcionalidad original para confirmar la factura
        return super(AccountMove, self).action_post()