# -*- coding: utf-8 -*-

from odoo import _, models, fields, api
from dateutil.relativedelta import relativedelta  # Para calcular años exactos entre fechas sin liarnos con bisiestos ni días de más
from datetime import date


class autoescuela(models.Model):
    _name = 'autoescuela.autoescuela'
    _description = 'Permite definir las características de una autoescuela'

    name = fields.Char(string='Nombre de la autoescuela', required=True)
    domicilio = fields.Char(string='Domicilio')
    localidad = fields.Char(string='Localidad')
    provincia = fields.Char(string='Provincia')

    # Relaciones entre modelos (como las FK / tablas intermedias en SQL, pero gestionadas por el ORM de Odoo)
    examen_ids = fields.Many2many('autoescuela.examen', string='Exámenes')
    profesor_ids = fields.One2many('autoescuela.profesor', 'autoescuela_id', string='Profesores asignados')
    alumno_ids = fields.One2many('autoescuela.alumno', 'autoescuela_id', string='Alumnos matriculados')

    contacto = fields.Char(string='Contacto')


class profesor(models.Model):
    _name = 'autoescuela.profesor'
    _description = 'Permite definir las características de un profesor'

    # Restricción a nivel de base de datos (PostgreSQL): evita dos profes con el mismo DNI
    # Ojo: si ya había duplicados en la BD antes de actualizar el módulo, Postgres dará error al crear el índice único
    _sql_constraints = [
        ('unique_profesor_dni', 'UNIQUE(dni)', 'Ya existe un profesor con ese DNI.'),
    ]

    name = fields.Char(string='Nombre del profesor', required=True)
    dni = fields.Char(string='DNI del profesor', required=True)
    coche = fields.Char(string='Coche del profesor')
    matricula = fields.Char(string='Matrícula del coche')
    autoescuela_id = fields.Many2one('autoescuela.autoescuela', string='Autoescuela asignada')
    incorporacion = fields.Date(string='Fecha de incorporación')

    # Campo calculado al vuelo (no se guarda fijo como columna normal en BD, se calcula con _get_antiguedad)
    antiguedad = fields.Integer(string='Antigüedad', compute='_get_antiguedad')
    alumno_ids = fields.One2many('autoescuela.alumno', 'profesor_id', string='Alumnos del profesor')

    @api.depends('incorporacion')  # Recalcula si cambia la fecha de incorporación
    def _get_antiguedad(self):
        for profesor in self:  # Hay que recorrer self porque en Odoo puede venir más de un registro a la vez
            hoy = date.today()

            if profesor.incorporacion:
                profesor.antiguedad = relativedelta(hoy, profesor.incorporacion).years
            else:  # Si no tiene fecha puesta, evitamos que pete y dejamos 0
                profesor.antiguedad = 0


class alumno(models.Model):
    _name = 'autoescuela.alumno'
    _description = 'Permite definir las características de un alumno'

    # Restricción UNIQUE en Postgres para matrícula: bloquea repetir número de matrícula
    # Nota: en Postgres varios NULL sí se permiten en una UNIQUE, salvo que pongas required=True o limpies vacíos
    _sql_constraints = [
        ('unique_alumno_matricula', 'UNIQUE(matricula)', 'Ya existe un alumno con ese número de matrícula.'),
    ]

    name = fields.Char(string='Nombre del alumno', required=True)
    dni = fields.Char(string='DNI del alumno', required=True)
    autoescuela_id = fields.Many2one('autoescuela.autoescuela', string='Autoescuela')
    profesor_id = fields.Many2one('autoescuela.profesor', string='Profesor habitual')
    examen_ids = fields.One2many('autoescuela.examen', 'alumno_id', string='Exámenes')
    domicilio = fields.Char(string='Domicilio')
    matricula = fields.Char(string='Número de matrícula')


class examen(models.Model):
    _name = 'autoescuela.examen'
    _description = 'Permite definir las características de un examen'

    # Código generado automáticamente por la secuencia XML al guardar (no se edita a mano)
    name = fields.Char(
        "Código del Examen",
        default=lambda self: _('Autogenerado'),  # lambda para que evalúe al crear el registro, no al importar el archivo
        copy=False,  # Si duplicas un examen en Odoo, no copia el código viejo
        readonly=True,
        tracking=True,
    )
    fecha = fields.Date(string='Fecha del examen')
    autoescuela_ids = fields.Many2many('autoescuela.autoescuela', string='Autoescuelas asociadas')
    alumno_id = fields.Many2one('autoescuela.alumno', string='Alumno', required=True)
    moneda_id = fields.Many2one('res.currency', string='Moneda')
    # Monetary necesita un campo de moneda asociado (aquí moneda_id) para saber formato/símbolo
    precio = fields.Monetary(string='Precio del examen', currency_field='moneda_id')
    clases = fields.Integer(string='Número de clases')

    # Sobrescribimos create (en versión multi-registro) para asignar el siguiente número de secuencia
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('Autogenerado')) == _('Autogenerado'):
                vals['name'] = (
                    self.env['ir.sequence'].next_by_code('autoescuela.examen')
                )
        return super().create(vals_list)

    carnet = fields.Char(
        string='Tipo de carnet',
        required=True,
        help='AM: Ciclomotores (hasta 50 cc)\n'
             'A1: Motocicletas (potencia máxima 11 kW)\n'
             'A2: Motocicletas (potencia máxima 35 kW)\n'
             'A: Motocicletas y triciclos de motor\n'
             'B: Automóviles (MMA hasta 3500 kg)'
    )

    aprobado = fields.Boolean(string='Aprobado', default=False)
