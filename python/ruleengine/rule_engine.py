# coding=utf-8
"""
    @project: com.work.self
    @Author：LY
    @file： rule_engine.py
    @date：2026/4/9 13:09
    @blogs: """
"""
规则引擎 - 使用 AST 和 SymPy 实现
支持：数据类型识别、数值计算、逻辑计算、in计算、函数调用、日期处理、异常处理
"""

import ast
import json
import operator
import re
from datetime import datetime, timedelta, date
from decimal import Decimal, InvalidOperation
from typing import Any, Dict, List, Union
import sympy
from dateutil.relativedelta import relativedelta


class RuleEngineError(Exception):
    """规则引擎自定义异常"""
    pass


class DataType:
    """数据类型定义"""
    NUMBER = 'number'
    STRING = 'string'
    DATE = 'date'
    BOOLEAN = 'boolean'
    LIST = 'list'
    DICT = 'dict'
    NONE = 'none'


class TypeConverter:
    """类型转换器 - 智能转换数据类型而不丢失精度"""

    @staticmethod
    def to_decimal(value: Any) -> Decimal:
        """转换为Decimal，保持精度"""
        if isinstance(value, Decimal):
            return value
        if isinstance(value, (int, float)):
            return Decimal(str(value))
        if isinstance(value, str):
            try:
                return Decimal(value)
            except InvalidOperation:
                raise RuleEngineError(f"无法将字符串 '{value}' 转换为数值")
        raise RuleEngineError(f"无法将类型 {type(value)} 转换为数值")

    @staticmethod
    def to_number(value: Any) -> Union[int, float, Decimal]:
        """转换为数值类型"""
        if isinstance(value, bool):
            return 1 if value else 0
        if isinstance(value, (int, float, Decimal)):
            return value
        if isinstance(value, str):
            try:
                return Decimal(value)
            except:
                pass
            try:
                if '.' in value:
                    return float(value)
                return int(value)
            except ValueError:
                raise RuleEngineError(f"无法将字符串 '{value}' 转换为数值")
        raise RuleEngineError(f"无法将类型 {type(value)} 转换为数值")

    @staticmethod
    def to_string(value: Any) -> str:
        """转换为字符串"""
        if value is None:
            return ''
        if isinstance(value, (date, datetime)):
            return value.strftime('%Y-%m-%d')
        if isinstance(value, Decimal):
            return str(value.normalize())
        return str(value)

    @staticmethod
    def to_boolean(value: Any) -> bool:
        """转换为布尔值"""
        if isinstance(value, bool):
            return value
        if isinstance(value, (int, float, Decimal)):
            return value != 0
        if isinstance(value, str):
            return value.lower() not in ('', 'false', '0', 'none', 'null')
        if isinstance(value, (list, dict)):
            return len(value) > 0
        return bool(value)


class DataTypeDetector:
    """数据类型检测器"""

    DATE_PATTERNS = [
        r'^\d{4}-\d{2}-\d{2}$',
        r'^\d{4}/\d{2}/\d{2}$',
        r'^\d{2}-\d{2}-\d{4}$',
        r'^\d{2}/\d{2}/\d{4}$',
        r'^\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}$',
    ]

    @classmethod
    def detect(cls, value: Any) -> str:
        """检测数据类型"""
        if value is None:
            return DataType.NONE
        if isinstance(value, bool):
            return DataType.BOOLEAN
        if isinstance(value, (int, float, Decimal)):
            return DataType.NUMBER
        if isinstance(value, str):
            if cls.is_date_string(value):
                return DataType.DATE
            return DataType.STRING
        if isinstance(value, (list, tuple)):
            return DataType.LIST
        if isinstance(value, dict):
            return DataType.DICT
        if isinstance(value, date):
            return DataType.DATE
        return DataType.STRING

    @classmethod
    def is_date_string(cls, value: str) -> bool:
        """检查字符串是否为日期格式"""
        for pattern in cls.DATE_PATTERNS:
            if re.match(pattern, value):
                try:
                    datetime.strptime(value.replace('/', '-').split()[0], '%Y-%m-%d')
                    return True
                except:
                    continue
        return False

    @classmethod
    def is_number(cls, value: Any) -> bool:
        return cls.detect(value) == DataType.NUMBER

    @classmethod
    def is_string(cls, value: Any) -> bool:
        return cls.detect(value) == DataType.STRING

    @classmethod
    def is_date(cls, value: Any) -> bool:
        return cls.detect(value) == DataType.DATE

    @classmethod
    def is_boolean(cls, value: Any) -> bool:
        return cls.detect(value) == DataType.BOOLEAN

    @classmethod
    def is_list(cls, value: Any) -> bool:
        return cls.detect(value) == DataType.LIST


