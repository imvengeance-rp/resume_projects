# Matching API adapter

Standalone Java 21 HTTP demonstration adapter.

- `GET /health`
- `POST /orders` with JSON `{"side":"BUY","price":"101.25","quantity":"2"}`
- `GET /orders`

This adapter accepts and lists orders; it is not the portfolio's full price-time matching engine and does not execute fills. It is in-memory, single-process, unauthenticated, and non-production. Do not use for real trading.