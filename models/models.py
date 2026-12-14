# -*- coding: utf-8 -*-

from odoo import models, fields, api
from dateutil.relativedelta import relativedelta
from datetime import date

class autoescuela(models.Model):
    _name = 'autoescuela.autoescuela'
    _description = 'Permite definir las características de una autoescuela'

    name = fields.Char(string='Nombre de la autoescuela', required=True)
    domicilio = fields.Char(string='Domicilio')
    localidad = fields.Char(string='Localidad')
    provincia = fields.Char(string='Provincia')

    # Relaciones con exámenes, profesores y alumnos.
    examen_ids = fields.Many2many('autoescuela.examen', string='Exámenes')
    profesor_ids = fields.One2many('autoescuela.profesor', 'autoescuela_id', string='Profesores asignados')
    alumno_ids = fields.One2many('autoescuela.alumno', 'autoescuela_id', string='Alumnos matriculados')

    contacto = fields.Char(string='Contacto')


class profesor(models.Model):
    _name = 'autoescuela.profesor'
    _description = 'Permite definir las características de un profesor'

    name = fields.Char(string='Nombre del profesor', required=True)
    dni = fields.Char(string='DNI del profesor', required=True)
    coche = fields.Char(string='Coche del profesor')
    matricula = fields.Char(string='Matrícula del coche')
    autoescuela_id = fields.Many2one('autoescuela.autoescuela', string='Autoescuela asignada')
    incorporacion = fields.Date(string='Fecha de incorporación')

    # Campo computado a partir de la fecha de incorporación.
    antiguedad = fields.Integer(string='Antigüedad', compute='_get_antiguedad')
    alumno_ids = fields.One2many('autoescuela.alumno', 'profesor_id', string='Alumnos del profesor')

    @api.depends('incorporacion')
    def _get_antiguedad(self):
        for profesor in self:
            hoy = date.today()

            if profesor.incorporacion:
                profesor.antiguedad = relativedelta(hoy, profesor.incorporacion).years
            else: # Por si acaso da error
                profesor.antiguedad = 0


class alumno(models.Model):
    _name = 'autoescuela.alumno'
    _description = 'Permite definir las características de un alumno'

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

    name = fields.Char(string='Código del examen', default='Autogenerado', readonly=True)
    fecha = fields.Date(string='Fecha del examen')
    autoescuela_ids = fields.Many2many('autoescuela.autoescuela', string='Autoescuelas asociadas')
    alumno_id = fields.Many2one('autoescuela.alumno', string='Alumno', required=True)
    moneda_id = fields.Many2one('res.currency', string='Moneda')
    precio = fields.Monetary(string='Precio del examen', currency_field='moneda_id')
    clases = fields.Integer(string='Número de clases')

    # Campo Char con ayuda, tal como se pide en la práctica.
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

