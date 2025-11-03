from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import ast
import operator
import asyncio

app = FastAPI(title="Асинхронный калькулятор на FastAPI")

# Хранилище текущего выражения
current_expression = ""


# Модель для операций (a op b)
class Operation(BaseModel):
    a: float
    b: float
    op: str


# Асинхронный sleep для демонстрации асинхронности
async def async_delay():
    await asyncio.sleep(0.1)


# Безопасная таблица операторов
ops = {
    '+': operator.add,
    '-': operator.sub,
    '*': operator.mul,
    '/': operator.truediv
}


# --- 1. Простые методы арифметических операций ---
@app.get("/add")
async def add(a: float, b: float):
    await async_delay()
    return {"operation": f"{a} + {b}", "result": a + b}


@app.get("/subtract")
async def subtract(a: float, b: float):
    await async_delay()
    return {"operation": f"{a} - {b}", "result": a - b}


@app.get("/multiply")
async def multiply(a: float, b: float):
    await async_delay()
    return {"operation": f"{a} * {b}", "result": a * b}


@app.get("/divide")
async def divide(a: float, b: float):
    await async_delay()
    if b == 0:
        raise HTTPException(status_code=400, detail="Деление на ноль недопустимо.")
    return {"operation": f"{a} / {b}", "result": a / b}


# --- 2. Метод добавления сложного выражения ---
@app.post("/expression")
async def create_expression(expr: str):
    """
    Сохраняет выражение, например: (a+b)*c+(d-e)/(f-g)
    """
    global current_expression
    await async_delay()
    current_expression = expr
    return {"message": "Выражение сохранено", "expression": current_expression}


# --- 3. Метод просмотра текущего выражения ---
@app.get("/expression")
async def get_expression():
    await async_delay()
    if not current_expression:
        return {"message": "Выражение не задано."}
    return {"current_expression": current_expression}


# --- 4. Метод вычисления выражения ---
@app.get("/calculate")
async def calculate():
    """
    Безопасно вычисляет текущее выражение.
    """
    await async_delay()
    if not current_expression:
        raise HTTPException(status_code=400, detail="Сначала задайте выражение.")
    try:
        # Используем безопасный парсер AST для разбора выражения
        result = await safe_eval(current_expression)
        return {"expression": current_expression, "result": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Ошибка вычисления: {e}")


# --- Безопасная функция вычисления выражений ---
async def safe_eval(expr: str):
    """
    Парсит выражение и безопасно вычисляет его, не используя eval().
    """
    await async_delay()
    node = ast.parse(expr, mode='eval')

    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        elif isinstance(node, ast.Num):  # число
            return node.n
        elif isinstance(node, ast.BinOp):  # бинарная операция
            left = _eval(node.left)
            right = _eval(node.right)
            op_type = type(node.op)
            if op_type == ast.Add:
                return operator.add(left, right)
            elif op_type == ast.Sub:
                return operator.sub(left, right)
            elif op_type == ast.Mult:
                return operator.mul(left, right)
            elif op_type == ast.Div:
                return operator.truediv(left, right)
            else:
                raise ValueError("Недопустимая операция")
        elif isinstance(node, ast.UnaryOp):  # унарные операции
            operand = _eval(node.operand)
            if isinstance(node.op, ast.UAdd):
                return +operand
            elif isinstance(node.op, ast.USub):
                return -operand
        else:
            raise ValueError("Недопустимое выражение")

    return _eval(node.body)
