import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.math.BigDecimal;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Executors;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public final class Main {
  private static final ConcurrentHashMap<String, BigDecimal> balances = new ConcurrentHashMap<>();
  private static final Pattern FIELD = Pattern.compile("\"%s\"\\s*:\\s*\"([^\"]+)\"");
  private static String field(String body, String name) {
    Matcher m = Pattern.compile("\"" + Pattern.quote(name) + "\"\\s*:\\s*\"([^\"]+)\"").matcher(body);
    return m.find() ? m.group(1) : null;
  }
  private static void respond(HttpExchange x, int status, String body) throws IOException {
    byte[] bytes=body.getBytes(StandardCharsets.UTF_8);
    x.getResponseHeaders().set("Content-Type","application/json; charset=utf-8");
    x.getResponseHeaders().set("Cache-Control","no-store");
    x.sendResponseHeaders(status,bytes.length); x.getResponseBody().write(bytes); x.close();
  }
  public static void main(String[] args) throws Exception {
    int port=Integer.parseInt(System.getenv().getOrDefault("PORT","8080"));
    balances.putIfAbsent("demo-source",new BigDecimal("1000.00"));
    balances.putIfAbsent("demo-destination",new BigDecimal("100.00"));
    HttpServer server=HttpServer.create(new InetSocketAddress("0.0.0.0",port),0);
    server.setExecutor(Executors.newFixedThreadPool(4));
    server.createContext("/health",x->respond(x,200,"{\"status\":\"ok\",\"service\":\"transaction-api\"}"));
    server.createContext("/accounts/",x->{
      String id=x.getRequestURI().getPath().substring("/accounts/".length());
      BigDecimal value=balances.get(id);
      if(value==null) respond(x,404,"{\"error\":\"account_not_found\"}");
      else respond(x,200,"{\"accountId\":\""+id+"\",\"balance\":\""+value.toPlainString()+"\"}");
    });
    server.createContext("/transactions/transfer",x->{
      if(!"POST".equals(x.getRequestMethod())) { respond(x,405,"{\"error\":\"method_not_allowed\"}"); return; }
      String body=new String(x.getRequestBody().readAllBytes(),StandardCharsets.UTF_8);
      String from=field(body,"from"), to=field(body,"to"), amount=field(body,"amount");
      if(from==null||to==null||amount==null) { respond(x,400,"{\"error\":\"from_to_amount_required\"}"); return; }
      try {
        BigDecimal n=new BigDecimal(amount);
        if(n.signum()<=0 || from.equals(to)) { respond(x,400,"{\"error\":\"invalid_transfer\"}"); return; }
        synchronized(balances) {
          BigDecimal a=balances.get(from), b=balances.get(to);
          if(a==null||b==null) { respond(x,404,"{\"error\":\"account_not_found\"}"); return; }
          if(a.compareTo(n)<0) { respond(x,409,"{\"error\":\"insufficient_funds\"}"); return; }
          balances.put(from,a.subtract(n)); balances.put(to,b.add(n));
        }
        respond(x,201,"{\"status\":\"posted\",\"from\":\""+from+"\",\"to\":\""+to+"\",\"amount\":\""+new BigDecimal(amount).toPlainString()+"\"}");
      } catch(NumberFormatException e) { respond(x,400,"{\"error\":\"amount_must_be_decimal\"}"); }
    });
    server.start();
  }
}