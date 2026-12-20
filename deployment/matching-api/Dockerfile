FROM eclipse-temurin:21-jdk AS build
WORKDIR /app
COPY src/Main.java .
RUN apt-get update \
 && apt-get install -y --no-install-recommends curl \
 && rm -rf /var/lib/apt/lists/* \
 && curl -fsSL https://repo.maven.apache.org/maven2/org/postgresql/postgresql/42.7.7/postgresql-42.7.7.jar -o postgresql.jar \
 && javac --add-modules jdk.httpserver Main.java \
 && jar --create --file app.jar --main-class Main Main*.class
FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /app/app.jar .
COPY --from=build /app/postgresql.jar .
ENV PORT=8080
EXPOSE 8080
USER 10001
CMD ["java","--add-modules","jdk.httpserver","-cp","app.jar:postgresql.jar","Main"]
