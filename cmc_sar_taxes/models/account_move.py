# -*- encoding: utf-8 -*-
from odoo import api, fields, models

class HnAccountMoveInherit(models.Model):
    _inherit = 'account.move'

    #Subtotales Fiscales
    discount_rebate = fields.Float(string="Descuento y Rebaja", compute='_compute_sar_taxes',
                                   help="Total de descuentos o rebajas otorgadas al cliente en esta factura")

    exonerated_amount = fields.Float(string="Importe Exonerado", compute='_compute_sar_taxes',
                                     help="Importe total exonerado en esta factura")

    exempt_amount = fields.Float(string="Importe Exento", compute='_compute_sar_taxes',
                                 help="Importe total exento al cliente en esta factura")

    taxed_amount_15 = fields.Float(string="Importe Gravado 15%", compute='_compute_sar_taxes',
                                   help="Importe total de la factura afectado por el impuesto del 15%")

    taxed_amount_18 = fields.Float(string="Importe Gravado 18%", compute='_compute_sar_taxes',
                                   help="Importe total de la factura afectado por el impuesto del 18%")

    taxed_amount_boletin = fields.Float(string="Importe Boletin", compute='_compute_sar_taxes')

    taxed_amount_signed_15 = fields.Float(string="Importe Gravado 15% en Moneda Local", compute='_compute_sar_taxes',
                                          help="Importe total de la factura afectado por el impuesto del 15% en moneda local")

    taxed_amount_signed_18 = fields.Float(string="Importe Gravado 18% en Moneda Local", compute='_compute_sar_taxes',                       store=True, copy=False,
                                          help="Importe total de la factura afectado por el impuesto del 18% en moneda local")

    exonerated_amount_signed = fields.Float(string="Importe Exonerado en Moneda Local", compute='_compute_sar_taxes',
                                            help="Importe total exonerado en esta factura en moneda local")

    exempt_amount_signed = fields.Float(string="Importe Exento en Moneda Local", compute='_compute_sar_taxes',
                                        help="Importe total exento al cliente en esta factura en moneda local")

    @api.depends('amount_total')
    def _compute_sar_taxes(self):
        """
            This function overrides the original _compute_amount method to add the computation of the Honduras
            taxes and other legal data required by the SAR.
        """

        for invoice in self:

            # Recorriendo la factura, creamos variables para ir sumando valores
            discount_rebate = 0
            exonerated_amount = 0
            exempt_amount = 0
            taxed_amount_15 = 0
            taxed_amount_18 = 0
            taxed_amount_boletin = 0
            taxed_amount_signed_15 = 0
            taxed_amount_signed_18 = 0
            exonerated_amount_signed = 0
            exempt_amount_signed = 0

            if invoice.move_type not in ['entry', 'in_receipt', 'out_receipt']:
                # Sacando Valores Grabados
                for line in invoice.invoice_line_ids:

                    for tax in line.tax_ids:
                        if tax.taxed_amount_15:
                            taxed_amount_15 += line.price_subtotal
                            taxed_amount_signed_15 += invoice.currency_id._convert(line.price_subtotal, line.company_currency_id, invoice.company_id, invoice.invoice_date, True)
                        elif tax.taxed_amount_18:
                            taxed_amount_18 += line.price_subtotal
                            taxed_amount_signed_18 += invoice.currency_id._convert(line.price_subtotal, line.company_currency_id, invoice.company_id, invoice.invoice_date, True)
                        elif tax.taxed_boletin:
                            #Este ya va convertido a lempiras de un solo
                            taxed_amount_boletin += invoice.currency_id._convert(line.price_subtotal, line.company_currency_id, invoice.company_id, invoice.invoice_date, True)
                        elif tax.exempt_amount:
                            exempt_amount += line.price_subtotal
                            exempt_amount_signed += invoice.currency_id._convert(line.price_subtotal, line.company_currency_id, invoice.company_id, invoice.invoice_date, True)
                        elif tax.exonerated_amount:
                            exonerated_amount += line.price_subtotal
                            exonerated_amount_signed += invoice.currency_id._convert(line.price_subtotal, line.company_currency_id, invoice.company_id, invoice.invoice_date, True)

                    # Sacando Descuentos y Rebajas
                    if line.discount > 0:
                        discount_rebate += (line.price_unit * line.discount) / 100			

            # Con los valores obtenidos de los blucles anteriores, establecemos los valores finales al registro/factura
            invoice.taxed_amount_15 = taxed_amount_15
            invoice.taxed_amount_18 = taxed_amount_18
            invoice.exempt_amount = exempt_amount
            invoice.exonerated_amount = exonerated_amount
            invoice.discount_rebate = discount_rebate
            invoice.taxed_amount_signed_15 = taxed_amount_signed_15
            invoice.taxed_amount_signed_18 = taxed_amount_signed_18
            invoice.exempt_amount_signed = exempt_amount_signed
            invoice.exonerated_amount_signed = exonerated_amount_signed
            invoice.taxed_amount_boletin = taxed_amount_boletin