from app.tools.read_tools import get_customer, get_order, get_product

class ContextBuilder:

    def __init__(self):
        pass

    def build(self, ticket, entities):

        # Get customer
        customer = None
        try:
            customer = get_customer(ticket.get("customer_email"))
        except:
            customer = None

        # Get order
        order = None
        if entities.get("order_id"):
            try:
                order = get_order(entities["order_id"])
            except:
                order = None

        # Get product
        product = None
        if order:
            try:
                product = get_product(order["product_id"])
            except:
                product = None

        return {
            "customer": customer,
            "order": order,
            "product": product
        }