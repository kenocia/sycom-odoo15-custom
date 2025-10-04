# -*- coding: utf-8 -*-
# Part of SysNeo. See LICENSE file for full copyright and licensing details.

{
    'name': 'Credit Cash Account',
    'version': '15.0.1.0.0',
    'category': 'Accounting',
    'sequence': 14,
    'summary': '',
    'author': 'Sysneo Consulting',
    'website': 'https://sysneo.pe',
    'license': 'AGPL-3',
    'depends': [
        'account',
        'account_journal_multi_branch'
    ],
    'data': [
        'views/account_journal_views.xml',
        'views/account_payment_term_views.xml',
        'views/res_partner_views.xml',
    ],
    'installable': True,
}
