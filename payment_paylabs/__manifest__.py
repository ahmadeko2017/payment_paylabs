# -*- coding: utf-8 -*-
{
    'name': 'Payment Provider: Paylabs',
    'version': '1.0.0',
    'category': 'Accounting/Payment',
    'sequence': 350,
    'summary': 'Paylabs: All-in-One Payment Solutions - Your Seamless and Trusted Payment Gateway',
    'description': """
<p>Paylabs is an all-in-one payment gateway based in Indonesia, trusted by 6,000+ merchants.</p>
<p>This module provides integration with Paylabs Payment Gateway, supporting various payment methods including QRIS and major Virtual Accounts.</p>
    """,
    'author': 'Paylabs',
    'website': 'https://paylabs.co.id',
    'license': 'LGPL-3',
    'depends': ['payment', 'account', 'sale', 'website'],
    'data': [
        'security/ir.model.access.csv',
        'views/payment_provider_views.xml',
        'views/payment_paylabs_templates.xml',
        'views/account_move_views.xml',
        'views/sale_order_views.xml',
        'views/sale_portal_templates.xml',
        'data/ir_cron_data.xml',
        'data/payment_method_data.xml',
        'data/payment_provider_data.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'payment_paylabs/static/src/css/payment_paylabs.css',
            'payment_paylabs/static/src/js/payment_form.js',
        ],
    },
    'images': ['static/description/banner.png', 'static/description/icon.png'],
    'installable': True,
    'auto_install': False,
    'application': False,
    'post_init_hook': 'post_init_hook',
}
