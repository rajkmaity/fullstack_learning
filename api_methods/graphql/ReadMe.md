## Example of query and mutation

Query 1:

query {
  order(orderId: 42) {
    orderId
    status
    amount
  }
}

Query 2:

query {
  order(orderId: 42) {
    orderId
    status
    amount
    customer {
      name
      email
    }
    items {
      name
      quantity
    }
  }
}

=======

Mutation:

mutation {
  createOrder(customerEmail: "alice@example.com", amount: 599.00) {
    orderId
    status
    amount
  }
}


