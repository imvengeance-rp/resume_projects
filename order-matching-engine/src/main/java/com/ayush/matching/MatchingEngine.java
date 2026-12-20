package com.ayush.matching;
import java.util.*;

/** Single-writer price-time priority order book; callers serialize submissions at the engine boundary. */
public final class MatchingEngine {
 public enum Side { BUY, SELL }
 public record Order(String id, Side side, long price, long quantity, long sequence) {}
 public record Fill(String buyId,String sellId,long price,long quantity) {}
 private final PriorityQueue<Order> buys=new PriorityQueue<>(Comparator.comparingLong(Order::price).reversed().thenComparingLong(Order::sequence));
 private final PriorityQueue<Order> sells=new PriorityQueue<>(Comparator.comparingLong(Order::price).thenComparingLong(Order::sequence));
 private final Map<String,Order> active=new HashMap<>(); private final List<Fill> fills=new ArrayList<>(); private long sequence;
 public synchronized List<Fill> submit(String id,Side side,long price,long qty){
  if(id==null||id.isBlank()||side==null||price<=0||qty<=0)throw new IllegalArgumentException("invalid order");
  if(active.containsKey(id))throw new IllegalArgumentException("duplicate active order id");
  long remaining=qty; List<Fill> created=new ArrayList<>(); PriorityQueue<Order> contra=side==Side.BUY?sells:buys;
  while(remaining>0&&!contra.isEmpty()){
   Order top=contra.peek(); boolean crosses=side==Side.BUY?price>=top.price():price<=top.price(); if(!crosses)break;
   contra.poll(); active.remove(top.id()); long traded=Math.min(remaining,top.quantity()); remaining-=traded; long restingLeft=top.quantity()-traded;
   String buy=side==Side.BUY?id:top.id(), sell=side==Side.SELL?id:top.id(); Fill f=new Fill(buy,sell,top.price(),traded); fills.add(f);created.add(f);
   if(restingLeft>0){Order rest=new Order(top.id(),top.side(),top.price(),restingLeft,top.sequence());contra.add(rest);active.put(rest.id(),rest);}
  }
  if(remaining>0){Order rest=new Order(id,side,price,remaining,sequence++);(side==Side.BUY?buys:sells).add(rest);active.put(id,rest);}
  return List.copyOf(created);
 }
 public synchronized boolean cancel(String id){Order o=active.remove(id);if(o==null)return false;(o.side()==Side.BUY?buys:sells).remove(o);return true;}
 public synchronized int activeCount(){return active.size();} public synchronized List<Fill> fills(){return List.copyOf(fills);}
 public synchronized long executedQuantity(){return fills.stream().mapToLong(Fill::quantity).sum();}
}
