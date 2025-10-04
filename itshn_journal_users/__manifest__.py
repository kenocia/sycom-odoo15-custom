{
    'name': 'ITSHN Journal Users',
    'version': '1.0',
    'summary': 'Asignar diarios específicos a usuarios en facturas',
    'category': 'Accounting',
    'depends': ['base', 'account'],
    'data': [
        'views/res_users_view.xml',
        #'views/account_move_view.xml',
        'security/ir.model.access.csv',
    ],
    'installable': True,
    'auto_install': False,
}
