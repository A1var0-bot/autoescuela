# -*- coding: utf-8 -*-
from datetime import date

from dateutil.relativedelta import relativedelta

from odoo import api, fields, models, _


class Autoescuela(models.Model):
    _name = 'autoescuela.autoescuela'
    _description = 'Permite definir las características de una autoescuela'
    _order = 'name'

    name = fields.Char(string='Nombre de la autoescuela', required=True)
    domicilio = fields.Char(string='Domicilio')
    localidad = fields.Char(string='Localidad')
    provincia = fields.Char(string='Provincia')
    # M2M: un examen puede estar en varias autoescuelas y una autoescuela tiene varios exámenes.
    # Se fija la misma tabla intermedia que en autoescuela.examen para que las dos
    # caras de la relación estén sincronizadas.
    examen_ids = fields.Many2many(
        'autoescuela.examen',
        relation='autoescuela_examen_rel',
        column1='autoescuela_id',
        column2='examen_id',
        string='Exámenes',
        help='Exámenes realizados o pendientes de realizar en la autoescuela')
    profesor_ids = fields.One2many(
        'autoescuela.profesor', 'autoescuela_id', string='Profesores asignados',
        help='Profesores que trabajan en la autoescuela')
    alumno_ids = fields.One2many(
        'autoescuela.alumno', 'autoescuela_id', string='Alumnos matriculados',
        help='Alumnos matriculados en la autoescuela')
    contacto = fields.Char(string='Contacto', help='Teléfono de contacto de la autoescuela')


class Profesor(models.Model):
    _name = 'autoescuela.profesor'
    _description = 'Permite definir las características de un profesor de autoescuela'
    _order = 'name'

    name = fields.Char(string='Nombre del profesor', required=True,
                       help='Nombre y apellidos del profesor')
    dni = fields.Char(string='DNI del profesor', required=True)
    coche = fields.Char(string='Coche del profesor',
                        help='Coche asociado al profesor y con el que trabaja')
    matricula = fields.Char(string='Matrícula del coche')
    autoescuela_id = fields.Many2one('autoescuela.autoescuela', string='Autoescuela asignada')
    incorporacion = fields.Date(string='Fecha de incorporación',
                                help='Fecha de incorporación del profesor a la autoescuela')
    # Campo computado: se calcula a partir de la fecha de incorporación
    antiguedad = fields.Integer(string='Antigüedad', compute='_compute_antiguedad',
                                help='Años completos que lleva el profesor en la autoescuela')
    alumno_ids = fields.One2many('autoescuela.alumno', 'profesor_id',
                                 string='Alumnos del profesor')

    # Restricción SQL: no puede haber dos profesores con el mismo DNI
    _sql_constraints = [
        ('dni_unique', 'UNIQUE(dni)', 'Ya existe un profesor con ese DNI.'),
    ]

    @api.depends('incorporacion')
    def _compute_antiguedad(self):
        hoy = date.today()
        for profesor in self:
            if profesor.incorporacion:
                profesor.antiguedad = relativedelta(hoy, profesor.incorporacion).years
            else:
                profesor.antiguedad = 0


class Alumno(models.Model):
    _name = 'autoescuela.alumno'
    _description = 'Permite definir las características de un alumno'
    _order = 'name'

    name = fields.Char(string='Nombre del alumno', required=True,
                       help='Nombre y apellidos del alumno')
    dni = fields.Char(string='DNI del alumno', required=True)
    autoescuela_id = fields.Many2one('autoescuela.autoescuela', string='Autoescuela',
                                     help='Autoescuela en la que está matriculado')
    profesor_id = fields.Many2one('autoescuela.profesor', string='Profesor habitual',
                                  help='Profesor que imparte clase al alumno')
    examen_ids = fields.One2many('autoescuela.examen', 'alumno_id', string='Exámenes',
                                 help='Exámenes realizados o pendientes de realizar')
    domicilio = fields.Char(string='Domicilio', help='Domicilio donde vive el alumno')
    matricula = fields.Char(string='Número de matrícula',
                            help='Número de matrícula en la autoescuela')

    # Restricción SQL: no puede haber dos alumnos con el mismo número de matrícula
    _sql_constraints = [
        ('matricula_unique', 'UNIQUE(matricula)',
         'Ya existe un alumno con ese número de matrícula.'),
    ]


class Examen(models.Model):
    _name = 'autoescuela.examen'
    _description = 'Permite definir las características de un examen de conducir realizado o pendiente de realizar'
    _order = 'fecha desc, name desc'

    # campo autoincrementado por una secuencia definida en 'data/autoescuela_sequence.xml'
    # (sin tracking=True: ese parámetro solo sirve si el modelo hereda de mail.thread)
    name = fields.Char('Código del Examen', default=lambda self: _('Autogenerado'),
                       copy=False, readonly=True)
    fecha = fields.Date(string='Fecha del Examen')
    autoescuela_ids = fields.Many2many(
        'autoescuela.autoescuela',
        relation='autoescuela_examen_rel',
        column1='examen_id',
        column2='autoescuela_id',
        string='Autoescuelas Asociadas')
    alumno_id = fields.Many2one('autoescuela.alumno', string='Alumno a Examinar o Ya Examinado',
                                required=True)
    moneda_id = fields.Many2one('res.currency', string='Moneda',
                                default=lambda self: self.env.ref('base.EUR', raise_if_not_found=False))
    precio = fields.Monetary(string='Precio del Examen', currency_field='moneda_id')
    clases = fields.Integer(string='Número de clases',
                            help='Número de clases que ha recibido el alumno para el examen')
    carnet = fields.Char(string='Tipo de Carnet', required=True,
                         help="AM = Ciclomotores (hasta 50 cc), \n"
                              "A1 = Motocicletas (potencia máxima 11 kW), \n"
                              "A2 = Motocicletas (potencia máxima 35 kW), \n"
                              "A = Motocicletas y triciclos de motor, \n"
                              "B = Automóviles (MMA hasta 3.500 kg)")
    aprobado = fields.Boolean(string='Aprobado',
                              help='Marcado si el alumno ha aprobado; desmarcado si suspendió o aún no se ha examinado')

    # se incluye la funcionalidad para generar la secuencia para el código de examen
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('Autogenerado')) == _('Autogenerado'):
                vals['name'] = self.env['ir.sequence'].next_by_code('autoescuela.examen')
        return super().create(vals_list)

    # Texto personalizado que se muestra en el calendario, en las etiquetas y en el título
    # del formulario. En Odoo 17 se sobrescribe _compute_display_name (name_get ya no se usa).
    @api.depends('name', 'carnet')
    def _compute_display_name(self):
        for examen in self:
            examen.display_name = 'Código Examen: %s - Carnet: %s' % (
                examen.name or '', examen.carnet or '')
