import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.net.InetSocketAddress;
import java.net.URI;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.Properties;
import java.util.concurrent.Executors;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public final class Main {
  private static Connection db() throws SQLException {
    String raw=System.getenv("DATABASE_URL");
    if(raw==null||raw.isBlank()) throw new SQLException("DATABASE_URL is required");
    if(raw.startsWith("jdbc:postgresql:")) return DriverManager.getConnection(raw);
    if(raw.startsWith("postgres://")) raw="postgresql://"+raw.substring("postgres://".length());
    URI uri;
    try { uri=URI.create(raw); } catch(IllegalArgumentException e) { throw new SQLException("Invalid DATABASE_URL",e); }
    if(!"postgresql".equals(uri.getScheme())||uri.getHost()==null) throw new SQLException("DATABASE_URL must be a PostgreSQL URI");
    StringBuilder jdbc=new StringBuilder("jdbc:postgresql://").append(uri.getHost());
    if(uri.getPort()!=-1) jdbc.append(':').append(uri.getPort());
    jdbc.append(uri.getRawPath()==null?"/":uri.getRawPath());
    String query=uri.getRawQuery();
    if(query==null||!query.contains("sslmode=")) query=(query==null?"":query+"&")+"sslmode=require";
    query=query.replace("channel_binding=","channelBinding=");
    jdbc.append('?').append(query);
    Properties props=new Properties();
    String userInfo=uri.getUserInfo();
    if(userInfo!=null) {
      int separator=userInfo.indexOf(':');
      if(separator<0) props.setProperty("user",userInfo);
      else {
        props.setProperty("user",userInfo.substring(0,separator));
        props.setProperty("password",userInfo.substring(separator+1));
      }
    }
    return DriverManager.getConnection(jdbc.toString(),props);
  }
  private static String field(String body, String name) {
    Matcher m = Pattern.compile("\"" + Pattern.quote(name) + "\"\\s*:\\s*\"([^\"]+)\"").matcher(body);
    return m.find() ? m.group(1) : null;
  }
  private static String json(String value) { return value.replace("\\", "\\\\").replace("\"", "\\\""); }
  private static void respond(HttpExchange x, int status, String body) throws IOException {
    byte[] bytes=body.getBytes(StandardCharsets.UTF_8);
    x.getResponseHeaders().set("Content-Type","application/json; charset=utf-8");
    x.getResponseHeaders().set("Cache-Control","no-store");
    x.sendResponseHeaders(status,bytes.length); x.getResponseBody().write(bytes); x.close();
  }
  private static void initialize() throws SQLException {
    try (Connection c=db(); Statement s=c.createStatement()) {
      s.executeUpdate("INSERT INTO accounts(account_id,balance) VALUES ('demo-source',1000.00),('demo-destination',100.00) ON CONFLICT(account_id) DO NOTHING");
    }
  }
  public static void main(String[] args) throws Exception {
    initialize();
    int port=Integer.parseInt(System.getenv().getOrDefault("PORT","8080"));
    HttpServer server=HttpServer.create(new InetSocketAddress("0.0.0.0",port),0);
    server.setExecutor(Executors.newFixedThreadPool(8));
    server.createContext("/health",x->{
      try(Connection c=db(); Statement s=c.createStatement(); ResultSet r=s.executeQuery("SELECT 1")) {
        r.next(); respond(x,200,"{\"status\":\"ok\",\"service\":\"transaction-api\",\"database\":\"ok\"}");
      } catch(Exception e) { respond(x,503,"{\"status\":\"unavailable\",\"database\":\"error\"}"); }
    });
    server.createContext("/accounts/",x->{
      if(!"GET".equals(x.getRequestMethod())) { respond(x,405,"{\"error\":\"method_not_allowed\"}"); return; }
      String id=URLDecoder.decode(x.getRequestURI().getPath().substring("/accounts/".length()),StandardCharsets.UTF_8);
      try(Connection c=db(); PreparedStatement p=c.prepareStatement("SELECT balance FROM accounts WHERE account_id=?")) {
        p.setString(1,id);
        try(ResultSet r=p.executeQuery()) {
          if(!r.next()) respond(x,404,"{\"error\":\"account_not_found\"}");
          else respond(x,200,"{\"accountId\":\""+json(id)+"\",\"balance\":\""+r.getBigDecimal(1).toPlainString()+"\"}");
        }
      } catch(Exception e) { respond(x,503,"{\"error\":\"database_unavailable\"}"); }
    });
    server.createContext("/transactions/transfer",x->{
      if(!"POST".equals(x.getRequestMethod())) { respond(x,405,"{\"error\":\"method_not_allowed\"}"); return; }
      String body=new String(x.getRequestBody().readAllBytes(),StandardCharsets.UTF_8);
      String from=field(body,"from"), to=field(body,"to"), amount=field(body,"amount");
      if(from==null||to==null||amount==null) { respond(x,400,"{\"error\":\"from_to_amount_required\"}"); return; }
      BigDecimal n;
      try { n=new BigDecimal(amount).setScale(2,RoundingMode.UNNECESSARY); }
      catch(Exception e) { respond(x,400,"{\"error\":\"amount_must_be_decimal_with_at_most_two_places\"}"); return; }
      if(n.signum()<=0 || from.equals(to)) { respond(x,400,"{\"error\":\"invalid_transfer\"}"); return; }
      try(Connection c=db()) {
        c.setAutoCommit(false);
        try {
          BigDecimal a=null,b=null;
          String first=from.compareTo(to)<0?from:to, second=from.compareTo(to)<0?to:from;
          try(PreparedStatement p=c.prepareStatement("SELECT account_id,balance FROM accounts WHERE account_id IN (?,?) ORDER BY account_id FOR UPDATE")) {
            p.setString(1,first); p.setString(2,second);
            try(ResultSet r=p.executeQuery()) {
              while(r.next()) { if(r.getString(1).equals(from)) a=r.getBigDecimal(2); if(r.getString(1).equals(to)) b=r.getBigDecimal(2); }
            }
          }
          if(a==null||b==null) { c.rollback(); respond(x,404,"{\"error\":\"account_not_found\"}"); return; }
          if(a.compareTo(n)<0) { c.rollback(); respond(x,409,"{\"error\":\"insufficient_funds\"}"); return; }
          try(PreparedStatement p=c.prepareStatement("UPDATE accounts SET balance=?,updated_at=NOW() WHERE account_id=?")) {
            p.setBigDecimal(1,a.subtract(n)); p.setString(2,from); p.executeUpdate();
            p.setBigDecimal(1,b.add(n)); p.setString(2,to); p.executeUpdate();
          }
          try(PreparedStatement p=c.prepareStatement("INSERT INTO transactions(from_account,to_account,amount) VALUES (?,?,?)")) {
            p.setString(1,from); p.setString(2,to); p.setBigDecimal(3,n); p.executeUpdate();
          }
          c.commit();
          respond(x,201,"{\"status\":\"posted\",\"from\":\""+json(from)+"\",\"to\":\""+json(to)+"\",\"amount\":\""+n.toPlainString()+"\"}");
        } catch(Exception e) { c.rollback(); throw e; }
      } catch(Exception e) { respond(x,503,"{\"error\":\"database_unavailable\"}"); }
    });
    server.start();
  }
}
