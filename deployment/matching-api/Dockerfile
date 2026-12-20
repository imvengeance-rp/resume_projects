FROM eclipse-temurin:21-jdk AS build
WORKDIR /app
COPY src/Main.java .
RUN javac --add-modules jdk.httpserver Main.java && jar --create --file app.jar --main-class Main Main*.class
FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /app/app.jar .
ENV PORT=8080
EXPOSE 8080
USER 10001
CMD ["java","--add-modules","jdk.httpserver","-jar","app.jar"]
