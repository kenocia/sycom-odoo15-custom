# -*- coding: utf-8 -*-
# Part of SysNeo. See LICENSE file for full copyright and licensing details.

{
    'name': 'Multi Branch for Journal Account',
    'version': '15.0.1.0.0',
    'category': 'Accounting',
    'sequence': 14,
    'summary': '',
    'author': 'Sysneo Consulting',
    'website': 'https://sysneo.pe',
    'license': 'AGPL-3',
    'depends': [
        'account',
        'branch',
    ],
    'data': [
        'security/branch_security.xml',
        'views/account_journal_views.xml',
        'views/res_branch_views.xml',
    ],
    'installable': True,
}
