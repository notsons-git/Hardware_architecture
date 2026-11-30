# -*- coding: utf-8 -*-
"""Генератор таблиц истинности в Excel.

Требования:
    Windows + установленный Microsoft Excel
    py -m pip install pywin32

Поддерживаемые операции:
    NOT / НЕ / ¬
    AND / И / ∧
    OR / ИЛИ / ∨
    -> / → / =>  (импликация)

Пример запуска:
    py truth_table_generator.py
"""

from __future__ import annotations

import itertools
import re
import sys
from pathlib import Path


DEFAULT_VARIABLES = ["X", "Y", "Z"]
DEFAULT_EXPRESSIONS = [
    ("¬X", "NOT X"),
    ("Y ∨ Z", "Y OR Z"),
    ("¬X → Y", "NOT X -> Y"),
    ("(¬X → Y) ∨ Z", "(NOT X -> Y) OR Z"),
    ("¬X → (Y ∨ Z)", "NOT X -> (Y OR Z)"),
    (
        "¬X → (Y ∨ Z) ∨ ((¬X → Y) ∨ Z)",
        "(NOT X -> (Y OR Z)) OR ((NOT X -> Y) OR Z)",
    ),
]

TOKEN_RE = re.compile(r"->|=>|→|[()]|[¬∧∨]|[A-Za-z_][A-Za-z0-9_]*")


class ExpressionError(ValueError):
    """Ошибка в логическом выражении."""


def tokenize(expression: str) -> list[str]:
    tokens: list[str] = []
    position = 0

    for match in TOKEN_RE.finditer(expression):
        if expression[position:match.start()].strip():
            bad = expression[position:match.start()].strip()
            raise ExpressionError(f"Не удалось распознать фрагмент: {bad!r}")
        tokens.append(match.group(0))
        position = match.end()

    if expression[position:].strip():
        raise ExpressionError(f"Не удалось распознать фрагмент: {expression[position:].strip()!r}")

    if not tokens:
        raise ExpressionError("Пустое выражение")
    return tokens


class Parser:
    def __init__(self, expression: str, variables: list[str]):
        self.tokens = tokenize(expression)
        self.index = 0
        self.variables = {name.upper() for name in variables}

    def current(self) -> str | None:
        return self.tokens[self.index] if self.index < len(self.tokens) else None

    def take(self) -> str:
        token = self.current()
        if token is None:
            raise ExpressionError("Неожиданный конец выражения")
        self.index += 1
        return token

    @staticmethod
    def keyword(token: str | None) -> str | None:
        if token is None:
            return None
        normalized = token.upper()
        aliases = {
            "NOT": "NOT", "НЕ": "NOT", "¬": "NOT",
            "AND": "AND", "И": "AND", "∧": "AND",
            "OR": "OR", "ИЛИ": "OR", "∨": "OR",
            "->": "IMPLIES", "→": "IMPLIES", "=>": "IMPLIES",
        }
        return aliases.get(normalized)

    def parse(self):
        node = self.parse_implication()
        if self.current() is not None:
            raise ExpressionError(f"Лишний элемент: {self.current()}")
        return node

    # Импликация имеет самый низкий приоритет и читается справа налево.
    def parse_implication(self):
        left = self.parse_or()
        if self.keyword(self.current()) == "IMPLIES":
            self.take()
            right = self.parse_implication()
            return ("implies", left, right)
        return left

    def parse_or(self):
        node = self.parse_and()
        while self.keyword(self.current()) == "OR":
            self.take()
            node = ("or", node, self.parse_and())
        return node

    def parse_and(self):
        node = self.parse_unary()
        while self.keyword(self.current()) == "AND":
            self.take()
            node = ("and", node, self.parse_unary())
        return node

    def parse_unary(self):
        token = self.current()
        operation = self.keyword(token)

        if operation == "NOT":
            self.take()
            return ("not", self.parse_unary())

        if token == "(":
            self.take()
            node = self.parse_implication()
            if self.current() != ")":
                raise ExpressionError("Не хватает закрывающей скобки ')'")
            self.take()
            return node

        if token is None:
            raise ExpressionError("Ожидалась переменная или скобка")

        if operation in {"AND", "OR", "IMPLIES"} or token == ")":
            raise ExpressionError(f"Неожиданный оператор: {token}")

        name = self.take().upper()
        if name not in self.variables:
            raise ExpressionError(
                f"Переменная {name!r} не указана в списке переменных"
            )
        return ("var", name)


