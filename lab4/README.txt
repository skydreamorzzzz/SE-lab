实验四工作目录

本目录位于原Git仓库E:\lab3\implementation\lab4，与lab3并列，沿用main分支和历史。
从“实验四报告文案初稿.txt”和“证据索引.txt”开始阅读。

project：可编译、可运行的实验四源码及JUnit/Jazzer测试。
analyze：SpotBugs、GPT-6、PMD的原始结果和TP/FP判定。
test：隔离植入/修复样例、崩溃输入、测试清单和复现脚本。
evidence：修复前后日志、66次测试报告、JaCoCo报告、真实GitHub成功截图和CI结果。

本机进入project运行 ./mvn-local.ps1 verify；其他Java21/Maven环境运行mvn verify。
启动运行mvn spring-boot:run，默认端口8080；管理员环境变量见project/README.md。

TXT是辅助初稿，尚未代替本人确认后的实验报告.pdf。
