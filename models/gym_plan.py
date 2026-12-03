from odoo import fields, models


class GymPlan(models.Model):
    _name = "gym.plan"
    _description = "Gym Plan"

    name = fields.Char(string="Plan Name", required=True)
    session_count = fields.Integer(string="Number of Sessions", required=True)
    duration_days = fields.Integer(string="Duration (Days)", required=True)
    price = fields.Float(string="Price", required=True)
    active = fields.Boolean(string="Active", default=True)