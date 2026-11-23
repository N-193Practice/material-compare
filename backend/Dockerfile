# ビルドステージは実行マシンのCPU（BUILDPLATFORM）で動かす。
# Java のバイトコードは CPU に依存しないので、x86 の CI でも高速に ARM(Graviton) 用イメージを作れる。
FROM --platform=$BUILDPLATFORM maven:3.9-eclipse-temurin-25 AS build
WORKDIR /app
COPY pom.xml .
RUN mvn -q dependency:go-offline
COPY src ./src
RUN mvn -q package -DskipTests

FROM eclipse-temurin:25-jre
WORKDIR /app
# root で動かさない
RUN useradd --system --uid 1001 appuser
COPY --from=build /app/target/*.jar app.jar
USER appuser
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]
