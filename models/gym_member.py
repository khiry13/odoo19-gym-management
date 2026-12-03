from odoo import fields, models


class GymMember(models.Model):
    _name = "gym.member"
    _description = "Gym Member"
    _rec_name = "partner_id"

    partner_id = fields.Many2one(
        "res.partner",
        string="Contact",
        required=True,
        ondelete="restrict",
    )
    join_date = fields.Date(string="Join Date", default=fields.Date.context_today)
    notes = fields.Text(string="Notes")
    active = fields.Boolean(string="Active", default=True)
    subscription_ids = fields.One2many(
        "gym.subscription",
        "member_id",
        string="Subscriptions",
    )

    _partner_uniq = models.Constraint(
        "unique(partner_id)",
        "Each contact can be linked to one gym member only.",
    )