# -*- coding: utf-8 -*-
{
    'name': "Campos unicos Clientes",
    'summary': """Gestion de campos unicos""",
    'license': 'AGPL-3',
    'category': 'Sales',
    #'images': ['static/description/customer_credit_limit.png'],
    'version': '15.0.1.0.0',
    'depends': ['sale_management'],
    'data': [
        #'security/ir.model.access.csv',
        "views/res_partner.xml"
    ],
    'installable': True,
    'auto_install': False,
}
