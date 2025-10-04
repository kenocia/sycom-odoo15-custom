{
    'name': 'Product Price Security',
    'version': '1.0',
    'category': 'Sales',
    'summary': 'Restrict price modification on sale orders and invoices',
    'depends': ['sale_management', 'account'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        #'views/res_users_view.xml',
    ],
    'installable': True,
}
