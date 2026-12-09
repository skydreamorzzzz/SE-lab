# 实验四项目源码

从同一仓库 `lab3`（基线提交 `af2b5ae1d1534d6a6a800156cfa7ec6d4e65fa6d`）复制，保留原实验三成果。
Java 21、Maven、Spring Boot 3.5.7、H2；首次运行需要联网下载依赖。

本机：进入本目录运行 `./mvn-local.ps1 verify`；其他环境运行 `mvn verify`。
启动：`mvn spring-boot:run`，浏览器访问 http://localhost:8080。
启动前按 `src/main/java/edu/market/AdminBootstrap.java` 设置初始管理员环境变量。

新增 JUnit 边界、回归、集成测试与 Jazzer 目标均位于 `src/test/java/edu/market/Lab4*Test.java`。
完整验证将性能测试安排在独立且没有 JaCoCo 插桩的 JVM，保持原有性能断言。
默认 Jazzer 测试仅复放语料；设置 `JAZZER_FUZZ=1` 才启动覆盖率引导模糊测试。
隔离植入的故障不参与应用构建，见 `../test/defect-fixtures`，修复版本见 `../test/fixed-fixtures`。
测试记录和截图见 `../test/results`。