class DateUtils:
    """日期工具类"""

    @staticmethod
    def parse_date(value: Any) -> date:
        """解析日期"""
        if isinstance(value, date):
            return value if not isinstance(value, datetime) else value.date()
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, str):
            formats = ['%Y-%m-%d', '%Y/%m/%d', '%d-%m-%Y', '%d/%m/%Y',
                       '%Y-%m-%d %H:%M:%S', '%Y/%m/%d %H:%M:%S']
            for fmt in formats:
                try:
                    return datetime.strptime(value, fmt).date()
                except:
                    continue
            raise RuleEngineError(f"无法解析日期格式: {value}")
        raise RuleEngineError(f"无法将 {type(value)} 转换为日期")

    @staticmethod
    def format_date(date_obj: Union[date, datetime], format_str: str) -> str:
        if isinstance(date_obj, str):
            date_obj = DateUtils.parse_date(date_obj)
        return date_obj.strftime(format_str)

    @staticmethod
    def add_days(date_obj: Union[date, str], days: int) -> date:
        date_obj = DateUtils.parse_date(date_obj)
        return date_obj + timedelta(days=days)

    @staticmethod
    def sub_days(date_obj: Union[date, str], days: int) -> date:
        date_obj = DateUtils.parse_date(date_obj)
        return date_obj - timedelta(days=days)

    @staticmethod
    def add_months(date_obj: Union[date, str], months: int) -> date:
        date_obj = DateUtils.parse_date(date_obj)
        dt = datetime.combine(date_obj, datetime.min.time())
        result = dt + relativedelta(months=months)
        return result.date()

    @staticmethod
    def sub_months(date_obj: Union[date, str], months: int) -> date:
        return DateUtils.add_months(date_obj, -months)

    @staticmethod
    def add_years(date_obj: Union[date, str], years: int) -> date:
        date_obj = DateUtils.parse_date(date_obj)
        dt = datetime.combine(date_obj, datetime.min.time())
        result = dt + relativedelta(years=years)
        return result.date()

    @staticmethod
    def sub_years(date_obj: Union[date, str], years: int) -> date:
        return DateUtils.add_years(date_obj, -years)

    @staticmethod
    def today() -> date:
        return datetime.now().date()

    @staticmethod
    def now() -> datetime:
        return datetime.now()

    @staticmethod
    def days_between(date1: Union[date, str], date2: Union[date, str]) -> int:
        d1 = DateUtils.parse_date(date1)
        d2 = DateUtils.parse_date(date2)
        return (d2 - d1).days


