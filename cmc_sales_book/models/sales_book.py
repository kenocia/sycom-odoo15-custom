from odoo import fields, models, api
from datetime import datetime
from odoo.exceptions import ValidationError, UserError

class HnSarSalesBook(models.Model):
    _name = 'sar.sales.book'
    _description = 'Libro de Ventas Fiscales del SAR Honduras'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Nombre', copy=False, required=True)

    state = fields.Selection(string='Estado', selection=[('draft', 'Borrador'),
                                                         ('computed', 'Calculado'),
                                                         ('validated', 'Validado')],
                             default='draft', copy=False, tracking=True)

    date_from = fields.Date(string="Fecha desde", required="True")

    date_to = fields.Date(string="Fecha hasta", required="True")

    moves_qty = fields.Integer(string="N. de Facturas", compute='_compute_moves_qty')

    refunds_qty = fields.Integer(string="N. de Notas de Crédito", compute='_compute_refunds_qty')

    taxed_total_15 = fields.Float(string="Total Gravado 15%", compute='_compute_totals')

    taxed_total_18 = fields.Float(string="Total Gravado 18%", compute='_compute_totals')

    total_sales = fields.Float(string="Total Ventas", compute='_compute_totals')

    taxed_total_amount = fields.Float(string="Ventas Gravadas", compute='_compute_totals')

    total_exempt_amount = fields.Float(string="Ventas Exentas", compute='_compute_totals')

    total_exonerated_amount = fields.Float(string="Ventas Exoneradas", compute='_compute_totals')

    tax_total = fields.Float(string="Total Impuestos", compute='_compute_totals')

    subtotal_sales = fields.Float(string="Subtotal Ventas", compute='_compute_totals')

    line_ids = fields.One2many(comodel_name='sale.book.line', inverse_name='book_id', string='Líneas')

    sales_type = fields.Selection(string='Traer ventas', selection=[('national', 'Locales'),
                                                                    ('international', 'Internacionales'),
                                                                    ('all', 'Todas')],
                                  default='all', copy=False)

    journal_ids = fields.Many2many(string='Diarios Contables', comodel_name='account.journal',
                                   domain=[('exclude_for_sales_book', '!=', True),
                                           ('type', '=', 'sale')])

    #--------------------------BUTTONS METHODS-----------------------------------

    def delete_lines(self):
        """
            This method clean all the lines of the sales book, it is called on all execution of get_invoices()
            function
        """
        for r in self:
            for line in r.line_ids:
                line.unlink()

            if r.state != 'draft':
                r.state = 'draft'

    def get_invoices(self):
        """
            This method will get all the invoices that applies for a sale book in the date range given by the user
        """

        #First we will clean all the lines
        self.delete_lines()

        for r in self:
            #Creating Initial Domain:
            domain = [('invoice_date', '>=', r.date_from),
                      ('invoice_date', '<=', r.date_to),
                      ('state', '=', 'posted'),
                      ('move_type', 'in', ('out_invoice','out_refund')),
                      ('journal_id.exclude_for_sales_book', '!=', True),
                      ('exclude_from_sales_books', '!=', True)]

            # Calculando de que diarios traer las ventas
            if r.journal_ids:
                journals = r.journal_ids.mapped('id')
                domain.append(('journal_id.id', 'in', journals))

            #Calculando que tipos de ventas traer y anadiendo al dominio
            if r.sales_type == 'national':
                domain.append(('partner_id.country_id.id', '=', self.env.company.country_id.id))
            elif r.sales_type == 'international':
                domain.append(('partner_id.country_id.id', '!=', self.env.company.country_id.id))


            #Fetching invoices that apply for create report lines
            invoices = self.env['account.move'].search(domain)

            print(len(invoices))

            #Creating the sales book lines
            for invoice in invoices:
                if invoice.move_type == 'out_invoice':
                    subtotal = (invoice.taxed_amount_signed_15 + invoice.taxed_amount_signed_18 + invoice.exempt_amount_signed + invoice.exonerated_amount_signed)
                    taxed_total_amount = invoice.taxed_amount_signed_15 + invoice.taxed_amount_signed_18
                    taxed_amount_signed_15 = invoice.taxed_amount_signed_15
                    total_exempt_amount = invoice.exempt_amount_signed
                    total_exonerated_amount = invoice.exonerated_amount_signed
                else:
                    subtotal = -1 * (invoice.taxed_amount_signed_15 + invoice.taxed_amount_signed_18 + invoice.exempt_amount_signed + invoice.exonerated_amount_signed)
                    taxed_total_amount = -1 * (invoice.taxed_amount_signed_15 + invoice.taxed_amount_signed_18)
                    taxed_amount_signed_15 = -1 * invoice.taxed_amount_signed_15
                    total_exempt_amount = -1 * invoice.exempt_amount_signed
                    total_exonerated_amount = -1 * invoice.exonerated_amount_signed

                r.line_ids = [(0, 0, {
                    'invoice_id': invoice.id,
                    'date': invoice.invoice_date,
                    'partner_id': invoice.partner_id.id,
                    'partner_rtn': invoice.partner_id.vat,
                    'cai': invoice.l10n_hn_edi_cai_id.name,
                    'move_type': invoice.move_type,
                    'invoice_number': invoice.name,
                    'taxed_total_15': taxed_amount_signed_15,
                    'taxed_total_18': invoice.taxed_amount_signed_18,
                    'taxed_total_amount': taxed_total_amount,
                    'total_exempt_amount': total_exempt_amount,
                    'total_exonerated_amount': total_exonerated_amount,
                    'tax_total': invoice.amount_tax_signed,
                    'subtotal': subtotal,
                    'total': invoice.amount_total_signed,
                    'n_oce': invoice.x_studio_no_de_orden_de_compra,
                    'oce': invoice.l10n_hn_edi_exempt_order,
                    'constancia_oce': invoice.l10n_hn_edi_exempt_certificate,
                    'registro_sag': invoice.l10n_hn_edi_sag,
                })]

            r.state = 'computed'

        return True

    def action_validate(self):
        """
            This function change the state of report to validated when called through form validate button
        """
        for r in self:
            r.state = 'validated'

    #------------------------------ EXCEL PRINT FUNCTION----------------------------------------------
    def sales_book_excel_report(self):

        data = {}

        return self.env.ref('cmc_sales_book.sar_sales_book_excel_report_action').report_action(self, data=data)

    # --------------------------------------COMPUTED FIELDS METHODS-----------------------------------

    @api.depends('line_ids')
    def _compute_moves_qty(self):
        """
            This function will compute the total of movements in the sales book.
        """

        for r in self:
            r.moves_qty = len(r.mapped('line_ids').filtered(lambda line: line.move_type == 'out_invoice'))

    @api.depends('line_ids')
    def _compute_refunds_qty(self):
        """
            This function will compute the total of movements in the sales book.
        """

        for r in self:
            r.refunds_qty = len(r.mapped('line_ids').filtered(lambda line: line.move_type == 'out_refund'))

    @api.depends('line_ids.total')
    def _compute_totals(self):
        """
            This function will compute the totals of the movements obtained in the sales book.
        """
        for r in self:
            r.taxed_total_15 = sum(r.line_ids.mapped('taxed_total_15'))
            r.taxed_total_18 = sum(r.line_ids.mapped('taxed_total_18'))
            r.taxed_total_amount = r.taxed_total_15 + r.taxed_total_18
            r.total_exempt_amount = sum(r.line_ids.mapped('total_exempt_amount'))
            r.total_exonerated_amount = sum(r.line_ids.mapped('total_exonerated_amount'))
            r.tax_total = sum(r.line_ids.mapped('tax_total'))
            r.subtotal_sales = r.taxed_total_amount + r.total_exempt_amount
            r.total_sales = r.total_exempt_amount + r.total_exonerated_amount + r.taxed_total_amount + r.tax_total

    # ------------------------------ CONTRAINTS----------------------------------------------
    @api.constrains('date_from', 'date_to')
    def _check_sar_book_dates(self):
        for r in self:
            if r.date_to and r.date_from:
                if r.date_to < r.date_from:
                    raise ValidationError('La fecha Final no puede ser menor que la fecha inicial, por favor cambie la fecha')

    @api.ondelete(at_uninstall=False)
    def unlink_if_book_state(self):
        for r in self:
            if r.state == 'validated':
                raise UserError('No puedes borrar libros ya validados, reestablece a borrador para eliminar este libro')


