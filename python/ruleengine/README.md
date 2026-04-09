# 规则引擎 (Rule Engine)

一个功能强大的Python规则引擎，使用AST和SymPy实现，支持数据类型识别、数值计算、逻辑计算、in计算、函数调用、日期处理和异常处理。

## 功能特性

- **智能类型识别**：自动检测和转换数据类型
- **强大的表达式解析**：支持复杂的数学和逻辑运算
- **丰富的内置函数**：包括类型检测、类型转换、日期处理、数学运算、字符串操作和列表操作
- **自定义函数支持**：允许注册和使用自定义函数
- **高性能**：通过AST缓存机制提高执行效率
- **友好的错误处理**：详细的错误信息和异常处理

## 安装

### 方法一：直接克隆仓库

```bash
git clone <repository-url>
cd ruleengine
pip install -r requirements.txt
```

### 方法二：通过pip安装（如果发布到PyPI）

```bash
pip install ruleengine
```

## 依赖项

- Python 3.6+
- python-dateutil>=2.8.2

## 快速开始

### 基本用法

```python
from rule_engine import RuleEngine

# 初始化规则引擎
engine = RuleEngine()

# 定义测试数据
data = {
    "price": 100.50,
    "quantity": 5,
    "discount": 0.1,
    "in_stock": True,
    "categories": ["fruit", "electronics"],
    "order_date": "2026-04-09"
}

# 评估单个表达式
result = engine.evaluate("price * quantity * (1 - discount)", data)
print(f"总价: {result}")

# 处理多个规则
rules = {
    "total_price": "price * quantity * (1 - discount)",
    "is_expensive": "price > 50 and in_stock",
    "is_fruit": "'fruit' in categories",
    "delivery_date": "date_add(order_date, 3)"
}

result = engine.process_json(data, rules)
print(result)
```

### 自定义函数

```python
from rule_engine import RuleEngine

# 初始化规则引擎
engine = RuleEngine()

# 定义自定义函数
def calculate_tax(price, rate=0.08):
    return price * rate

# 注册自定义函数
engine.add_function("calculate_tax", calculate_tax)

# 使用自定义函数
data = {"price": 100}
result = engine.evaluate("calculate_tax(price)", data)
print(f"税额: {result}")
```

## 支持的操作符

### 算术操作符
- `+`：加法
- `-`：减法
- `*`：乘法
- `/`：除法
- `//`：地板除法
- `%`：取模
- `**`：幂运算

### 比较操作符
- `==`：等于
- `!=`：不等于
- `<`：小于
- `<=`：小于等于
- `>`：大于
- `>=`：大于等于
- `in`：包含
- `not in`：不包含
- `is`：身份比较
- `is not`：身份比较

### 逻辑操作符
- `and`：逻辑与
- `or`：逻辑或
- `not`：逻辑非

## 内置函数

### 类型检测
- `is_number(value)`：检查是否为数值
- `is_string(value)`：检查是否为字符串
- `is_date(value)`：检查是否为日期
- `is_boolean(value)`：检查是否为布尔值
- `is_list(value)`：检查是否为列表
- `is_dict(value)`：检查是否为字典
- `get_type(value)`：获取数据类型

### 类型转换
- `to_number(value)`：转换为数值
- `to_string(value)`：转换为字符串
- `to_boolean(value)`：转换为布尔值
- `to_decimal(value)`：转换为Decimal

### 日期函数
- `date_add(date, days)`：添加天数
- `date_sub(date, days)`：减去天数
- `date_add_months(date, months)`：添加月数
- `date_sub_months(date, months)`：减去月数
- `date_add_years(date, years)`：添加年数
- `date_sub_years(date, years)`：减去年数
- `date_format(date, format)`：格式化日期
- `today()`：获取今天的日期
- `now()`：获取当前时间
- `days_between(date1, date2)`：计算两个日期之间的天数

### 数学函数
- `abs(value)`：绝对值
- `round(value, digits)`：四舍五入
- `max(*values)`：最大值
- `min(*values)`：最小值
- `sum(iterable)`：求和
- `len(value)`：长度

### 字符串函数
- `upper(string)`：转大写
- `lower(string)`：转小写
- `strip(string)`：去除首尾空白
- `split(string, sep)`：分割字符串
- `join(iterable, string)`：连接字符串
- `replace(string, old, new)`：替换字符串
- `contains(string, substring)`：检查是否包含子串
- `startswith(string, prefix)`：检查是否以前缀开头
- `endswith(string, suffix)`：检查是否以后缀结尾

### 列表函数
- `append(list, item)`：添加元素
- `extend(list1, list2)`：扩展列表
- `filter(list, function)`：过滤列表
- `map(list, function)`：映射列表

## 示例

### 数值计算
```python
"price * quantity * (1 - discount)"
"round(price * (1 - discount), 2)"
"(price + 10) * quantity - (discount * 100)"
```

### 字符串操作
```python
"product_name + supplement"
"upper(product_full_name)"
"contains(product_name, 'Apple')"
```

### 日期操作
```python
"date_add(order_date, delivery_days)"
"date_format(delivery_date, '%Y年%m月%d日')"
"date_add_months(order_date, 1)"
"days_between(order_date, today())"
```

### 逻辑计算
```python
"price > 50 and in_stock"
"delivery_days <= 5 or in_stock"
"not in_stock"
```

### 列表操作
```python
"'fruit' in categories"
"len(categories)"
"filter(categories, lambda x: len(x) > 4)"
```

## 性能优化

规则引擎使用AST缓存机制来提高性能，对于重复执行的相同表达式，只会解析一次，然后缓存解析结果。如果需要清空缓存，可以调用：

```python
engine.clear_cache()
```

## 错误处理

规则引擎会捕获并处理执行过程中的错误，返回详细的错误信息：

```python
try:
    result = engine.evaluate("undefined_variable + 1", {})
except Exception as e:
    print(f"错误: {e}")
```

## 许可证

MIT License

## 贡献

欢迎提交问题和改进建议！
