# -*- encoding: utf-8 -*-
from odoo import api, fields, models

class HnAccountMoveInherit(models.Model):
    _inherit = 'account.move'

    #Libros de Compra y Venta
    exclude_from_purchase_books = fields.Boolean(string='Excluir de los libros de compras',
                                                 help="Si marca esta casilla, este movimiento no será tomado en cuenta para los libros de compras")