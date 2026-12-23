from odoo import fields, models, api
from random import randint
from odoo.exceptions import ValidationError


def _get_default_color(self):
    return randint(1, 11)


class InheritedDepartment(models.Model):
    _inherit = "hr.department"

    organization_year = fields.Char(string='Creation Year')
    code = fields.Char(string='Code')
    color = fields.Integer('Color Index', invisible=True, default=_get_default_color)
    egp_tashkil_id = fields.Many2one('egp.tashkil', string='Tashkil', invisible=True)
    department_type = fields.Selection([
        ('administrative', 'ملکی'),
        ('military', 'نظامی'),
    ], default='administrative', string='Department Type')
    department_province = fields.Many2one('res.country.state', string='Province', ondelete='cascade', required=True)
    department_district = fields.Many2one('employee.district', string='District',)
    Department_status = fields.Selection([
        ('newly_created', 'Newly Created Department'),
        ('changed', 'Changed Department'),
        ('Adjustment', 'Adjustment'),
        ('cancelled', 'Cancelled Department'),
    ], string='Status')
    change_reason = fields.Char(string='Reason')
    court_level = fields.Selection(
        [('مرکز', 'مرکز'), ('تمیز مرکزی', 'تمیز مرکزی'), ('تمیز زون قندهار', 'تمیز زون قندهار'),
         ('مرافعه', 'مرافعه'), ('ابتداییه', 'ابتداییه'), ('نظامی', 'نظامی')],
        default="مرکز", string="Court Level",
    )


class InheritResCompany(models.Model):
    _inherit = "res.company"

    code = fields.Char(string='Code')


class InheritWorkLocation(models.Model):
    _inherit = "hr.work.location"

    code = fields.Char(string='Code')



class JobTitle(models.Model):
    _name = 'job.title'
    _description = 'position job title'

    name = fields.Char(string='Title', translate=True)
    eng_name = fields.Char(string='Eng_title', translate=True)
    type = fields.Selection([('administrative', 'اداری'),
                             ('Services', 'خدماتی'),
                             ('Judicial', 'قضایی'), ], default='administrative')
