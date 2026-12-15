# -*- coding: utf-8 -*-
{
    'name': "autoescuela",

    'summary': "Gestión de autescuelas",

    'description': """
Gestión de toda la autoescuela, profesores, alumnos y exámenes
    """,

    'author': "Ryad y Christian",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Autoescuela',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'views/views.xml',
        'views/templates.xml',
        'views/autoescuela_menus.xml',
        'data/autoescuela_sequence.xml',
        'reports/autoescuela_alumno_report.xml',
        'reports/autoescuela_autoescuela_report.xml',
        'reports/autoescuela_profesor_report.xml',
        'reports/autoescuela_examen_report.xml',
        
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],

    'installable': True,
    'application': True,

}

