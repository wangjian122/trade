# 概念板块数据分析系统

## 功能介绍

这是一个基于Flask + MySQL + AkShare的金融数据分析系统，主要功能包括：

1. **热门概念查询**：获取涨跌幅前N的概念板块，支持缓存和强制刷新
2. **所有概念查询**：查询数据库中所有历史概念数据
3. **成分股查询**：查看指定概念板块的成分股（按涨跌幅排序）
4. **板块统计**：统计各板块的涨停、跌停家数

## 安装步骤

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 初始化数据库

```bash
python database.py
```

这将自动创建`stock_data`数据库和相关表。

### 3. 测试数据服务

```bash
python data_service.py
```

### 4. 启动Web服务

```bash
python app.py
```

服务将运行在：http://localhost:5000

## 使用说明

### Web界面

1. 访问 http://localhost:5000
2. 在"热门概念"标签中：
   - 设置显示数量（默认10个）
   - 点击"获取热门概念"按钮
   - 点击"查看成分股"按钮查看板块详情

3. 在"所有概念"标签中：
   - 查看历史所有概念数据

4. 在"板块统计"标签中：
   - 查看各板块的涨停、跌停家数统计

### API接口

#### 1. 获取热门概念

```
GET /api/hot-concepts?top_n=10&force_refresh=false
```

参数：
- `top_n`: 获取前N个，默认10
- `force_refresh`: 是否强制刷新，默认false

#### 2. 获取所有概念

```
GET /api/all-concepts
```

#### 3. 获取概念成分股

```
GET /api/concept-stocks?board_name=人工智能&top_n=10&force_refresh=false
```

参数：
- `board_name`: 板块名称（必填）
- `top_n`: 获取前N个，默认10
- `force_refresh`: 是否强制刷新，默认false

#### 4. 获取板块统计

```
GET /api/board-statistics
```

## 数据库结构

### concept_boards（概念板块表）

- id：主键
- date：日期
- board_name：板块名称
- board_code：板块代码
- rank：排名
- change_percent：涨跌幅
- total_market_cap：总市值
- turnover_rate：换手率
- rise_count：上涨家数
- fall_count：下跌家数
- leading_stock：领涨股票
- leading_stock_change：领涨股票涨跌幅
- created_at：创建时间
- updated_at：修改时间
- is_deleted：是否删除

### concept_stocks（概念板块成分股表）

- id：主键
- date：日期
- board_name：板块名称
- stock_code：股票代码
- stock_name：股票名称
- rank：排名
- latest_price：最新价
- change_percent：涨跌幅
- volume：成交量
- turnover：成交额
- amplitude：振幅
- turnover_rate：换手率
- total_market_cap：总市值
- created_at：创建时间
- updated_at：修改时间
- is_deleted：是否删除

## 技术栈

- **后端**：Flask + SQLAlchemy
- **数据库**：MySQL 8.0
- **数据源**：AkShare（东方财富）
- **前端**：原生HTML + CSS + JavaScript
- **UI风格**：金融深色主题

## 注意事项

1. 确保MySQL服务正常运行
2. 数据库用户需要有创建数据库和表的权限
3. 首次使用需要先初始化数据库
4. 数据会自动缓存，如需最新数据请使用"强制刷新"
5. 涨停/跌停判断标准：涨跌幅 >= 9.9% 或 <= -9.9%

## 许可证

MIT License

