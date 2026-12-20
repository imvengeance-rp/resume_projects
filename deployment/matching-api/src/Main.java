import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.math.BigDecimal;
import java.net.InetSocketAddress;
import java.net.URI;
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
  private static void send(HttpExchange x,int code,String body)throws IOException{
    byte[] b=body.getBytes(StandardCharsets.UTF_8); x.getResponseHeaders().set("Content-Type","application/json; charset=utf-8");
    x.getResponseHeaders().set("Cache-Control","no-store"); x.sendResponseHeaders(code,b.length); x.getResponseBody().write(b); x.close();
  }
  private static String field(String body,String key){
    Matcher m=Pattern.compile("\""+Pattern.quote(key)+"\"\\s*:\\s*\"([^\"]+)\"").matcher(body); return m.find()?m.group(1):null;
  }
  private static void initialize() throws SQLException {
    try(Connection c=db(); Statement s=c.createStatement()) {
      s.executeUpdate("CREATE INDEX IF NOT EXISTS idx_orders_created_at ON orders(created_at DESC)");
    }
  }
  public static void main(String[] args)throws Exception{
    initialize();
    int port=Integer.parseInt(System.getenv().getOrDefault("PORT","8080"));
    HttpServer s=HttpServer.create(new InetSocketAddress("0.0.0.0",port),0); s.setExecutor(Executors.newFixedThreadPool(8));
    s.createContext("/health",x->{
      try(Connection c=db(); Statement st=c.createStatement(); ResultSet r=st.executeQuery("SELECT 1")) { r.next(); send(x,200,"{\"status\":\"ok\",\"service\":\"matching-api\",\"database\":\"ok\"}"); }
      catch(Exception e) { send(x,503,"{\"status\":\"unavailable\",\"database\":\"error\"}"); }
    });
    s.createContext("/orders",x->{
      if("GET".equals(x.getRequestMethod())){
        try(Connection c=db(); PreparedStatement p=c.prepareStatement("SELECT order_id,side,price,quantity FROM orders ORDER BY order_id"); ResultSet r=p.executeQuery()) {
          StringBuilder b=new StringBuilder("{\"orders\":["); boolean first=true;
          while(r.next()){if(!first)b.append(',');first=false;b.append("{\"id\":").append(r.getLong(1)).append(",\"side\":\"").append(r.getString(2)).append("\",\"price\":\"").append(r.getBigDecimal(3).stripTrailingZeros().toPlainString()).append("\",\"quantity\":\"").append(r.getBigDecimal(4).stripTrailingZeros().toPlainString()).append("\"}");}
          send(x,200,b.append("]}").toString());
        } catch(Exception e) { send(x,503,"{\"error\":\"database_unavailable\"}"); }
        return;
      }
      if(!"POST".equals(x.getRequestMethod())){send(x,405,"{\"error\":\"method_not_allowed\"}");return;}
      String body=new String(x.getRequestBody().readAllBytes(),StandardCharsets.UTF_8);
      String side=field(body,"side"),price=field(body,"price"),qty=field(body,"quantity");
      if(side==null||price==null||qty==null||(!side.equals("BUY")&&!side.equals("SELL"))){send(x,400,"{\"error\":\"side_price_quantity_required\"}");return;}
      try{
        BigDecimal p=new BigDecimal(price),q=new BigDecimal(qty);
        if(p.signum()<=0||q.signum()<=0) throw new NumberFormatException();
        try(Connection c=db(); PreparedStatement st=c.prepareStatement("INSERT INTO orders(side,price,quantity) VALUES (?,?,?) RETURNING order_id")) {
          st.setString(1,side); st.setBigDecimal(2,p); st.setBigDecimal(3,q);
          try(ResultSet r=st.executeQuery()){r.next();send(x,201,"{\"orderId\":"+r.getLong(1)+",\"status\":\"accepted\"}");}
        }
      }catch(NumberFormatException e){send(x,400,"{\"error\":\"price_and_quantity_must_be_positive_decimals\"}");}
      catch(Exception e){send(x,503,"{\"error\":\"database_unavailable\"}");}
    });
    s.start();
  }
}
