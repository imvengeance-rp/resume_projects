package com.ayush.ledger;
import java.math.BigDecimal;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;

public final class LedgerTest {
 static BigDecimal d(String s){return new BigDecimal(s);} static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args) throws Exception {
  Map<String,BigDecimal> opening=new HashMap<>(); for(int i=0;i<20;i++) opening.put("A"+i,d("1000.00"));
  Ledger l=new Ledger(opening); BigDecimal total=l.total();
  l.transfer(new Ledger.Transfer("k1","A0","A1",d("10.00")));
  check(l.transfer(new Ledger.Transfer("k1","A0","A1",d("10.00"))).replayed(),"idempotent replay");
  try { l.transfer(new Ledger.Transfer("k1","A0","A2",d("10.00"))); throw new AssertionError("conflicting key accepted"); } catch(IllegalArgumentException expected){}
  try { l.transfer(new Ledger.Transfer("bad","A0","A1",d("99999.00"))); throw new AssertionError("overdraft accepted"); } catch(IllegalStateException expected){}
  try { l.transfer(new Ledger.Transfer("zero","A0","A1",d("0.00"))); throw new AssertionError("zero accepted"); } catch(IllegalArgumentException expected){}
  int threads=16, perThread=250; ExecutorService pool=Executors.newFixedThreadPool(threads); CountDownLatch start=new CountDownLatch(1); List<Future<?>> fs=new ArrayList<>();
  for(int t=0;t<threads;t++){ final int id=t; fs.add(pool.submit(()->{try{start.await(); for(int j=0;j<perThread;j++){int a=(id+j)%20,b=(a+1)%20; try{l.transfer(new Ledger.Transfer("t"+id+"-"+j,"A"+a,"A"+b,d("0.01")));}catch(IllegalStateException ignored){}}}catch(Exception e){throw new RuntimeException(e);}}));}
  start.countDown(); for(Future<?> f:fs)f.get(); pool.shutdown();
  check(l.total().compareTo(total)==0,"money conservation"); for(int i=0;i<20;i++)check(l.balance("A"+i).signum()>=0,"no negative balance");
  check(l.journalBalanced(),"journal shape"); check(l.journalSize()>=1,"journal entries");
  ExecutorService same=Executors.newFixedThreadPool(20); CountDownLatch gate=new CountDownLatch(1); AtomicInteger posted=new AtomicInteger(); fs.clear();
  for(int i=0;i<50;i++)fs.add(same.submit(()->{try{gate.await(); if(!l.transfer(new Ledger.Transfer("same-key","A0","A1",d("0.01"))).replayed())posted.incrementAndGet();}catch(Exception e){throw new RuntimeException(e);}}));
  gate.countDown();for(Future<?> f:fs)f.get();same.shutdown(); check(posted.get()==1,"exactly one same-key posting");
  System.out.println("PASS transaction checks=8; transfersAttempted="+(threads*perThread)+"; journalEntries="+l.journalSize()+"; total="+l.total()+"; sameKeyRequests=50; uniquePostings="+posted.get());
 }
}