class ExpressionEvaluator(ast.NodeVisitor):
    """表达式评估器"""

    BINARY_OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
    }

    COMPARISON_OPERATORS = {
        ast.Eq: operator.eq,
        ast.NotEq: operator.ne,
        ast.Lt: operator.lt,
        ast.LtE: operator.le,
        ast.Gt: operator.gt,
        ast.GtE: operator.ge,
    }

    def __init__(self, context: Dict[str, Any], functions: Dict[str, Any]):
        self.context = context
        self.functions = functions
        self.type_converter = TypeConverter()

    def evaluate(self, node: ast.AST) -> Any:
        return self.visit(node)

    def visit(self, node: ast.AST) -> Any:
        if isinstance(node, ast.Expression):
            return self.visit(node.body)
        elif isinstance(node, ast.BinOp):
            return self.visit_BinOp(node)
        elif isinstance(node, ast.BoolOp):
            return self.visit_BoolOp(node)
        elif isinstance(node, ast.Compare):
            return self.visit_Compare(node)
        elif isinstance(node, ast.UnaryOp):
            return self.visit_UnaryOp(node)
        elif isinstance(node, ast.Call):
            return self.visit_Call(node)
        elif isinstance(node, ast.Name):
            return self.visit_Name(node)
        elif isinstance(node, ast.Constant):
            return node.value
        elif isinstance(node, ast.Num):
            return node.n
        elif isinstance(node, ast.Str):
            return node.s
        elif isinstance(node, ast.List):
            return [self.visit(elt) for elt in node.elts]
        elif isinstance(node, ast.Tuple):
            return tuple(self.visit(elt) for elt in node.elts)
        elif isinstance(node, ast.Dict):
            return {self.visit(k): self.visit(v) for k, v in zip(node.keys, node.values)}
        elif isinstance(node, ast.Subscript):
            return self.visit_Subscript(node)
        elif isinstance(node, ast.Attribute):
            return self.visit_Attribute(node)
        else:
            raise RuleEngineError(f"不支持的表达式类型: {type(node).__name__}")

    def visit_BinOp(self, node: ast.BinOp) -> Any:
        left = self.visit(node.left)
        right = self.visit(node.right)
        op_type = type(node.op)

        if op_type not in self.BINARY_OPERATORS:
            raise RuleEngineError(f"不支持的操作符: {op_type.__name__}")

        op_func = self.BINARY_OPERATORS[op_type]

        left_type = DataTypeDetector.detect(left)
        right_type = DataTypeDetector.detect(right)

        # 字符串加法（拼接）
        if op_type == ast.Add and (left_type == DataType.STRING or right_type == DataType.STRING):
            return self.type_converter.to_string(left) + self.type_converter.to_string(right)

        # 数值计算
        if left_type == DataType.NUMBER and right_type == DataType.NUMBER:
            try:
                left_dec = self.type_converter.to_decimal(left)
                right_dec = self.type_converter.to_decimal(right)
                result = op_func(left_dec, right_dec)
                if isinstance(result, Decimal) and result == result.to_integral_value():
                    return int(result)
                return result
            except:
                return op_func(self.type_converter.to_number(left), self.type_converter.to_number(right))

        # 日期计算
        if left_type == DataType.DATE:
            if right_type == DataType.NUMBER and op_type in (ast.Add, ast.Sub):
                days = self.type_converter.to_number(right)
                if op_type == ast.Sub:
                    days = -days
                return DateUtils.add_days(left, int(days))

        return op_func(left, right)

    def visit_BoolOp(self, node: ast.BoolOp) -> bool:
        values = [self.type_converter.to_boolean(self.visit(v)) for v in node.values]
        if isinstance(node.op, ast.And):
            return all(values)
        else:  # Or
            return any(values)

    def visit_Compare(self, node: ast.Compare) -> bool:
        left = self.visit(node.left)
        result = True

        for op, comparator in zip(node.ops, node.comparators):
            right = self.visit(comparator)

            if isinstance(op, ast.In):
                result = left in right
            elif isinstance(op, ast.NotIn):
                result = left not in right
            elif isinstance(op, ast.Is):
                result = left is right
            elif isinstance(op, ast.IsNot):
                result = left is not right
            elif type(op) in self.COMPARISON_OPERATORS:
                op_func = self.COMPARISON_OPERATORS[type(op)]

                left_type = DataTypeDetector.detect(left)
                right_type = DataTypeDetector.detect(right)

                if left_type == DataType.NUMBER and right_type == DataType.NUMBER:
                    left = self.type_converter.to_number(left)
                    right = self.type_converter.to_number(right)
                elif left_type == DataType.DATE and right_type == DataType.DATE:
                    left = DateUtils.parse_date(left)
                    right = DateUtils.parse_date(right)

                result = op_func(left, right)
            else:
                raise RuleEngineError(f"不支持的比较操作符: {type(op).__name__}")

            if not result:
                return False
            left = right

        return True

    def visit_UnaryOp(self, node: ast.UnaryOp) -> Any:
        operand = self.visit(node.operand)

        if isinstance(node.op, ast.UAdd):
            return +operand
        elif isinstance(node.op, ast.USub):
            return -operand
        elif isinstance(node.op, ast.Not):
            return not self.type_converter.to_boolean(operand)
        elif isinstance(node.op, ast.Invert):
            return ~int(operand)
        else:
            raise RuleEngineError(f"不支持的一元操作符: {type(node.op).__name__}")

    def visit_Call(self, node: ast.Call) -> Any:
        func_name = self.visit(node.func)
        args = [self.visit(arg) for arg in node.args]
        kwargs = {kw.arg: self.visit(kw.value) for kw in node.keywords}

        if func_name in self.functions:
            return self.functions[func_name](*args, **kwargs)
        else:
            raise RuleEngineError(f"未定义的函数: {func_name}")

    def visit_Name(self, node: ast.Name) -> Any:
        name = node.id
        if name in self.context:
            return self.context[name]
        if name in self.functions:
            return name
        raise RuleEngineError(f"未定义的变量: {name}")

    def visit_Subscript(self, node: ast.Subscript) -> Any:
        value = self.visit(node.value)
        slice_val = self.visit(node.slice) if hasattr(node.slice, 'value') else self.visit(node.slice)
        return value[slice_val]

    def visit_Attribute(self, node: ast.Attribute) -> Any:
        value = self.visit(node.value)
        return getattr(value, node.attr)


