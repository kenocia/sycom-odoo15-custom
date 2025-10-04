# -*- coding: utf-8 -*-
{
    'name': "Campos nuevos productos",
    'version':'15.0.0.0.1',
    'author':'IT Solutions',
    'depends': ['stock','product','account','base',
        'account_asset','hr'],
    'license':'AGPL-3',
    'instalable': True,
    'application': False,
    'auto_install':False,

    "data":[
        'views/views.xml',
        'views/view_producto.xml'
    ],

}
