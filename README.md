# Luoyang Housing Analytics

这个项目记录了一次洛阳二手房数据系统交付：从房源采集、多源去重、MySQL 落库，到清洗、可视化、机器学习预测，再做成 Spring Boot 后台给人浏览和试算。

我把它放进作品集，不是因为房价预测模型有多神，而是因为它很完整地暴露了一类数据项目的真实难点：数据入口不稳定、平台字段不统一、验证流程会拖慢进度、清洗规则要能解释，最后还得让非技术用户能看到结果。

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![Spring Boot](https://img.shields.io/badge/Spring%20Boot-2.7-6DB33F?logo=springboot&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?logo=mysql&logoColor=white)
![scikit--learn](https://img.shields.io/badge/scikit--learn-modeling-F7931E)
![License](https://img.shields.io/badge/license-MIT-green)

```mermaid
flowchart LR
    A[房产网站房源] --> B[Python 采集]
    B --> C[CSV 暂存 / 去重]
    C --> D[MySQL 原始表]
    D --> E[字段清洗和特征转换]
    E --> F[可视化图表]
    E --> G[模型训练和评估]
    D --> H[Spring Boot 后台]
    E --> H
    G --> H
```

关键词：洛阳二手房、房地产数据分析、Python 爬虫、MySQL、数据清洗、房价预测、Spring Boot、ECharts、接码平台经验。

## 🚀 先跑样例

公开版不附带全量房源数据。可以先看脱敏样例和图表产物：

```bash
git clone https://github.com/Ce-Legend/luoyang-housing-analytics.git
cd luoyang-housing-analytics
```

Python 依赖：

```bash
python -m pip install -r crawler/requirements.txt
python -m pip install -r analysis/requirements.txt
```

本地配置数据库：

```bash
copy crawler\config.example.py crawler\config.py
```

把 `crawler/config.py` 里的 MySQL 连接改成本机配置，或通过环境变量传入 `MYSQL_HOST`、`MYSQL_USER`、`MYSQL_PASSWORD`、`MYSQL_DATABASE`。

初始化表结构：

```bash
cd crawler
python init_db.py
```

启动 Web 系统：

```bash
cd ../springboot-system
mvn spring-boot:run
```

访问 `http://localhost:8080`。公开版只保留演示账号占位，真实使用前请在 `sql/init.sql` 中重置用户和密码策略。

## 📦 这个仓库里有什么

```text
.
├── crawler/
│   ├── spider_baixing.py       # 百姓网采集样例，含字段解析和去重逻辑
│   ├── init_db.py              # MySQL 初始化入口
│   └── config.example.py       # 脱敏配置模板
├── analysis/
│   ├── preprocess.py           # 户型、楼层、区域、装修、房龄清洗
│   ├── visualization.py        # 区域、户型、相关性、价格分布图
│   ├── model.py                # 多模型训练、评估和单房源预测
│   └── output/*.png            # 聚合图表样例
├── springboot-system/          # Spring Boot + Thymeleaf 管理后台
├── sql/init.sql                # 表结构和演示用户
├── examples/sample_houses.csv  # 脱敏样例数据
└── docs/                       # 项目复盘和公开边界
```

## 🧭 最值得留下来的经验

### 接码平台不是主角，但它改变了效率

这个项目里，我第一次意识到接码平台这类工具能显著降低验证环节的摩擦。之前我把短信验证、账号注册、登录确认都当成手工杂活处理，结果采集调试经常被这些动作打断。

后来我把验证环节单独看成流程依赖：哪些账号需要人工授权，哪些验证只发生在初始化，哪些步骤会影响后续批量运行。这个意识让项目推进顺了很多。

公开仓库不会放平台名称、账号、调用方式或规避细节。对作品集来说，真正有价值的是这个工程判断：数据项目不只拼爬虫代码，账号、验证、环境、数据入口也要被纳入流程设计。

### 多源数据比单源页面更重要

原始项目合并了房天下、贝壳、安居客、百姓网等来源。不同平台字段口径不一样，价格、面积、楼层、区域写法也不一样。单源数据看起来更干净，但偏差更明显；多源合并后必须做去重和标准化，后面的分析才站得住。

### 清洗规则要能解释

`preprocess.py` 没有直接把字符串丢给模型，而是先把字段变成人能理解的特征：

- `3室2厅1卫` 拆成房间数、厅数、卫生间数。
- `中楼层(共18层)` 拆成楼层高低和总楼层数。
- 商圈文本归并到洛龙区、西工区、老城区、涧西区、瀍河区、吉利区等行政区。
- 装修文本映射成等级。
- 建造年份转换成房龄。

这样模型结果、图表和后台筛选都能共用同一套口径。

### 预测要有边界

项目训练了线性回归、岭回归、Lasso、随机森林、梯度提升等模型。原始结果里随机森林最好，但 R² 并不夸张，说明结构化字段只能解释一部分价格差异。

所以我更愿意把它写成房价预测辅助，而不是估价系统。它适合演示特征工程、模型对比和可视化，不适合替代真实估价。

## 📊 原始项目结果

原始交付版曾整理出 10,123 条房源数据：

| 来源 | 数量 |
| --- | ---: |
| 房天下 | 4,285 |
| 贝壳找房 | 2,558 |
| 安居客 | 2,334 |
| 百姓网 | 845 |

模型对比结果中，随机森林表现最好：

| 模型 | RMSE | MAE | R² |
| --- | ---: | ---: | ---: |
| 线性回归 | 67.90 | 35.29 | 0.1731 |
| 岭回归 | 67.90 | 35.29 | 0.1731 |
| Lasso 回归 | 67.90 | 35.28 | 0.1733 |
| 随机森林 | 64.41 | 23.89 | 0.2560 |
| 梯度提升 | 67.00 | 24.92 | 0.1951 |

交叉验证 R² 为 0.6518，误差不超过 20% 的样本约 52.3%，误差不超过 30% 的样本约 68.9%。

## 🖼️ 图表样例

聚合图表保留在 [analysis/output](analysis/output)：

- `bar_chart.png`：各区域房源数量和均价对比。
- `pie_chart.png`：户型分布。
- `scatter_chart.png`：面积、房龄等因素和总价关系。
- `heatmap.png`：特征相关性。
- `boxplot.png`：各区域价格分布。
- `feature_importance.png`：随机森林特征重要性。
- `prediction_results.png`：预测效果和模型对比。

## ⚙️ 公开版边界

这个仓库只保留脱敏后的作品集版本。全量 CSV、数据库密码、验证码/接码平台信息、模型 pkl、压缩包、Maven `target/` 都已移除。

真实采集时请遵守目标网站的服务条款、访问频率限制和数据使用边界；遇到账号或验证要求时，使用合规授权方式处理。

## License

MIT