#-------------------MODELO DE LAS LINEAS DEL LIBRO ------------------------------
class HnSarSalesBookLine(models.Model):
    _name = 'sale.book.line'
    _description = "Línea de detalle del libro de ventas."
    _order = 'date asc'

    book_id = fields.Many2one(comodel_name='sar.sales.book', string='Libro de Ventas Asociado')

    invoice_id = fields.Many2one(comodel_name="account.move", string='Factura')

    date = fields.Date(string='Fecha')

    partner_id = fields.Many2one(comodel_name='res.partner', string='Cliente')

    partner_rtn = fields.Char(string='RTN')

    cai = fields.Char(string='CAI')

    invoice_number = fields.Char(string='# Factura')

    taxed_total_15 = fields.Float(string="Total Gravado 15%")

    taxed_total_18 = fields.Float(string="Total Gravado 18%")

    taxed_total_amount = fields.Float(string="Total Gravado")

    total_exempt_amount = fields.Float(string="Total Exento")

    total_exonerated_amount = fields.Float(string="Total Exonerado")

    tax_total = fields.Float(string="Impuestos")

    subtotal = fields.Float(string="Subtotal")

    total = fields.Float(string="Total")

    # Campos exoneración
    n_oce = fields.Char(string='No de Orden de Compra')

    oce = fields.Char(string='Orden de compra exenta')

    constancia_oce = fields.Char(string='Constancia Registro Exonerada')

    registro_sag = fields.Char(string='Registro Sag')

    move_type = fields.Selection(string="Tipo de movimiento", selection=[('out_invoice','Factura'),('out_refund','Nota de crédito')])