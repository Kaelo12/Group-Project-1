from . import reviews
from . import resources
from . import recipes
from . import promotions
from . import payments
from . import menu_items
from . import customers
from . import orders, order_details


def load_routes(app):
    app.include_router(orders.router)
    app.include_router(order_details.router)
    app.include_router(customers.router)
    app.include_router(menu_items.router)
    app.include_router(payments.router)
    app.include_router(promotions.router)
    app.include_router(recipes.router)
    app.include_router(resources.router)
    app.include_router(reviews.router)

