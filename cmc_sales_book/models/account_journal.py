from odoo import fields,models

class HnAccountJournalInh(models.Model):
    _inherit = 'account.journal'

    #NEW FIELDS
    exclude_for_sales_book = fields.Boolean(string="Excluir de Libro de Ventas",
                                             help="Marca esta casilla para que los movimientos apuntados en este diario no sean tomados en cuenta en la emisión del libro de ventas")