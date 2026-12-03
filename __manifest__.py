{
    'name': 'Gym Management',
    'version': '1.0',
    'category': 'Gym Management',
    'summary': 'Manage gym plans, members and subscriptions',
    'depends': ['base'],
    'data': [
        'security/gym_security.xml',
        'security/ir.model.access.csv',
        'views/gym_plan_views.xml',
        'views/gym_member_views.xml',
        'views/gym_subscription_views.xml',
        'views/gym_menus.xml',
        'data/gym_subscription_cron.xml',
    ],
    'installable': True,
    'license': 'LGPL-3',
}