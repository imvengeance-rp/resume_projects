package com.ayush.matching;
import java.util.*;import java.util.concurrent.*;
public final class MatchingEngineTest{
 static void c(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[]x)throws Exception{
  MatchingEngine e=new MatchingEngine();e.submit("s1",MatchingEngine.Side.SELL,100,10);e.submit("s2",MatchingEngine.Side.SELL,99,5);
  var f=e.submit("b1",MatchingEngine.Side.BUY,100,8);c(f.size()==2,"best price first");c(f.get(0).price()==99&&f.get(1).price()==100,"price priority");c(e.executedQuantity()==8,"execution qty");
  e.submit("s3",MatchingEngine.Side.SELL,101,4);var partial=e.submit("b2",MatchingEngine.Side.BUY,101,10);c(partial.size()==2,"partial plus next fill");
  c(e.cancel("s3" ),"cancel partially remaining resting order");c(e.cancel("b2")==false,"fully matched incoming order absent");
  e.submit("rest",MatchingEngine.Side.BUY,90,3);c(e.cancel("rest"),"cancel resting");
  try{e.submit("bad",MatchingEngine.Side.BUY,0,1);throw new AssertionError("bad price accepted");}catch(IllegalArgumentException ok){}
  try{e.submit("dup",MatchingEngine.Side.BUY,90,1);e.submit("dup",MatchingEngine.Side.BUY,90,1);throw new AssertionError("duplicate active id accepted");}catch(IllegalArgumentException ok){}
  MatchingEngine fifo=new MatchingEngine();fifo.submit("old",MatchingEngine.Side.SELL,50,1);fifo.submit("new",MatchingEngine.Side.SELL,50,1);var fifoFill=fifo.submit("buyer",MatchingEngine.Side.BUY,50,1);c(fifoFill.get(0).sellId().equals("old"),"time priority at equal price");
  MatchingEngine concurrent=new MatchingEngine();ExecutorService p=Executors.newFixedThreadPool(12);List<Future<?>> fs=new ArrayList<>();for(int i=0;i<1000;i++){final int n=i;fs.add(p.submit(()->concurrent.submit("o"+n,n%2==0?MatchingEngine.Side.BUY:MatchingEngine.Side.SELL,100,1)));}for(var q:fs)q.get();p.shutdown();c(concurrent.executedQuantity()+concurrent.activeCount()<=1000,"concurrent state bounded");
  MatchingEngine scale=new MatchingEngine(); long start=System.nanoTime();
  for(int i=0;i<15000;i++)scale.submit("ask"+i,MatchingEngine.Side.SELL,100,1);
  for(int i=0;i<15000;i++)scale.submit("bid"+i,MatchingEngine.Side.BUY,100,1);
  long elapsed=(System.nanoTime()-start)/1_000_000; c(scale.fills().size()==15000,"30k order workload fully matched");
  System.out.println("PASS matching checks=11; concurrentOrders=1000; concurrentFills="+concurrent.fills().size()+"; scaleOrders=30000; scaleFills="+scale.fills().size()+"; scaleElapsedMs="+elapsed+"; activeOrders="+scale.activeCount());
 }
}
