import math
import re
import tkinter as tk
from tkinter import font


class ScientificCalculator:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("공학용 계산기")
        self.root.geometry("420x620")
        self.root.minsize(360, 540)
        self.root.configure(bg="#202020")

        # 수식 및 상태 변수
        self.expr: str = ""
        self.just_evaluated: bool = False
        self.angle_mode: str = "DEG"  # "DEG" 또는 "RAD"

        self._setup_styles()
        self._build_ui()
        self._bind_keyboard()

    def _setup_styles(self) -> None:
        self.mode_font = font.Font(family="맑은 고딕", size=10, weight="bold")
        self.expr_font = font.Font(family="맑은 고딕", size=12)
        self.display_font = font.Font(family="맑은 고딕", size=24, weight="bold")
        self.btn_font = font.Font(family="맑은 고딕", size=11, weight="bold")

        self.bg_main = "#202020"
        self.bg_sci = "#272727"
        self.bg_func = "#2F2F2F"
        self.bg_op = "#343434"
        self.bg_num = "#3E3E3E"
        self.bg_eq = "#4CC2FF"
        self.fg_light = "#FFFFFF"
        self.fg_muted = "#B0B0B0"
        self.fg_eq = "#000000"

    def _build_ui(self) -> None:
        # 상단 모드 표시 바 (DEG/RAD 토글)
        top_bar = tk.Frame(self.root, bg=self.bg_main, padx=14, pady=6)
        top_bar.pack(fill=tk.X)

        self.mode_btn = tk.Button(
            top_bar,
            text=f"단위: {self.angle_mode}",
            font=self.mode_font,
            bg=self.bg_func,
            fg=self.bg_eq,
            activebackground="#3A3A3A",
            activeforeground=self.bg_eq,
            relief=tk.FLAT,
            bd=0,
            padx=10,
            pady=3,
            cursor="hand2",
            command=self._toggle_angle_mode,
        )
        self.mode_btn.pack(side=tk.LEFT)

        # 디스플레이 영역
        display_frame = tk.Frame(self.root, bg=self.bg_main, padx=14, pady=8)
        display_frame.pack(fill=tk.X)

        self.expr_label = tk.Label(
            display_frame,
            text="",
            anchor="e",
            bg=self.bg_main,
            fg=self.fg_muted,
            font=self.expr_font,
            wraplength=380,
            justify="right",
        )
        self.expr_label.pack(fill=tk.X)

        self.display_label = tk.Label(
            display_frame,
            text="0",
            anchor="e",
            bg=self.bg_main,
            fg=self.fg_light,
            font=self.display_font,
        )
        self.display_label.pack(fill=tk.X, pady=(4, 0))

        # 버튼 그리드 영역 (5열 구조)
        grid_frame = tk.Frame(self.root, bg=self.bg_main, padx=6, pady=6)
        grid_frame.pack(fill=tk.BOTH, expand=True)

        buttons = [
            [("sin", "sci"), ("cos", "sci"), ("tan", "sci"), ("log", "sci"), ("ln", "sci")],
            [("(", "func"), (")", "func"), ("xʸ", "func"), ("10ˣ", "sci"), ("eˣ", "sci")],
            [("π", "sci"), ("e", "sci"), ("√x", "func"), ("x²", "func"), ("1/x", "func")],
            [("C", "func"), ("⌫", "func"), ("%", "func"), ("÷", "op"), ("×", "op")],
            [("7", "num"), ("8", "num"), ("9", "num"), ("-", "op"), ("±", "func")],
            [("4", "num"), ("5", "num"), ("6", "num"), ("+", "op"), ("=", "eq")],
            [("1", "num"), ("2", "num"), ("3", "num"), ("0", "num"), (".", "num")],
        ]

        # '=' 버튼은 5행(row=5)에서 세로로 2칸(rowspan=2) 차지하도록 배치
        buttons = [
            [("sin", "sci"), ("cos", "sci"), ("tan", "sci"), ("log", "sci"), ("ln", "sci")],
            [("(", "func"), (")", "func"), ("xʸ", "func"), ("10ˣ", "sci"), ("eˣ", "sci")],
            [("π", "sci"), ("e", "sci"), ("√x", "func"), ("x²", "func"), ("1/x", "func")],
            [("C", "func"), ("⌫", "func"), ("%", "func"), ("÷", "op"), ("×", "op")],
            [("7", "num"), ("8", "num"), ("9", "num"), ("-", "op"), ("=", "eq_tall")],
            [("4", "num"), ("5", "num"), ("6", "num"), ("+", "op"), None],
            [("1", "num"), ("2", "num"), ("3", "num"), ("0", "num"), (".", "num")],
        ]

        for r_idx, row in enumerate(buttons):
            grid_frame.rowconfigure(r_idx, weight=1)
            for c_idx, item in enumerate(row):
                grid_frame.columnconfigure(c_idx, weight=1)
                if item is None:
                    continue
                label, kind = item
                bg, fg, hover = self._colors_for_kind(kind)
                rowspan = 2 if kind == "eq_tall" else 1

                btn = tk.Button(
                    grid_frame,
                    text=label,
                    font=self.btn_font,
                    bg=bg,
                    fg=fg,
                    activebackground=hover,
                    activeforeground=fg,
                    relief=tk.FLAT,
                    bd=0,
                    cursor="hand2",
                    command=lambda t=label: self.on_button_click(t),
                )
                btn.grid(
                    row=r_idx,
                    column=c_idx,
                    rowspan=rowspan,
                    sticky="nsew",
                    padx=2,
                    pady=2,
                )

    def _colors_for_kind(self, kind: str) -> tuple[str, str, str]:
        if kind == "num":
            return self.bg_num, self.fg_light, "#4D4D4D"
        if kind == "eq_tall":
            return self.bg_eq, self.fg_eq, "#6CD0FF"
        if kind == "op":
            return self.bg_op, self.fg_light, "#444444"
        if kind == "sci":
            return self.bg_sci, self.fg_light, "#373737"
        return self.bg_func, self.fg_light, "#3E3E3E"

    def _toggle_angle_mode(self) -> None:
        self.angle_mode = "RAD" if self.angle_mode == "DEG" else "DEG"
        self.mode_btn.config(text=f"단위: {self.angle_mode}")

    def _bind_keyboard(self) -> None:
        self.root.bind("<Key>", self._handle_key)

    def _handle_key(self, event: tk.Event) -> None:
        key = event.keysym
        char = event.char

        if char in "0123456789+-().%":
            self.on_button_click(char)
        elif char in ("*", "x", "X"):
            self.on_button_click("×")
        elif char == "/":
            self.on_button_click("÷")
        elif char == "^":
            self.on_button_click("xʸ")
        elif key in ("Return", "KP_Enter") or char == "=":
            self.on_button_click("=")
        elif key == "BackSpace":
            self.on_button_click("⌫")
        elif key == "Escape":
            self.on_button_click("C")

    def on_button_click(self, label: str) -> None:
        if self.expr == "오류" and label != "C":
            return

        if label == "C":
            self.expr = ""
            self.just_evaluated = False
            self.expr_label.config(text="")
            self.display_label.config(text="0")
            return

        if label == "⌫":
            if self.just_evaluated:
                self.expr = ""
                self.just_evaluated = False
            else:
                self.expr = self.expr[:-1]
            self._refresh_display()
            return

        if label == "=":
            self._evaluate_expression()
            return

        # 평가 직후 숫자/함수/상수/여는괄호를 누르면 새 수식 시작
        if self.just_evaluated:
            if label in ("+", "-", "×", "÷", "xʸ", "%"):
                self.just_evaluated = False
            else:
                self.expr = ""
                self.expr_label.config(text="")
                self.just_evaluated = False

        if label in ("sin", "cos", "tan", "log", "ln"):
            self._append_with_implicit_mul(f"{label}(")
        elif label == "√x":
            self._append_with_implicit_mul("√(")
        elif label == "x²":
            self.expr += "^2"
        elif label == "xʸ":
            self.expr += "^"
        elif label == "10ˣ":
            self._append_with_implicit_mul("10^(")
        elif label == "eˣ":
            self._append_with_implicit_mul("exp(")
        elif label == "1/x":
            self._append_with_implicit_mul("1/(")
        elif label == "π":
            self._append_with_implicit_mul("π")
        elif label == "e":
            self._append_with_implicit_mul("e")
        elif label == "(":
            self._append_with_implicit_mul("(")
        elif label == "±":
            self._toggle_sign_at_end()
        else:
            self.expr += label

        self._refresh_display()

    def _append_with_implicit_mul(self, token: str) -> None:
        # 이전 문자가 숫자, ')', 'π', 'e'이면 암묵적 곱셈('×') 삽입 (예: 2π -> 2×π, (1+2)(3+4))
        if self.expr and self.expr[-1] in "0123456789)πe":
            self.expr += "×"
        self.expr += token

    def _toggle_sign_at_end(self) -> None:
        # 수식 끝부분의 숫자 토큰 부호 반전
        match = re.search(r"(\d+(?:\.\d+)?)$", self.expr)
        if not match:
            self.expr += "-"
            return
        start, end = match.span()
        if start > 0 and self.expr[start - 1] == "-":
            # 앞이 연산자이거나 시작인 경우 음수 기호 제거
            if start == 1 or self.expr[start - 2] in "+-×÷^(":
                self.expr = self.expr[: start - 1] + self.expr[start:]
                return
        self.expr = self.expr[:start] + f"(-{match.group(1)})"

    def _refresh_display(self) -> None:
        self.display_label.config(text=self.expr if self.expr else "0")

    def _evaluate_expression(self) -> None:
        if not self.expr.strip():
            return

        raw_expr = self.expr
        # 닫히지 않은 여는 괄호 자동 보완
        open_parens = raw_expr.count("(") - raw_expr.count(")")
        balanced_expr = raw_expr + (")" * max(0, open_parens))

        try:
            result = self._safe_eval(balanced_expr)
            formatted = self._format_number(result)
            self.expr_label.config(text=f"{balanced_expr} =")
            self.display_label.config(text=formatted)
            self.expr = formatted
            self.just_evaluated = True
        except ZeroDivisionError:
            self._show_error("0으로 나눌 수 없습니다")
        except (ValueError, SyntaxError, OverflowError, TypeError):
            self._show_error("수식 오류")

    def _show_error(self, message: str) -> None:
        self.expr_label.config(text=message)
        self.display_label.config(text="오류")
        self.expr = "오류"
        self.just_evaluated = True

    def _trig_angle(self, x: float) -> float:
        return math.radians(x) if self.angle_mode == "DEG" else x

    def _sin(self, x: float) -> float:
        rad = self._trig_angle(x)
        # DEG 모드에서 180, 360 등 정확한 각도의 부동소수점 오차 완화
        if self.angle_mode == "DEG" and x % 180 == 0:
            return 0.0
        return math.sin(rad)

    def _cos(self, x: float) -> float:
        rad = self._trig_angle(x)
        if self.angle_mode == "DEG" and (x - 90) % 180 == 0:
            return 0.0
        return math.cos(rad)

    def _tan(self, x: float) -> float:
        if self.angle_mode == "DEG" and (x - 90) % 180 == 0:
            raise ValueError("정의되지 않은 탄젠트 값")
        rad = self._trig_angle(x)
        if self.angle_mode == "DEG" and x % 180 == 0:
            return 0.0
        return math.tan(rad)

    def _log10(self, x: float) -> float:
        if x <= 0:
            raise ValueError("양수만 입력 가능")
        return math.log10(x)

    def _ln(self, x: float) -> float:
        if x <= 0:
            raise ValueError("양수만 입력 가능")
        return math.log(x)

    def _sqrt(self, x: float) -> float:
        if x < 0:
            raise ValueError("음수의 제곱근 불가")
        return math.sqrt(x)

    def _safe_eval(self, text: str) -> float:
        # 화면 표기 기호를 Python 수식 문법으로 변환
        py_expr = text
        py_expr = py_expr.replace("×", "*").replace("÷", "/").replace("^", "**")
        py_expr = re.sub(r"(?<![a-zA-Z0-9_])π(?![a-zA-Z0-9_])", "pi", py_expr)
        py_expr = re.sub(r"(?<![a-zA-Z0-9_])e(?![a-zA-Z0-9_])", "e_val", py_expr)
        py_expr = py_expr.replace("√(", "sqrt_fn(")
        py_expr = re.sub(r"\blog\(", "log10_fn(", py_expr)
        py_expr = re.sub(r"\bln\(", "ln_fn(", py_expr)
        py_expr = re.sub(r"\bsin\(", "sin_fn(", py_expr)
        py_expr = re.sub(r"\bcos\(", "cos_fn(", py_expr)
        py_expr = re.sub(r"\btan\(", "tan_fn(", py_expr)
        py_expr = re.sub(r"\bexp\(", "exp_fn(", py_expr)
        py_expr = re.sub(r"(\d+(?:\.\d+)?)%", r"(\1/100)", py_expr)

        # 허용된 이름 외의 식별자나 이중 밑줄 차단
        allowed_names = {
            "sin_fn": self._sin,
            "cos_fn": self._cos,
            "tan_fn": self._tan,
            "log10_fn": self._log10,
            "ln_fn": self._ln,
            "sqrt_fn": self._sqrt,
            "exp_fn": math.exp,
            "pi": math.pi,
            "e_val": math.e,
        }

        if "__" in py_expr:
            raise SyntaxError("허용되지 않는 구문")

        code = compile(py_expr, "<calc>", "eval")
        for name in code.co_names:
            if name not in allowed_names:
                raise NameError(f"허용되지 않는 이름: {name}")

        value = eval(code, {"__builtins__": {}}, allowed_names)
        if isinstance(value, complex) or math.isnan(value) or math.isinf(value):
            raise ValueError("유효하지 않은 결과")
        return float(value)

    @staticmethod
    def _format_number(val: float) -> str:
        if abs(val) < 1e-12:
            val = 0.0
        if val.is_integer() and abs(val) < 1e15:
            return str(int(val))
        return f"{val:.10g}"


if __name__ == "__main__":
    root = tk.Tk()
    app = ScientificCalculator(root)
    root.mainloop()