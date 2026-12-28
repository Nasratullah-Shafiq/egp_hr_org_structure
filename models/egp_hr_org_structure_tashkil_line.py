
from odoo import fields, models, api, _
from odoo.exceptions import ValidationError, UserError
import logging

_logger = logging.getLogger(__name__)


class TashkilLine(models.Model):
    _name = "tashkil.line"
    _description = "Tashkil Line Model"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _rec_name = "name"

    # ---------------------------------------------------------
    # BASIC INFORMATION
    # ---------------------------------------------------------

    name = fields.Char(string="Name")
    job_title = fields.Many2one("job.title", string="Job Title")
    salary_amount = fields.Char(
        string="Salary Amount",
        tracking=True,
        translate=True
    )

    department_id = fields.Many2one(
        "hr.department",
        string="Department",
        store=True
    )

    report_to_position = fields.Many2one(
        "hr.job",
        string="Report To Position",
        store=True
    )

    position_work_location = fields.Many2one(
        "hr.work.location",
        string="Work Location"
    )

    department_province = fields.Many2one(
        "res.country.state",
        string="Province",
        ondelete="cascade"
    )

    department_district = fields.Many2one(
        'employee.district',
        string='District',
    )

    position_no_of_recruit = fields.Integer(
        string="Target",
        default=1,
        help="Number of new employees you expect to recruit"
    )

    code = fields.Char(string="Code")

    position_types = fields.Selection([
        ("administrative", "اداری"),
        ("Services", "خدماتی"),
        ("Judicial", "قضایی"),
    ], string="Position Types")

    position_type = fields.Selection([
        ("civil", "ملکی"),
        ("military", "نظامی"),
        ("NTA", "NTA"),
    ], string="Position Type")

    department_type = fields.Selection([
        ("administrative", "ملکی"),
        ("military", "نظامی"),
    ], default="administrative", string="Department Type")

    department_t = fields.Selection(
        related="parent_department_id.department_type",
        store=False
    )

    # ---------------------------------------------------------
    # NEW COMMON RANK MODEL
    # ---------------------------------------------------------

    rank_id = fields.Many2one(
        "job.rank",
        string="Position Rank",
        tracking=True
    )

    display_rank = fields.Char(
        string="Rank",
        compute="_compute_display_rank",
        store=False
    )

    display_change_rank = fields.Char(
        string="Rank",
        compute="_compute_display_change_rank",
        store=False
    )

    # ---------------------------------------------------------
    # POSITION STATUS
    # ---------------------------------------------------------

    position_status = fields.Selection([
        ("newly_created", "Newly Created Department"),
        ("newly_created_position", "Newly Created Position"),
        ("changed", "Changed Department"),
        ("Adjustment", "Adjustment"),
        ("cancelled", "Cancelled"),
    ], string="Status")

    change_reason = fields.Char(string="Reason")

    no_to_recruit = fields.Integer(
        string="No of Vacancies",
        default=1
    )

    change_department_id = fields.Many2one(
        "egp.tashkil",
        string="New Department"
    )

    egp_tashkil_id = fields.Many2one(
        "egp.tashkil",
        string="Tashkil",
        invisible=True,
        default=lambda self: self.env.context.get(
            "default_egp_tashkil_id"
        )
    )

    egp_tashkil_position_id = fields.Many2one(
        "egp.tashkil",
        string="Tashkil",
        invisible=True
    )

    creation_year = fields.Char(
        string="Creation Year",
        related="egp_tashkil_id.creation_year"
    )

    position_creation_year = fields.Char(
        string="Creation Year",
        related="egp_tashkil_position_id.creation_year"
    )

    report_to = fields.Many2one(
        "tashkil.line",
        string="Report To",
        domain="[('egp_tashkil_position_id', '!=', False)]"
    )

    custom_job_description = fields.Html(
        string="Layiha Wazayif"
    )

    employment_type = fields.Many2one(
        "hr.contract.type",
        string="Employment Type"
    )

    parent_department_id = fields.Many2one(
        "tashkil.line",
        string="Parent"
    )

    change_department = fields.Many2one(
        "hr.department",
        string="Department"
    )

    change_department_code = fields.Char(
        string="Code",
        related="change_department.code"
    )

    # ---------------------------------------------------------
    # EXISTING JOB POSITION
    # ---------------------------------------------------------

    job_id = fields.Many2one(
        "hr.job",
        string="Job Position"
    )

    position_department_id = fields.Many2one(
        "egp.tashkil",
        string="Tashkil",
        invisible=True
    )

    change_position_department_id = fields.Many2one(
        "hr.department",
        string="Current Department",
        related="job_id.department_id",
        store=True
    )

    change_position_code = fields.Char(
        related="job_id.code",
        string="Code"
    )

    # IMPORTANT:
    # The old Selection related to job_id.position_rank is removed.
    # The new rank is a Many2one related to job_id.rank_id.

    change_position_rank = fields.Many2one(
        "job.rank",
        related="job_id.rank_id",
        string="Position Rank",
        store=True,
        readonly=True
    )

    # ---------------------------------------------------------
    # CANCEL POSITION
    # ---------------------------------------------------------

    cancel_position_id = fields.Many2one(
        "egp.tashkil",
        string="Tashkil",
        invisible=True
    )

    position_check = fields.Selection([
        ("position_active", "Active"),
        ("position_passive", "In-Active"),
        ("position_under_process", "In-Progress"),
    ], string="Status", required=True, default="position_passive")

    # ---------------------------------------------------------
    # CANCEL DEPARTMENT
    # ---------------------------------------------------------

    cancel_department = fields.Many2one(
        "egp.tashkil",
        string="Cancel Department",
        invisible=True
    )

    cancel_department_id = fields.Many2one(
        "hr.department",
        string="Cancel Department",
        invisible=True
    )

    cancel_dep_code = fields.Char(
        related="cancel_department_id.code",
        string="Code"
    )

    department_active = fields.Boolean(
        string="Active",
        default=False
    )

    # ---------------------------------------------------------
    # COMPANY AND COURT LEVEL
    # ---------------------------------------------------------

    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        readonly=True
    )

    court_level = fields.Selection([
        ("مرکز", "مرکز"),
        ("تمیز مرکزی", "تمیز مرکزی"),
        ("تمیز زون قندهار", "تمیز زون قندهار"),
        ("مرافعه", "مرافعه"),
        ("ابتداییه", "ابتداییه"),
        ("نظامی", "نظامی"),
    ], default="مرکز", string="Court Level")

    sequence = fields.Integer(
        string="Sequence",
        default=1
    )

    # ---------------------------------------------------------
    # RANK LABEL METHODS
    # ---------------------------------------------------------


    def get_change_position_rank_label(self):
        self.ensure_one()
        return self.change_position_rank.name or ""

    def get_position_status_label(self):
        self.ensure_one()

        label_mapping = {
            "newly_created": "جدید ایجاد شده",
            "newly_created_position": "جدید ایجاد شده",
            "changed": "تبدیل شده",
            "cancelled": "کنسل شده",
        }

        return label_mapping.get(self.position_status, "")

    def get_position_activeness_check_label(self):
        self.ensure_one()

        label_mapping = {
            "position_active": "Active",
            "position_passive": "In-Active",
            "position_under_process": "In-Progress",
        }

        return label_mapping.get(
            self.job_id.position_activeness_check
            if self.job_id else False,
            ""
        )

    # ---------------------------------------------------------
    # ONCHANGE METHODS
    # ---------------------------------------------------------

    @api.onchange("job_id")
    def _onchange_job_id(self):
        if not self.job_id:
            self.rank_id = False
            return

        self.job_title = self.job_id.job_title
        self.name = self.job_id.name
        self.code = self.job_id.code
        self.position_type = self.job_id.position_type

        # Use the new common rank model.
        self.rank_id = self.job_id.rank_id

        self.position_types = self.job_id.position_types
        self.employment_type = self.job_id.contract_type_id
        self.position_work_location = self.job_id.work_location_id
        self.salary_amount = self.job_id.salary_amount

    @api.onchange("change_department")
    def _onchange_change_department(self):
        if not self.change_department:
            return

        self.name = self.change_department.name
        self.code = self.change_department.code
        self.department_type = self.change_department.department_type
        self.department_province = (
            self.change_department.department_province
        )
        self.department_district = (
            self.change_department.department_district
        )
        self.court_level = self.change_department.court_level

    @api.onchange(
        "parent_department_id",
        "position_work_location",
        "company_id",
        "egp_tashkil_position_id"
    )
    def _onchange_position_details(self):
        if (
            self.position_status == "newly_created_position"
            and self.parent_department_id
            and self.position_work_location
            and self.company_id
            and self.egp_tashkil_position_id
        ):
            self.code = (
                self.egp_tashkil_position_id._generate_position_code(self)
            )

    # ---------------------------------------------------------
    # CANCELLED POSITION HANDLING
    # ---------------------------------------------------------

    def _deactivate_cancelled_job(self):
        for line in self:
            job = line.job_id

            if not job:
                continue

            employees = self.env["hr.employee"].search([
                ("job_id", "=", job.id),
            ])

            if employees:
                employees.write({
                    "job_status": "بی سرنوشت",
                    "job_id": False,
                    "job_title": False,
                })

            job.write({
                "position_activeness_check": "position_passive",
            })

            line.write({
                "position_check": "position_passive",
            })

    # ---------------------------------------------------------
    # CREATE
    # ---------------------------------------------------------

    @api.model_create_multi
    def create(self, vals_list):
        records = super(TashkilLine, self).create(vals_list)

        for record in records:

            # CANCELLED POSITION
            if (
                record.cancel_position_id
                and record.job_id
                and record.cancel_position_id.state == "active"
            ):
                record._deactivate_cancelled_job()

            # CANCELLED DEPARTMENT
            if (
                record.cancel_department
                and record.cancel_department_id
                and record.cancel_department.state == "active"
            ):
                department = record.cancel_department_id

                active_jobs = self.env["hr.job"].search([
                    ("department_id", "=", department.id),
                    ("position_activeness_check", "=", "position_active"),
                ])

                if active_jobs:
                    job_names = "\n".join(
                        "• %s" % job.name
                        for job in active_jobs
                    )

                    raise ValidationError(
                        _(
                            "Department '%(department)s' cannot be made inactive "
                            "because it has the following active job positions:\n\n"
                            "%(jobs)s"
                        ) % {
                            "department": department.name,
                            "jobs": job_names,
                        }
                    )

                child_department = self.env["hr.department"].search([
                    ("parent_id", "=", department.id),
                ], limit=1)

                if child_department:
                    raise ValidationError(
                        _(
                            "Department '%s' cannot be made inactive "
                            "because it has child department(s)."
                        ) % department.name
                    )

                department.write({
                    "active": False,
                })

                record.department_active = False

            # GENERATE CODE FOR NEW POSITIONS
            if (
                record.position_status == "newly_created_position"
                and record.egp_tashkil_position_id
                and not record.code
            ):
                record.code = (
                    record.egp_tashkil_position_id._generate_position_code(
                        record
                    )
                )

        return records

    # ---------------------------------------------------------
    # WRITE
    # ---------------------------------------------------------

    def write(self, vals):
        result = super(TashkilLine, self).write(vals)

        for record in self:

            # CANCELLED POSITION
            if "job_id" in vals or "cancel_position_id" in vals:
                if (
                    record.cancel_position_id
                    and record.cancel_position_id.state == "active"
                    and record.job_id
                ):
                    record._deactivate_cancelled_job()

            # CANCELLED DEPARTMENT
            if (
                "cancel_department_id" in vals
                or "cancel_department" in vals
            ):
                if not record.cancel_department:
                    continue

                if record.cancel_department.state != "active":
                    continue

                department = record.cancel_department_id

                if not department:
                    continue

                active_jobs = self.env["hr.job"].search([
                    ("department_id", "=", department.id),
                    ("position_activeness_check", "=", "position_active"),
                ])

                if active_jobs:
                    job_names = "\n".join(
                        "• %s" % job.name
                        for job in active_jobs
                    )

                    raise ValidationError(
                        _(
                            "Department '%(department)s' cannot be made "
                            "inactive because it has the following active "
                            "job positions:\n\n%(jobs)s"
                        ) % {
                            "department": department.name,
                            "jobs": job_names,
                        }
                    )

                child_departments = self.env["hr.department"].search([
                    ("parent_id", "=", department.id),
                    ("active", "=", True),
                ])

                if child_departments:
                    child_names = "\n".join(
                        "• %s" % child.name
                        for child in child_departments
                    )

                    raise ValidationError(
                        _(
                            "Department '%(department)s' cannot be made "
                            "inactive because it has the following child "
                            "departments:\n\n%(children)s"
                        ) % {
                            "department": department.name,
                            "children": child_names,
                        }
                    )

                department.write({
                    "active": False,
                })

                record.department_active = False

        return result

    # ---------------------------------------------------------
    # COMPUTE METHODS
    # ---------------------------------------------------------

    @api.depends("rank_id", "rank_id.name")
    def _compute_display_rank(self):
        for rec in self:
            rec.display_rank = rec.rank_id.name or False

    @api.depends(
        "change_position_rank",
        "change_position_rank.name"
    )
    def _compute_display_change_rank(self):
        for rec in self:
            rec.display_change_rank = (
                rec.change_position_rank.name
                if rec.change_position_rank
                else False
            )

    # ---------------------------------------------------------
    # DUPLICATE POSITION
    # ---------------------------------------------------------

    def duplicate_position(self):
        self.ensure_one()

        default_vals = {
            "name": self.name or False,
            "job_title": self.job_title.id if self.job_title else False,
            "code": False,
            "sequence": 999,
            "position_status": self.position_status,

            "rank_id": self.rank_id.id if self.rank_id else False,

            "egp_tashkil_position_id": (
                self.egp_tashkil_position_id.id
                if self.egp_tashkil_position_id
                else False
            ),

            "parent_department_id": (
                self.parent_department_id.id
                if self.parent_department_id
                else False
            ),

            "employment_type": (
                self.employment_type.id
                if self.employment_type
                else False
            ),

            "position_work_location": (
                self.position_work_location.id
                if self.position_work_location
                else False
            ),

            "report_to": self.report_to.id if self.report_to else False,
            "position_no_of_recruit": self.position_no_of_recruit,
            "custom_job_description": self.custom_job_description,
        }

        copy_position = super(TashkilLine, self).copy(default_vals)

        max_sequence = self.search([
            (
                "egp_tashkil_position_id",
                "=",
                self.egp_tashkil_position_id.id
            ),
            ("position_status", "=", "newly_created_position")
        ], order="sequence desc", limit=1).sequence

        copy_position.sequence = (max_sequence or 0) + 1

        return True

    # ---------------------------------------------------------
    # CREATE NEW DEPARTMENT
    # ---------------------------------------------------------

    def action_new_department(self):
        line = self

        tashkil_id = (
            self.env.context.get("default_egp_tashkil_id")
            or self.env.context.get("active_id")
        )

        if not line.id:
            vals = line._convert_to_write(line._cache)

            if tashkil_id and "egp_tashkil_id" not in vals:
                vals["egp_tashkil_id"] = tashkil_id

            line = self.env["tashkil.line"].create(vals)

        parent_dep = False

        if line.parent_department_id:
            if line.parent_department_id.department_id:
                parent_dep = line.parent_department_id.department_id.id

        dep_vals = {
            "name": line.name,
            "code": line.code,
            "parent_id": parent_dep,
            "organization_year": (
                line.egp_tashkil_id.creation_year
                if line.egp_tashkil_id
                else False
            ),
            "court_level": line.court_level,
        }

        department = self.env["hr.department"].create(dep_vals)
        line.department_id = department.id

        return {
            "type": "ir.actions.act_window",
            "res_model": "egp.tashkil",
            "res_id": tashkil_id,
            "view_mode": "form",
            "view_type": "form",
            "target": "current",
        }

    # ---------------------------------------------------------
    # CREATE NEW JOB POSITION
    # ---------------------------------------------------------

    def action_new_position(self):
        self.ensure_one()

        tashkil_id = (
            self.env.context.get("default_tashkil_id")
            or self.env.context.get("active_id")
        )

        if not self.id:
            raise UserError(_("Please save the position first."))

        line = self

        if line.report_to:
            report_to_job = line.report_to.job_id

            if not report_to_job:
                raise UserError(
                    _(
                        "The selected Report To position does not have an HR Job yet. "
                        "Please create/save the parent position first."
                    )
                )

        department = False

        if line.parent_department_id:
            department = line.parent_department_id.department_id

            if not department:
                raise UserError(
                    _(
                        "The selected Department position does not have a "
                        "Department configured."
                    )
                )

        position_vals = {
            "name": line.name,
            "code": line.code,
            "job_title": line.job_title.id if line.job_title else False,
            "position_types": line.position_types,
            "position_type": line.position_type,

            # NEW COMMON RANK MODEL
            "rank_id": line.rank_id.id if line.rank_id else False,

            "creation_year": (
                line.egp_tashkil_position_id.creation_year
                if line.egp_tashkil_position_id
                else False
            ),

            "work_location_id": (
                line.position_work_location.id
                if line.position_work_location
                else False
            ),

            "department_id": department.id if department else False,
            "no_of_recruitment": line.position_no_of_recruit,

            "contract_type_id": (
                line.employment_type.id
                if line.employment_type
                else False
            ),

            "custom_job_description": line.custom_job_description,

            "tashkil_id": (
                line.egp_tashkil_position_id.id
                if line.egp_tashkil_position_id
                else False
            ),
        }

        job = self.env["hr.job"].create(position_vals)

        line.write({
            "job_id": job.id,
        })

        return {
            "type": "ir.actions.act_window",
            "res_model": "egp.tashkil",
            "res_id": tashkil_id,
            "view_mode": "form",
            "target": "current",
        }

    # ---------------------------------------------------------
    # EDIT EXISTING JOB POSITION
    # ---------------------------------------------------------

    def action_edit_position(self):
        self.ensure_one()

        line = self

        tashkil_id = self.env.context.get("default_tashkil_id")

        if tashkil_id:
            line.write({
                "egp_tashkil_position_id": tashkil_id
            })

        position_vals = {
            "name": line.name,
            "code": line.code,
            "position_type": line.position_type,

            # NEW COMMON RANK MODEL
            "rank_id": line.rank_id.id if line.rank_id else False,

            "work_location_id": (
                line.position_work_location.id
                if line.position_work_location
                else False
            ),

            "department_id": (
                line.parent_department_id.department_id.id
                if (
                    line.parent_department_id
                    and line.parent_department_id.department_id
                )
                else False
            ),

            "no_of_recruitment": line.position_no_of_recruit,
            "creation_year": line.position_creation_year,

            "contract_type_id": (
                line.employment_type.id
                if line.employment_type
                else False
            ),

            "custom_job_description": line.custom_job_description,

            "report_to_id": (
                line.report_to.job_id.id
                if line.report_to and line.report_to.job_id
                else False
            ),

            "tashkil_id": (
                line.egp_tashkil_position_id.id
                if line.egp_tashkil_position_id
                else False
            ),
        }

        # Keep rank_id even when False, so an empty rank can clear
        # the rank currently stored on the HR Job.
        position_vals = {
            field: value
            for field, value in position_vals.items()
            if field == "rank_id" or value not in (False, None, "")
        }

        if not line.job_id:
            raise UserError(
                _("There is no HR Job linked to this Tashkil position.")
            )

        line.job_id.write(position_vals)

        return {
            "type": "ir.actions.act_window",
            "res_model": "egp.tashkil",
            "res_id": tashkil_id,
            "view_mode": "form",
            "target": "current",
        }
