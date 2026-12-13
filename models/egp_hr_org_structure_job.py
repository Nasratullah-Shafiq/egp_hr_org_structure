from odoo import fields, models, api, _
from odoo.exceptions import ValidationError


class InheritedJob(models.Model):
    _inherit = "hr.job"
    _rec_name = 'name'

    # Override _sql_constraints to remove the constraint
    # _sql_constraints = []

    tashkil_id = fields.Many2one('egp.tashkil', string='Tashkil', invisible=True)
    name = fields.Char(string='Job Position', tracking=True, required=True, index='trigram', translate=True)
    job_title = fields.Many2one('job.title', string='Job Title')
    salary_amount = fields.Char(string='salary amount', tracking=True, translate=True)
    creation_year = fields.Integer(string='Creation Year', limit=4, tracking=True, )
    code = fields.Char(string='Code', tracking=True)
    no_of_recruitment = fields.Integer(string='Target', copy=False,help='Number of new employees you expect to recruit.', default=1)
    position_types = fields.Selection([
        ('administrative', 'اداری'),
        ('Services', 'خدماتی'),
        ('Judicial', 'قضایی'),
    ], string='Position Types')
    position_activeness_check = [
        ('position_active', 'Active'),
        ('position_passive', 'In-Active'),
        ('position_under_process', 'In-Progress'),
    ]
    position_activeness_check = fields.Selection(
        selection=position_activeness_check,
        string='Position Status',
        required=True,
        tracking=True,
        default='position_active', widget='selection')
    # for printing the display value in xml report
    def get_position_activeness_check_label(self):
        label_mapping = {
            'position_active': 'Active',
            'position_passive': 'In-Active',
            'position_under_process': 'In-Progress'
        }
        return label_mapping.get(self.position_activeness_check, '')

    position_type = fields.Selection([
        ('civil', 'ملکی'),
        ('military', 'نظامی'),
        ('NTA', 'NTA'),
    ], string='Position Type')

    color = fields.Integer(string='Color')
    work_location_id = fields.Many2one('hr.work.location', string='Work Location',
                                       default=lambda self: self.env['hr.work.location'].search([], limit=1, offset=2)[
                                           0])
    job_details = fields.Html(
        'Process Details',
        translate=True,
        help="Complementary information that will appear on the job submission page",
        sanitize_attributes=False,
        default="""
                <span class="text-muted small">Time to Answer</span>
                <h6>2 open days</h6>
                <span class="text-muted small">Process</span>
                <h6>1 Phone Call</h6>
                <h6>1 Onsite Interview</h6>
                <span class="text-muted small">Days to get an Offer</span>
                <h6>4 Days after Interview</h6>
            """)

    report_to_id = fields.Many2one('hr.job', string='Report To')
    custom_job_description = fields.Html(
        string='Job Description',
        default='''
               <h6>Job Objective:</h6> <br/> <br/> 
               <h6>Specialized Duties:</h6> <br/> <br/> 
               <h6>Managerial Duties:</h6> <br/> <br/> 
               <h6>Coordination Duties:</h6> <br/> <br/> 
               <h6>Employment Conditions (Education Level and Work Experience):</h6>
           '''
    )
    description = fields.Html(
        string='Job Summary',
        sanitize_attributes=False,
        default='هدف و توضیحات خلاصه در مورد بست مذکور!')

    department_id = fields.Many2one('hr.department', string='Department', check_company=True)
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    rank_id = fields.Many2one(
        'job.rank',
        string='Rank',
        tracking=True
    )

    # check the custom job description field length
    @api.constrains('custom_job_description')
    def _check_description_length(self):
        max_length = 2000
        for record in self:
            if record.description and len(record.description) > max_length:
                raise ValidationError(
                    f"The description field cannot exceed {max_length} characters. The current length is {len(record.description)} characters.")

    # prevent deletion when position state is active
    def unlink(self):
        for rec in self:
            if rec.position_activeness_check not in ['position_passive', 'position_under_process']:
                raise ValidationError(_("WARNING....\n Deletion is possible only in In-Active or In-Progress State"))
            return super(InheritedJob, self).unlink()


    def _auto_init(self):
        result = super()._auto_init()

        # Remove the unwanted SQL uniqueness constraint.
        self.env.cr.execute("""
            ALTER TABLE hr_job
            DROP CONSTRAINT IF EXISTS hr_job_name_company_uniq;
        """)


    class JobPositionRank(models.Model):
        _name = 'job.rank'
        _description = 'Job Position Rank'
        _order = 'sequence, name'

        name = fields.Char(
            string='Rank',
            required=True,
            tracking=True
        )

        sequence = fields.Integer(
            string='Sequence',
            default=10
        )

        position_type = fields.Selection([
            ('civil', 'ملکی'),
            ('military', 'نظامی'),
            ('NTA', 'NTA'),
        ], string='Position Type', required=True)

        @api.constrains('name')
        def _check_unique_name(self):
            for record in self:
                if not record.name:
                    continue

                duplicate = self.search([
                    ('name', '=ilike', record.name.strip()),
                    ('id', '!=', record.id),
                ], limit=1)

                if duplicate:
                    raise ValidationError(_(
                        "The rank '%s' already exists. Rank names must be unique."
                    ) % record.name)