def to_excel_formula(node, cell_by_variable: dict[str, str]) -> str:
    kind = node[0]
    if kind == "var":
        return cell_by_variable[node[1]]
    if kind == "not":
        return f"NOT({to_excel_formula(node[1], cell_by_variable)})"
    if kind == "and":
        left = to_excel_formula(node[1], cell_by_variable)
        right = to_excel_formula(node[2], cell_by_variable)
        return f"AND({left},{right})"
    if kind == "or":
        left = to_excel_formula(node[1], cell_by_variable)
        right = to_excel_formula(node[2], cell_by_variable)
        return f"OR({left},{right})"
    if kind == "implies":
        left = to_excel_formula(node[1], cell_by_variable)
        right = to_excel_formula(node[2], cell_by_variable)
        return f"OR(NOT({left}),{right})"
    raise ExpressionError("Неизвестная операция в выражении")


def excel_rgb(hex_color: str) -> int:
    color = hex_color.lstrip("#")
    red = int(color[0:2], 16)
    green = int(color[2:4], 16)
    blue = int(color[4:6], 16)
    return red + (green << 8) + (blue << 16)


def read_configuration():
    print("\nГЕНЕРАТОР ТАБЛИЦ ИСТИННОСТИ")
    print("Оставь поле пустым, чтобы использовать пример с фотографии.\n")

    raw_variables = input("Переменные через запятую [X, Y, Z]: ").strip()
    variables = (
        [item.strip().upper() for item in raw_variables.split(",") if item.strip()]
        if raw_variables else DEFAULT_VARIABLES[:]
    )

    if not variables:
        raise ExpressionError("Нужно указать хотя бы одну переменную")
    if len(variables) > 8:
        raise ExpressionError("Для удобства таблиц поддерживается не более 8 переменных")
    if len(set(variables)) != len(variables):
        raise ExpressionError("Названия переменных не должны повторяться")
    if any(not re.fullmatch(r"[A-Z_][A-Z0-9_]*", name) for name in variables):
        raise ExpressionError("Названия переменных должны состоять из латинских букв, цифр и '_'")

    print("\nВведи выражения по одному на строке в формате: название: выражение")
    print("Например: ¬X: NOT X")
    print("Операции: NOT, AND, OR, ->. Для завершения нажми Enter на пустой строке.")
    print("Чтобы сразу получить таблицу с фотографии, просто нажми Enter.\n")

    expressions: list[tuple[str, str]] = []
    while True:
        line = input("Выражение: ").strip()
        if not line:
            break
        if ":" in line:
            label, expression = line.split(":", 1)
            label, expression = label.strip(), expression.strip()
        else:
            label = line
            expression = line
        if not label or not expression:
            raise ExpressionError("В строке должны быть и название, и выражение")
        expressions.append((label, expression))

    if not expressions:
        expressions = DEFAULT_EXPRESSIONS[:]

    parsed = []
    for label, expression in expressions:
        tree = Parser(expression, variables).parse()
        parsed.append((label, expression, tree))

    return variables, parsed


