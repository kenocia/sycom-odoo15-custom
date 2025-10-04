from odoo import _, api, fields, models, tools


class AccountJournal(models.Model):
    _inherit = 'account.journal'

    # Definición de cinco campos Many2one para diferentes tipos de secuencias de números que se utilizarán en las transacciones financieras

    debit_sequence_id = fields.Many2one(comodel_name='ir.sequence', string='Secuencia de Debitos')
    credit_sequence_id = fields.Many2one(comodel_name='ir.sequence', string='Secuencia de Creditos')
    transference_sequence_id = fields.Many2one(comodel_name='ir.sequence', string='Secuencia de Transferencias')
    deposit_sequence_id = fields.Many2one(comodel_name='ir.sequence', string='Secuencia de Depositos')
    cheq_sequence_id = fields.Many2one(comodel_name='ir.sequence', string='Secuencia de Cheques')

    # Este código define una clase personalizada 'AccountJournal' que hereda de la clase base 'account.journal' en Odoo.
    # La clase personalizada agrega cinco campos Many2one que apuntan a diferentes modelos de secuencia 'ir.sequence' de Odoo.
    # Los campos se utilizan para generar automáticamente números de secuencia para diferentes tipos de transacciones financieras.
    # Al definir estos campos, se puede aprovechar la funcionalidad de Odoo para gestionar automáticamente los números de secuencia.