{
    "name": "Partial Reconcile",
    "version": "15.0.1.0",
    "category": "Accounting",
    "summary": "Partial Manual Reconcile",
    "author": "Soluciones CMC",
    "website": "https://solucionescmc.net",
    "depends": [
        "account",
        "gs_bank",
    ],
    "data": [
        "views/account_move_views.xml",
        "views/bank_transaction_line_views.xml"
    ],
    "assets": {
        "web.assets_backend": [
            "/partial_manual_reconcile/static/src/js/reconciliation_model.js",
        ],
    },
    "application": True,
    "installable": True,
    "license": "LGPL-3",
}