def create_excel(variables, expressions, output_path: Path):
    try:
        import win32com.client
    except ImportError as exc:
        raise RuntimeError(
            "Не найдена библиотека pywin32. Установи её командой:\n"
            "py -m pip install pywin32"
        ) from exc

    excel = None
    workbook = None
    try:
        excel = win32com.client.DispatchEx("Excel.Application")
        excel.Visible = False
        excel.DisplayAlerts = False
        excel.ScreenUpdating = False

        workbook = excel.Workbooks.Add()
        sheet = workbook.Worksheets(1)
        sheet.Name = "Таблица истинности"

        variable_count = len(variables)
        expression_count = len(expressions)
        total_columns = variable_count + expression_count
        first_data_row = 4
        combinations = list(itertools.product((0, 1), repeat=variable_count))
        last_data_row = first_data_row + len(combinations) - 1

        # Заголовок и строка с итоговым выражением.
        title_range = sheet.Range(sheet.Cells(1, 1), sheet.Cells(1, total_columns))
        title_range.Merge()
        title_range.Value = "ТАБЛИЦА ИСТИННОСТИ"
        title_range.Interior.Color = excel_rgb("#17324D")
        title_range.Font.Name = "Calibri"
        title_range.Font.Size = 18
        title_range.Font.Bold = True
        title_range.Font.Color = excel_rgb("#FFFFFF")
        title_range.HorizontalAlignment = -4108
        title_range.VerticalAlignment = -4108
        sheet.Rows(1).RowHeight = 32

        subtitle_range = sheet.Range(sheet.Cells(2, 1), sheet.Cells(2, total_columns))
        subtitle_range.Merge()
        subtitle_range.Value = "Итоговое выражение: " + expressions[-1][1]
        subtitle_range.Interior.Color = excel_rgb("#EAF0F6")
        subtitle_range.Font.Name = "Calibri"
        subtitle_range.Font.Size = 11
        subtitle_range.Font.Italic = True
        subtitle_range.Font.Color = excel_rgb("#34495E")
        subtitle_range.HorizontalAlignment = -4108
        subtitle_range.VerticalAlignment = -4108
        subtitle_range.WrapText = True
        sheet.Rows(2).RowHeight = 30

        # Заголовки столбцов.
        headers = variables + [label for label, _expression, _tree in expressions]
        for column, header in enumerate(headers, start=1):
            cell = sheet.Cells(3, column)
            cell.Value = header
            cell.Font.Name = "Calibri"
            cell.Font.Size = 11
            cell.Font.Bold = True
            cell.HorizontalAlignment = -4108
            cell.VerticalAlignment = -4108
            cell.WrapText = True

        # Цвета, близкие к образцу на фотографии.
        palette = [
            ("#DCE6F1", "#1F2937"),  # входные переменные
            ("#FCE4D6", "#A64B2A"),  # отрицание
            ("#E2F0D9", "#387044"),  # дизъюнкция
            ("#FFF2CC", "#9C8A32"),  # импликация
            ("#DDEBF7", "#2186B5"),  # промежуточное выражение
            ("#F4CCCC", "#B22222"),  # промежуточное выражение
            ("#E4DFEC", "#8064A2),  # итог
        ]

        for column in range(1, total_columns + 1):
            if column <= variable_count:
                fill, font_color = palette[0]
                sheet.Columns(column).ColumnWidth = 9
            else:
                expression_index = column - variable_count - 1
                fill, font_color = palette[min(expression_index + 1, len(palette) - 1)]
                label_len = len(headers[column - 1])
                sheet.Columns(column).ColumnWidth = min(max(label_len * 1.35, 14), 30)
            header_cell = sheet.Cells(3, column)
            header_cell.Interior.Color = excel_rgb(fill)
            header_cell.Font.Color = excel_rgb(font_color)

        sheet.Rows(3).RowHeight = 42

        # Все комбинации переменных: 000, 001, 010 и так далее.
        input_data = tuple(tuple(row) for row in combinations)
        input_range = sheet.Range(
            sheet.Cells(first_data_row, 1),
            sheet.Cells(last_data_row, variable_count),
        )
        input_range.Value = input_data
        input_range.HorizontalAlignment = -4108
        input_range.VerticalAlignment = -4108
        input_range.Font.Name = "Calibri"
        input_range.Font.Size = 12

        # Формулы Excel для каждого логического выражения.
        for row_index in range(first_data_row, last_data_row + 1):
            cell_by_variable = {
                name: sheet.Cells(row_index, index + 1).Address(False, False)
                for index, name in enumerate(variables)
            }
            for expression_index, (_label, _expression, tree) in enumerate(expressions):
                target_column = variable_count + expression_index + 1
                logical_formula = to_excel_formula(tree, cell_by_variable)
                cell = sheet.Cells(row_index, target_column)
                cell.Formula = f'=IF({logical_formula},"ИСТИНА","ЛОЖЬ")'
                cell.HorizontalAlignment = -4108
                cell.VerticalAlignment = -4108
                cell.Font.Name = "Calibri"
                cell.Font.Size = 12
                cell.Font.Bold = True
                _, font_color = palette[min(expression_index + 1, len(palette) - 1)]
                cell.Font.Color = excel_rgb(font_color)

        # Оформление строк и границ.
        body = sheet.Range(sheet.Cells(4, 1), sheet.Cells(last_data_row, total_columns))
        body.RowHeight = 25
        body.Borders.LineStyle = 1
        body.Borders.Weight = 2
        body.Borders.Color = excel_rgb("#D7DEE7")

        header_area = sheet.Range(sheet.Cells(3, 1), sheet.Cells(last_data_row, total_columns))
        header_area.Borders.LineStyle = 1
        header_area.Borders.Weight = 2
        header_area.Borders.Color = excel_rgb("#D7DEE7")

        # Закрепляем заголовки, чтобы они оставались видны при прокрутке.
        sheet.Activate()
        sheet.Cells(4, 1).Select()
        excel.ActiveWindow.SplitRow = 3
        excel.ActiveWindow.FreezePanes = True

        output_path.parent.mkdir(parents=True, exist_ok=True)
        workbook.SaveAs(str(output_path), FileFormat=51)  # .xlsx
        workbook.Close(SaveChanges=True)
        workbook = None
        return output_path

    finally:
        if workbook is not None:
            workbook.Close(SaveChanges=False)
        if excel is not None:
            excel.Quit()


def main():
    try:
        variables, expressions = read_configuration()
        default_name = "Таблица_истинности.xlsx"
        requested_name = input(f"\nИмя файла [{default_name}]: ").strip() or default_name
        if not requested_name.lower().endswith(".xlsx"):
            requested_name += ".xlsx"
        output_path = Path(__file__).resolve().parent / requested_name

        result = create_excel(variables, expressions, output_path)
        print(f"\nГотово! Excel-файл сохранён здесь:\n{result}")
    except Exception as error:
        print(f"\nОшибка: {error}")
        raise SystemExit(1)
    finally:
        try:
            input("\nНажми Enter, чтобы закрыть окно...")
        except EOFError:
            pass


if __name__ == "__main__":
    main()
