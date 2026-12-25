# -*- coding: utf-8 -*-
from odoo import fields, models, api
from odoo.exceptions import ValidationError
import re


class ResCountryState(models.Model):
    _inherit = 'res.country.state'

    name = fields.Char(
        string='State Name',
        required=True,
        translate=True, tracking=True
    )

    district_ids = fields.One2many(
        'employee.district',
        'province_id',
        string='District',
        required=True, tracking=True
    )


class EmployeeDistrict(models.Model):
    _name = 'employee.district'
    _description = 'Employee District'

    name = fields.Char(string='District', translate=True, tracking=True)
    village_ids = fields.One2many(
        'employee.village',
        'district_id',
        string='Villages',
    )
    province_id = fields.Many2one('res.country.state', string='Province', ondelete='cascade', required=True,
                                  tracking=True)


class EmployeeVillage(models.Model):
    _name = 'employee.village'
    _description = 'Employee Village'

    name = fields.Char(
        string='Village',
        tracking=True,
    )

    district_id = fields.Many2one(
        comodel_name='employee.district',
        string='District',
        required=True,
        ondelete='cascade',
        tracking=True,
    )

    @api.constrains('name')
    def _check_name_constraints(self):
        for record in self:
            if record.name:
                if not record.name.replace(" ", "").isalpha():
                    raise ValidationError(
                        "The Village name should only contain letters and spaces."
                    )

                duplicate = self.search_count([
                    ('name', '=', record.name),
                    ('id', '!=', record.id),
                ])

                if duplicate:
                    raise ValidationError(
                        "The Village name must be unique and should not be duplicated."
                    )