import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.math.BigDecimal;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicLong;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public final class Main {
  record Order(long id,String side,BigDecimal price,BigDecimal quantity) {}
  private static final ConcurrentLinkedQueue<Order> orders=new ConcurrentLinkedQueue<>();
  private static final AtomicLong ids=new AtomicLong();
  private static void send(HttpExchange x,int code,String body)throws IOException{
    byte[] b=body.getBytes(StandardCharsets.UTF_8); x.getResponseHeaders().set("Content-Type","application/json");
    x.sendResponseHeaders(code,b.length); x.getResponseBody().write(b); x.close();
  }
  private static String field(String body,String key){
    Matcher m=Pattern.compile("\""+key+"\"\\s*:\\s*\"([^\"]+)\"").matcher(body); return m.find()?m.group(1):null;
  }
  public static void main(String[] args)throws Exception{
    int port=Integer.parseInt(System.getenv().getOrDefault("PORT","8080"));
    HttpServer s=HttpServer.create(new InetSocketAddress("0.0.0.0",port),0); s.setExecutor(Executors.newFixedThreadPool(4));
    s.createContext("/health",x->send(x,200,"{\"status\":\"ok\",\"service\":\"matching-api\"}"));
    s.createContext("/orders",x->{
      if("GET".equals(x.getRequestMethod())){
        StringBuilder b=new StringBuilder("{\"orders\":["); boolean first=true;
        for(Order o:orders){if(!first)b.append(',');first=false;b.append("{\"id\":").append(o.id()).append(",\"side\":\"").append(o.side()).append("\",\"price\":\"").append(o.price()).append("\",\"quantity\":\"").append(o.quantity()).append("\"}");}
        send(x,200,b.append("]}").toString()); return;
      }
      if(!"POST".equals(x.getRequestMethod())){send(x,405,"{\"error\":\"method_not_allowed\"}");return;}
      String body=new String(x.getRequestBody().readAllBytes(),StandardCharsets.UTF_8);
      String side=field(body,"side"),price=field(body,"price"),qty=field(body,"quantity");
      if(side==null||price==null||qty==null||(!side.equals("BUY")&&!side.equals("SELL"))){send(x,400,"{\"error\":\"side_price_quantity_required\"}");return;}
      try{BigDecimal p=new BigDecimal(price),q=new BigDecimal(qty);if(p.signum()<=0||q.signum()<=0)throw new NumberFormatException();
        long id=ids.incrementAndGet();orders.add(new Order(id,side,p,q));send(x,201,"{\"orderId\":"+id+",\"status\":\"accepted\"}");
      }catch(NumberFormatException e){send(x,400,"{\"error\":\"price_and_quantity_must_be_positive_decimals\"}");}
    });
    s.start();
  }
}