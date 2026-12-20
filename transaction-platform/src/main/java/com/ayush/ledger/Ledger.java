package com.ayush.ledger;

import java.math.BigDecimal;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

/** Thread-safe in-memory double-entry ledger. Amounts are decimal and strictly positive. */
public final class Ledger {
    public record Transfer(String idempotencyKey, String from, String to, BigDecimal amount) {}
    public record Result(String transactionId, boolean replayed, BigDecimal sourceBalance, BigDecimal targetBalance) {}
    private final Map<String, BigDecimal> balances = new HashMap<>();
    private final Map<String, Result> idempotency = new HashMap<>();
    private final List<String> journal = new ArrayList<>();

    public Ledger(Map<String, BigDecimal> opening) {
        opening.forEach((k,v) -> { if (k == null || k.isBlank() || v == null || v.signum() < 0) throw new IllegalArgumentException("invalid opening balance"); balances.put(k, v); });
    }

    public synchronized Result transfer(Transfer t) {
        Objects.requireNonNull(t, "transfer");
        if (t.idempotencyKey() == null || t.idempotencyKey().isBlank()) throw new IllegalArgumentException("idempotency key required");
        if (t.from() == null || t.to() == null || t.from().equals(t.to())) throw new IllegalArgumentException("distinct accounts required");
        if (t.amount() == null || t.amount().scale() > 2 || t.amount().signum() <= 0) throw new IllegalArgumentException("amount must be positive with at most 2 decimals");
        Result previous = idempotency.get(t.idempotencyKey());
        if (previous != null) {
            String signature = journal.stream().filter(x -> x.startsWith(t.idempotencyKey()+"|")).findFirst().orElse("");
            String requested = t.idempotencyKey()+"|"+t.from()+"|"+t.to()+"|"+t.amount().toPlainString();
            if (!signature.equals(requested)) throw new IllegalArgumentException("idempotency key reused with different request");
            return new Result(previous.transactionId(), true, balances.get(t.from()), balances.get(t.to()));
        }
        BigDecimal from = balances.get(t.from()), to = balances.get(t.to());
        if (from == null || to == null) throw new IllegalArgumentException("unknown account");
        if (from.compareTo(t.amount()) < 0) throw new IllegalStateException("insufficient funds");
        balances.put(t.from(), from.subtract(t.amount()));
        balances.put(t.to(), to.add(t.amount()));
        String tx = UUID.randomUUID().toString();
        journal.add(t.idempotencyKey()+"|"+t.from()+"|"+t.to()+"|"+t.amount().toPlainString());
        Result result = new Result(tx, false, balances.get(t.from()), balances.get(t.to()));
        idempotency.put(t.idempotencyKey(), result);
        return result;
    }
    public synchronized BigDecimal balance(String account) { if (!balances.containsKey(account)) throw new IllegalArgumentException("unknown account"); return balances.get(account); }
    public synchronized BigDecimal total() { return balances.values().stream().reduce(BigDecimal.ZERO, BigDecimal::add); }
    public synchronized int journalSize() { return journal.size(); }
    public synchronized boolean journalBalanced() { return journal.stream().allMatch(s -> s.split("\\|", -1).length == 4); }
}
