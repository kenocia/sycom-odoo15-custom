# -*- coding: utf-8 -*-
# Part of SysNeo. See LICENSE file for full copyright and licensing details.

{
    'name': 'Multi Branch for Close Box',
    'version': '15.0.1.0.0',
    'category': 'Accounting',
    'sequence': 14,
    'summary': 'Multi Branch for Close Box',
    'author': 'Sysneo Consulting',
    'website': 'https://sysneo.pe',
    'license': 'AGPL-3',
    'depends': [
        'account_close_box',
        'branch',
    ],
    'data': [
        'security/branch_security.xml',
        'views/account_close_box_views.xml',
    ],
    'installable': True,
}
