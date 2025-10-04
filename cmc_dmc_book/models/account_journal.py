from odoo import fields,models

class HnAccountJournalInh(models.Model):
    _inherit = 'account.journal'

    #NEW FIELDS
    import_journal_dmc_book = fields.Boolean(string="Usar para Facturas de Importación",
                                     help="Las facturas de los diarios que tengan esta casilla marcada apareceran en la hoja del detalle de importaciones del libro de DMC")