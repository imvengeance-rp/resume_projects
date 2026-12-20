FROM eclipse-temurin:21-jdk AS build
WORKDIR /app
COPY src/Main.java .
RUN javac --add-modules jdk.httpserver Main.java
FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /app/Main.class .
COPY --from=build /app/Main\$*.class .
ENV PORT=8080
EXPOSE 8080
USER 10001
CMD ["java","--add-modules","jdk.httpserver","Main"]