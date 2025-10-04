# -*- coding: utf-8 -*-
# Part of SysNeo. See LICENSE file for full copyright and licensing details.

{
    'name': 'Account Payment Credit Card',
    'version': '15.0.1.0.0',
    'category': 'Accounting',
    'sequence': 14,
    'summary': 'Account Payment Credit Card',
    'author': 'Sysneo Consulting',
    'website': 'https://sysneo.pe',
    'license': 'AGPL-3',
    'depends': [
        'account',
    ],
    'data': [
        'wizard/account_payment_register_views.xml',
        'views/account_journal_views.xml',
        'views/account_payment_views.xml',
    ],
    'installable': True,
}