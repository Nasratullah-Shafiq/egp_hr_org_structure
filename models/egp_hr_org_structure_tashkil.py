from odoo import fields, models, api, _
from odoo.exceptions import ValidationError


class Tashkil(models.Model):
    _name = 'egp.tashkil'
    _description = 'Tashkil Model'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = "creation_year desc, sequence_number desc"

    name = fields.Char(string='Name', Tracking=True)
    creation_year = fields.Char(string='Tashkil Year', placeholder='Enter Creation Year', Tracking=True)
    sequence_number = fields.Char(string='Sequence Number', readonly=True, required=True, copy=False,
                                  default=lambda self: _("New"))
    image = fields.Image(string='Image')
    description = fields.Text(string='Description', Tracking=True)
    job_position_ids = fields.One2many('tashkil.line', 'egp_tashkil_id', string='Job Details')
    state = fields.Selection(
        [('draft', 'Draft'), ('process', 'Under process'), ('active', 'Active'), ('archived', 'Archived')],
        string='Status', default='draft', Tracking=True)
    # Add attachment of document
    # attachment = fields.Binary(string='Attachment', attachment=True)
    attachment = fields.Many2many('ir.attachment', string="Attachment", tracking=True)
    filename = fields.Char(string='Filename')
    # Tashkil line fields
    department_new_ids = fields.One2many('tashkil.line', 'egp_tashkil_id', string='New departments')
    position_new_ids = fields.One2many('tashkil.line', 'egp_tashkil_position_id', string='Newly Created Positions')
    department_change_ids = fields.One2many('tashkil.line', 'change_department_id', string="Change Department")

    def get_tashkil_activeness_check_label(self):
        label_mapping = {'draft': 'Draft', 'process': 'Under process', 'active': 'Active', 'archived': 'Archived'}
        return label_mapping.get(self.state, '')

    def copy(self, default=None):
        if default is None:
            default = {}
        default['name'] = f"{self.name} -copy"
        new_tashkil = super(Tashkil, self).copy(default=default)
        sequence_number = self.env['ir.sequence'].next_by_code('egp.tashkil')
        new_tashkil.sequence_number = sequence_number
        return new_tashkil

    @api.constrains('creation_year')
    def _check_creation_year(self):
        for record in self:
            try:
                year = int(record.creation_year)
                if year < 1300 or year > 1500:
                    raise ValidationError("Creation Year must be between 1300 and 1500.")
            except ValueError:
                raise ValidationError("Creation Year must be a valid number.")

    @api.model
    def create(self, vals):
        vals['sequence_number'] = self.env['ir.sequence'].next_by_code('egp.tashkil')
        record = super(Tashkil, self).create(vals)
        record.state = 'process'
        return record

    @api.constrains('attachment', 'filename')
    def _check_allowed_extensions(self):
        for record in self:
            if record.attachment and record.filename:
                extension = record.filename.split('.')[-1].lower()
                if extension not in ['pdf', 'docx']:
                    raise ValidationError(
                        f"Only PDF and Microsoft Word (DOCX) files are allowed. '{record.filename}' is not a valid file type.")

    active = fields.Boolean(default=True)
    changed_department_job_positions = fields.One2many('tashkil.line', 'position_department_id',string='Changed Department')
    cancelled_job_positions = fields.One2many('tashkil.line', 'cancel_position_id', string='Cancelled')
    cancelled_department_ids = fields.One2many('tashkil.line', 'cancel_department', string="Cancel Department")
    cancelled_department_name = fields.Char(related=cancelled_department_ids.name)

    def _generate_position_code(self, line):

        company_code = line.company_id.code or '14'
        if line.position_work_location and line.position_work_location.name:
            location_code = line.position_work_location.code
        else:
            location_code = 'LOC'

        if line.parent_department_id and line.parent_department_id.code:
            department_code = line.parent_department_id.code
        else:
            # takes parent department code
            dept = line.parent_department_id
            while dept and not dept.code:
                dept = dept.parent_department_id
                department_code = dept.code

        prefix = f'{company_code}-{location_code}-{department_code}-'
        all_codes = []

        saved_positions = self.env['tashkil.line'].search([
            ('egp_tashkil_position_id', '=', self.id),
            ('code', 'like', f'{prefix}%'),
            ('position_status', '=', 'newly_created_position')
        ])
        all_codes.extend(saved_positions.mapped('code'))
        for pos in self.position_new_ids:
            if (pos.code and
                    pos.code.startswith(prefix) and
                    pos.id != line._origin.id):  # Skip current line
                all_codes.append(pos.code)
        all_codes = list(set(filter(None, all_codes)))
        # Find the highest sequence number
        max_seq = 0
        for code in all_codes:
            if code.startswith(prefix):
                try:
                    seq_part = code.split('-')[-1]
                    seq_num = int(seq_part)
                    if seq_num > max_seq:
                        max_seq = seq_num
                except (ValueError, IndexError):
                    continue
        return f'{prefix}{max_seq + 1}'

    def approve(self):
        for rec in self:
            other_tashkils = self.env['egp.tashkil'].search([
                ('id', '!=', rec.id),
                ('state', '=', 'active'),
            ])

            other_tashkils.write({
                'state': 'archived'
            })

            rec.state = 'active'

            # Create new departments from department_new_ids
            for new_dep in rec.department_new_ids:
                parent_dep = (
                    new_dep.parent_department_id.department_id.id
                    if new_dep.parent_department_id
                    else False
                )

                dep_vals = {
                    'name': new_dep.name,
                    'code': new_dep.code,
                    'organization_year': new_dep.creation_year or False,
                    'parent_id': parent_dep,
                    'court_level': new_dep.court_level,
                    'department_type': new_dep.department_type,
                    'egp_tashkil_id': new_dep.egp_tashkil_id.id,
                    'department_province': new_dep.department_province.id,
                    'department_district': new_dep.department_district.id,
                }

                department = self.env['hr.department'].create(dep_vals)
                new_dep.department_id = department.id

            # ---------------------------
            # CREATE JOBS
            # ---------------------------
            created_jobs = {}

            for new_position in rec.position_new_ids:
                if not new_position.code:
                    new_position.code = self._generate_position_code(new_position)

                department_id = (
                    new_position.parent_department_id.department_id.id
                    if new_position.parent_department_id
                    else False
                )

                position_vals = {
                    'name': new_position.name,
                    'job_title': new_position.job_title.id,
                    'code': new_position.code,
                    'position_type': new_position.position_type,
                    'rank_id': new_position.rank_id.id if new_position.rank_id else False,
                    'position_types': new_position.position_types,
                    'contract_type_id': new_position.employment_type.id if new_position.employment_type else False,
                    'work_location_id': new_position.position_work_location.id if new_position.position_work_location else False,
                    'salary_amount': new_position.salary_amount,
                    'department_id': department_id,
                    'no_of_recruitment': new_position.position_no_of_recruit,
                    'creation_year': new_position.position_creation_year if new_position.position_creation_year else False,
                    'custom_job_description': new_position.custom_job_description,
                    'tashkil_id': new_position.egp_tashkil_position_id.id,
                    'report_to_id': False,
                }

                # Create the new position (hr.job)
                job = self.env['hr.job'].create(position_vals)
                created_jobs[new_position.id] = job

            # ---------------------------
            # SET REPORT_TO (SECOND PASS)
            # ---------------------------
            remaining = rec.position_new_ids.filtered(lambda p: p.report_to)
            max_loops = len(remaining) + 5
            loop_count = 0

            while remaining and loop_count < max_loops:
                loop_count += 1

                for pos in list(remaining):
                    parent_job = created_jobs.get(pos.report_to.id)
                    child_job = created_jobs.get(pos.id)

                    if parent_job and child_job:
                        child_job.write({
                            'report_to_id': parent_job.id
                        })
                        remaining -= pos

            # Loop through department_job_positions change records
            for change in rec.changed_department_job_positions:
                job_position = self.env['hr.job'].browse(change.job_id.id)

                if job_position:
                    if change.parent_department_id:
                        parent_dep = change.parent_department_id

                        if parent_dep:
                            department_id_to_assign = (
                                parent_dep.department_id.id
                                if parent_dep.department_id
                                else False
                            )

                            if department_id_to_assign:
                                if job_position.department_id.id == department_id_to_assign:
                                    raise ValidationError(
                                        _("The position '%s' is already assigned to the department '%s'. No changes needed.") % (
                                            job_position.name, parent_dep.name)
                                    )

                                update_vals = {
                                    'department_id': department_id_to_assign,
                                }

                                if change.code:
                                    update_vals['code'] = change.code

                                if change.position_work_location:
                                    update_vals['work_location_id'] = change.position_work_location.id

                                if change.job_title:
                                    update_vals['job_title'] = change.job_title.id

                                if change.employment_type:
                                    update_vals['contract_type_id'] = change.employment_type.id

                                if change.position_type:
                                    update_vals['position_type'] = change.position_type

                                if change.rank_id:
                                    update_vals['rank_id'] = change.rank_id

                                if change.position_types:
                                    update_vals['position_types'] = change.position_types

                                if change.salary_amount:
                                    update_vals['salary_amount'] = change.salary_amount

                                if change.position_no_of_recruit:
                                    update_vals['no_of_recruitment'] = change.position_no_of_recruit

                                job_position.write(update_vals)
                                print(f"Position {job_position.name} updated successfully")

                            else:
                                raise ValidationError(
                                    f"Invalid department for position {job_position.name}, skipping update."
                                )
                        else:
                            raise ValidationError(
                                f"No parent department set for position {job_position.name}"
                            )
                    else:
                        raise ValidationError(
                            f"New department (parent_department_id) not set for position {job_position.name}"
                        )

            # ---------------------------------------------------------
            # CANCELLED JOB POSITIONS
            # ---------------------------------------------------------
            for cancelled_job in rec.cancelled_job_positions:
                if not cancelled_job.job_id:
                    continue

                cancelled_job._deactivate_cancelled_job()

            # Archive cancelled departments if no active jobs exist
            for cancelled_dep in rec.cancelled_department_ids:
                department = self.env['hr.department'].browse(
                    cancelled_dep.cancel_department_id.id
                )

                if department:
                    job_positions = self.env['hr.job'].search([
                        ('department_id', '=', department.id),
                        ('active', '=', True)
                    ])

                    if job_positions:
                        raise ValidationError(
                            f"Department {department.name} cannot be cancelled or archived because it is associated with active job positions."
                        )

                    department.active = False

            # Loop through department change records
            for changeDep in rec.department_change_ids:
                department = self.env['hr.department'].browse(
                    changeDep.change_department.id
                )

                if department:
                    parent_dep = (
                        changeDep.parent_department_id.department_id.id
                        if changeDep.parent_department_id
                        else False
                    )

                    if parent_dep:
                        parent_department = self.env['hr.department'].browse(parent_dep)

                        # Check for circular references
                        visited = set()

                        while parent_department:
                            if parent_department.id == department.id:
                                raise ValidationError(
                                    _("Circular reference detected: department '%s' cannot be a descendant of itself (%s).") % (
                                        department.name, department.name)
                                )

                            if parent_department.id in visited:
                                raise ValidationError(
                                    _("Circular reference detected: department '%s' cannot be a descendant of itself (%s).") % (
                                        department.name, department.name)
                                )

                            visited.add(parent_department.id)
                            parent_department = parent_department.parent_id

                        # Update department's parent if no circular references are found
                        department.write({'parent_id': parent_dep})

                        print(
                            f"Department {department.name} parent updated to {parent_dep}"
                        )

                    else:
                        department.write({'parent_id': False})
                        print(f"Department {department.name} parent removed")

    previous_tashkils = fields.One2many('egp.tashkil','related_tashkil_id', string="Previous Tashkils", compute='_compute_previous_tashkils', store=False)

    related_tashkil_id = fields.Many2one('egp.tashkil',string="Related Tashkil")

    @api.depends('creation_year')
    def _compute_previous_tashkils(self):
        for record in self:
            previous_tashkils = self.env['egp.tashkil'].search([
                ('creation_year', '<', record.creation_year)
            ])
            record.previous_tashkils = previous_tashkils

    def archive(self):
        for rec in self:
            # Set the state to 'archived'
            rec.state = 'archived'

    @api.constrains('description')
    def _check_description_length(self):
        max_length = 1000
        for record in self:
            if record.description and len(record.description) > max_length:
                raise ValidationError(
                    f"The description field cannot exceed {max_length} characters. The current length is {len(record.description)} characters.")

    # prevent deletion when the state is activated
    def unlink(self):
        for rec in self:
            if rec.state not in ['draft', 'process']:
                raise ValidationError(_("WARNING....\n Deletion is possible only in Draft or Process State"))
            return super(Tashkil, self).unlink()

    _sql_constraints = [
        ('creation_year_uniq', 'unique (creation_year)', "Organization Year must be unique!!!"),
    ]
