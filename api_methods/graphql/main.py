from typing import List, Optional
import strawberry
from fastapi import FastAPI
from strawberry.fastapi import GraphQLRouter


ORDERS = {
    42: {
        "order_id": 42,
        "status": "paid",
        "amount": 2499.99,
        "customer": {
            "name": "Raj",
            "email": "raj@example.com"
        },
        "items": [
            {"name": "MacBook Pro", "quantity": 1},
            {"name": "AirPods", "quantity": 1}
        ]
    },
    43: {
        "order_id": 43,
        "status": "paid",
        "amount": 599.00,
        "customer": {
            "name": "Alice",
            "email": "alice@example.com"
        },
        "items": [
            {"name": "iPad Air", "quantity": 1}
        ]
    }
}
NEXT_ID = 100

@strawberry.type
class Customer:
    name: str
    email: str


@strawberry.type
class Item:
    name: str
    quantity: int


@strawberry.type
class Order:
    order_id: int
    status: str
    amount: float
    customer: Customer
    items: List[Item]


def build_order(data: dict) -> Order:
    return Order(
        order_id=data["order_id"],
        status=data["status"],
        amount=data["amount"],
        customer=Customer(
            name=data["customer"]["name"],
            email=data["customer"]["email"]
        ),
        items=[
            Item(
                name=item["name"],
                quantity=item["quantity"]
            )
            for item in data["items"]
        ]
    )


@strawberry.type
class Mutation:

    @strawberry.mutation
    def create_order(self, customer_email: str, amount: float) -> Order:
        global NEXT_ID

        order_id = NEXT_ID
        NEXT_ID += 1

        new_order = {
            "order_id": order_id,
            "status": "created",
            "amount": amount,
            "customer": {
                "name": "Unknown",
                "email": customer_email
            },
            "items": []
        }

        ORDERS[order_id] = new_order

        return build_order(new_order)

@strawberry.type
class Query:

    @strawberry.field
    def order(self, order_id: int) -> Optional[Order]:
        data = ORDERS.get(order_id)

        if data is None:
            return None

        return build_order(data)

    @strawberry.field
    def orders(self) -> List[Order]:
        return [build_order(data) for data in ORDERS.values()]


schema = strawberry.Schema(query=Query, mutation= Mutation)

graphql_app = GraphQLRouter(schema)

app = FastAPI(title="Order GraphQL API")
app.include_router(graphql_app, prefix="/graphql")


