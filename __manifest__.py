{
    'name': 'EGP HR ORG-Structure',
    'version': '17.1.0',
    'summary': 'EGP HR ORG-Structure module streamlines Supreme Court HR ORG-Structure processes',
    'description': 'MCIT-Afghanistan EGP HR',
    'category': 'Custom',
    'sequence': -3,
    'license': 'LGPL-3',
    'author': 'Javed Ahmadzai',
    'website': 'https://mcit.gov.af/',
    'depends': ['hr', 'mail', 'base', 'hr_gamification', 'hr_recruitment', 'hr_recruitment_skills'],
    'data': [
        'security/egp_hr_org_structure_groups.xml',
        'security/ir.model.access.csv',
        'security/egp_hr_org_structure_security.xml',
        'data/egp_hr_structure_sequence.xml',
        'data/egp_hr_org_structure_res_partner_default_data.xml',
        'data/egp_hr_org_structure_work_location_default_data.xml',
        'data/egp_hr_org_structure_contract_type_default_data.xml',
        'data/egp_hr_org_structure_users_default_data.xml',
        # 'data/res_country_state_data.xml',
        # 'data/district_default_data.xml',
        'data/position_rank_default_data.xml',
        'views/egp_hr_org_structure_department_view.xml',
        'views/egp_hr_org_structure_job_view.xml',
        'views/egp_hr_org_structure_work_location_view.xml',
        'views/egp_hr_org_structure_tashkil_view.xml',
        'views/egp_hr_resume_line_form_inherited.xml',
        'views/egp_hr_res_company_view.xml',
        'report/egp_hr_org_structure_job_summary_paper_format.xml',
        'report/egp_hr_org_structure_job_summary_template.xml',
        'report/egp_hr_org_structure_job_description_template.xml',
        'report/egp_hr_org_structure_tashkil_report_template.xml',
        'report/egp_hr_org_structure_job_report_template.xml',
        'wizard/egp_hr_org_structure_tashkil_wizard_report_form_view.xml',
        'report/egp_hr_org_structure_formation_compare_report_template.xml',
        'report/egp_hr_org_structure_military_administrative_position_report_template.xml',
        'report/egp_hr_empty_positions_template.xml',
        'report/egp_hr_tashkil_report_template.xml',
        'report/egp_hr_structure_report_action.xml',
        'report/hr_org_structure_department_based_position_report_template.xml',
    ],
"assets": {
        'web.assets_backend': [
            # JavaScript
            'egp_hr_org_structure/static/src/js/qcent_many2many_attachment_preview.js',

            # XML
            'egp_hr_org_structure/static/src/xml/qcent_many2many_attachment_preview_template.xml',

            # CSS
        ],
    },

    'demo': [
    ],
    'images': ['static/description/icon.png'],
    'installable': True,
    'application': True,
    'auto_install': False,
}
