# 04_20 — E-Commerce Backend

**Level:** L3–L5.

## Goal
Model a commerce domain where data integrity matters more than convenient CRUD.

## Domain
Users, products, categories, carts, orders, order items, inventory, addresses, and admin roles.

## Requirements
- Catalog with filtering, sorting, and pagination.
- Cart operations validate product status and quantity.
- Order creation stores a price snapshot and quantities.
- Inventory decrement and order creation have a defensible transaction boundary.
- Duplicate checkout requests are idempotent.
- Admin operations are authorization-protected.
- Migrations, API docs, logs, tests, and setup are documented.

## Critical cases
- Product becomes unavailable during checkout.
- Inventory is insufficient.
- Two checkouts compete for the last item.
- Client retries after timeout.
- User accesses another user's order.

## Acceptance criteria
- [ ] Schema uses constraints and foreign keys.
- [ ] Order creation is transaction-safe.
- [ ] Duplicate/concurrent behavior is tested or explicitly bounded.
- [ ] Prices are not trusted from the client.
- [ ] Permission-negative tests exist.
- [ ] No payment card data or secrets are stored.

## Stretch
Use a payment-provider sandbox and background notifications. Document reconciliation and recovery.
