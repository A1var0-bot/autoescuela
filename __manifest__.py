# -*- coding: utf-8 -*-
{
    'name': "Autoescuela",

    'summary': "Gestión de autoescuelas: profesores, alumnos y exámenes",

    'description': """
Aplicación para gestionar una red de autoescuelas: autoescuelas, profesores,
alumnos y exámenes. El código de examen se genera con una secuencia
(SGE00001, SGE00002...). Incluye los perfiles Gestor y Director y un informe
HTML/PDF por modelo.
    """,

    'author': "Álvaro Monjas, Alessandro Silva.",
    'website': "https://github.com/",

    'category': 'Autoescuela',
    'version':  '17.0.1.0.0',,
    'license': 'LGPL-3',

    'depends': ['base'],

    'data': [
        'security/autoescuela_security.xml',
        'security/ir.model.access.csv',
        'data/autoescuela_sequence.xml',
        'views/autoescuela_autoescuela_view.xml',
        'views/autoescuela_profesor_view.xml',
        'views/autoescuela_alumno_view.xml',
        'views/autoescuela_examen_view.xml',
        'views/autoescuela_menus.xml',
        'reports/autoescuela_autoescuela_report.xml',
        'reports/autoescuela_profesor_report.xml',
        'reports/autoescuela_alumno_report.xml',
        'reports/autoescuela_examen_report.xml',
    ],

    'application': True,
    'installable': True,
}