# -*- coding: utf-8 -*-

{
    'name': 'Secuencia Boleta de Compra',
    'version': '14.0.4.0.0',
    'category': 'Accounting',
    'summary': 'Secuencia y detalles fiscales para boleta de compra',
    'description': 'Secuencia fiscal para la boleta de compra',
    'sequence': '1',
    'author': 'IT Solutions',
    'depends': ['account'],
    'demo': [],
    'data': [
        #'data/account_data.xml',
        'views/account_journal.xml',
        'views/ir_sequence.xml',
        'views/account_move.xml',
        #'report/invoice.xml',
    ],
    'qweb': [],
    'license': 'OPL-1',
    'installable': True,
    'application': False,
    'auto_install': False,
}