class RuleEngine:
    """规则引擎主类"""

    def __init__(self):
        self.functions = self._init_functions()
        self.type_detector = DataTypeDetector()
        self.type_converter = TypeConverter()

    def _init_functions(self) -> Dict[str, Any]:
        """初始化内置函数"""
        return {
            # 类型检测
            'is_number': DataTypeDetector.is_number,
            'is_string': DataTypeDetector.is_string,
            'is_date': DataTypeDetector.is_date,
            'is_boolean': DataTypeDetector.is_boolean,
            'is_list': DataTypeDetector.is_list,
            'get_type': DataTypeDetector.detect,

            # 类型转换
            'to_number': TypeConverter.to_number,
            'to_string': TypeConverter.to_string,
            'to_boolean': TypeConverter.to_boolean,
            'to_decimal': TypeConverter.to_decimal,

            # 日期函数
            'date_add': DateUtils.add_days,
            'date_sub': DateUtils.sub_days,
            'date_add_months': DateUtils.add_months,
            'date_sub_months': DateUtils.sub_months,
            'date_add_years': DateUtils.add_years,
            'date_sub_years': DateUtils.sub_years,
            'date_format': DateUtils.format_date,
            'today': DateUtils.today,
            'now': DateUtils.now,
            'days_between': DateUtils.days_between,

            # 数学函数
            'abs': abs,
            'round': round,
            'max': max,
            'min': min,
            'sum': sum,
            'len': len,

            # 字符串函数
            'upper': str.upper,
            'lower': str.lower,
            'strip': str.strip,
            'split': str.split,
            'join': str.join,
            'replace': str.replace,
            'contains': lambda s, sub: sub in s,
            'startswith': str.startswith,
            'endswith': str.endswith,

            # 列表函数
            'append': lambda lst, item: lst + [item],
            'extend': lambda lst1, lst2: lst1 + lst2,
        }

    def evaluate(self, expression: str, context: Dict[str, Any] = None) -> Any:
        """评估单个表达式"""
        if context is None:
            context = {}

        try:
            tree = ast.parse(expression, mode='eval')
            evaluator = ExpressionEvaluator(context, self.functions)
            return evaluator.evaluate(tree)
        except Exception as e:
            raise RuleEngineError(f"表达式执行错误: {str(e)}")

    def process_json(self, json_input: Union[str, Dict], rules: Dict[str, str]) -> Dict[str, Any]:
        """处理JSON输入并应用规则"""
        try:
            # 解析JSON输入
            if isinstance(json_input, str):
                data = json.loads(json_input)
            else:
                data = json_input

            # 应用规则
            result = {}
            for key, rule in rules.items():
                try:
                    result[key] = self.evaluate(rule, data)
                except Exception as e:
                    result[key] = f"Error: {str(e)}"

            return result
        except Exception as e:
            return {"error": f"JSON处理错误: {str(e)}"}


# 示例用法
if __name__ == "__main__":
    engine = RuleEngine()

    # 测试JSON输入
    test_json = {
        "order_date": "2026-04-09",
        "delivery_days": 3,
        "discount": 0.1,
        "price": 100.50,
        "quantity": 5,
        "product_name": "Apple",
        "supplement": " Pro",
        "categories": ["fruit", "electronics", "food"],
        "in_stock": True,
        "max_value": 100
    }

    # 测试规则
    test_rules = {
        # 数值计算
        "total_price": "price * quantity * (1 - discount)",
        "discounted_price": "round(price * (1 - discount), 2)",

        # 字符串操作
        "product_full_name": "product_name + supplement",
        "upper_name": "upper(product_full_name)",

        # 日期操作
        "delivery_date": "date_add(order_date, delivery_days)",
        "formatted_delivery": "date_format(delivery_date, '%Y年%m月%d日')",
        "next_month": "date_add_months(order_date, 1)",
        "next_year": "date_add_years(order_date, 1)",
        "today_date": "today()",

        # 逻辑计算
        "is_expensive": "price > 50 and in_stock",
        "can_deliver": "delivery_days <= 5 or in_stock",

        # in 计算
        "is_fruit": "'fruit' in categories",
        "has_electronics": "'electronics' in categories",

        # 小括号
        "complex_calc": "(price + 10) * quantity - (discount * 100)",

        # 函数调用
        "abs_value": "abs(-10)",
        "max_price": "max(price, max_value)",
        "category_count": "len(categories)",

        # 类型检测
        "price_type": "get_type(price)",
        "is_number_check": "is_number(price)",
        "is_date_check": "is_date(order_date)",

        # 智能类型转换
        "string_sum": "'100' + '200'",  # 字符串拼接
        "number_sum": "to_number('100') + to_number('200')<=400",  # 数值计算
    }

    # 处理并输出结果
    result = engine.process_json(test_json, test_rules)
    print("=" * 60)
    print("规则引擎测试结果")
    print("=" * 60)
    print("\n输入数据:")
    print(json.dumps(test_json, indent=2, ensure_ascii=False))
    print("\n规则:")
    print(json.dumps(test_rules, indent=2, ensure_ascii=False))
    print("\n执行结果:")
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
    print("=" * 60)
