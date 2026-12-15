import math, re
import streamlit as st

st.set_page_config(page_title="공학용 계산기", layout="centered")

if "expr" not in st.session_state:
    st.session_state.expr = ""
if "angle_mode" not in st.session_state:
    st.session_state.angle_mode = "DEG"

# 기존 _safe_eval 로직을 그대로 가져와 사용
def safe_eval(text: str, mode: str) -> str:
    py_expr = text.replace("×", "*").replace("÷", "/").replace("^", "**")
    py_expr = re.sub(r"(?<![a-zA-Z0-9_])π(?![a-zA-Z0-9_])", "pi", py_expr)
    py_expr = re.sub(r"(?<![a-zA-Z0-9_])e(?![a-zA-Z0-9_])", "e_val", py_expr)
    py_expr = py_expr.replace("√(", "sqrt(")
    py_expr = re.sub(r"\blog\(", "log10(", py_expr)
    py_expr = re.sub(r"\bln\(", "ln(", py_expr)
    py_expr = re.sub(r"(\d+(?:\.\d+)?)%", r"(\1/100)", py_expr)
    to_rad = lambda x: math.radians(x) if mode == "DEG" else x
    allowed = {
        "sin": lambda x: math.sin(to_rad(x)), "cos": lambda x: math.cos(to_rad(x)),
        "tan": lambda x: math.tan(to_rad(x)), "log10": math.log10, "ln": math.log,
        "sqrt": math.sqrt, "exp": math.exp, "pi": math.pi, "e_val": math.e,
    }
    val = float(eval(compile(py_expr, "<calc>", "eval"), {"__builtins__": {}}, allowed))
    return str(int(val)) if val.is_integer() else f"{val:.10g}"

if st.button(f"단위: {st.session_state.angle_mode}"):
    st.session_state.angle_mode = "RAD" if st.session_state.angle_mode == "DEG" else "DEG"
    st.rerun()

st.text_input("수식", value=st.session_state.expr or "0", disabled=True)

rows = [
    ["sin", "cos", "tan", "log", "ln"],
    ["(", ")", "^", "10^(", "exp("],
    ["π", "e", "√(", "^2", "1/("],
    ["C", "⌫", "%", "÷", "×"],
    ["7", "8", "9", "-", "="],
    ["4", "5", "6", "+", "."],
    ["1", "2", "3", "0", ""],
]

for r_i, row in enumerate(rows):
    cols = st.columns(5)
    for c_i, label in enumerate(row):
        if label and cols[c_i].button(label, key=f"{r_i}_{c_i}", use_container_width=True):
            if label == "C":
                st.session_state.expr = ""
            elif label == "⌫":
                st.session_state.expr = st.session_state.expr[:-1]
            elif label == "=":
                try:
                    open_p = st.session_state.expr.count("(") - st.session_state.expr.count(")")
                    st.session_state.expr = safe_eval(st.session_state.expr + ")" * max(0, open_p), st.session_state.angle_mode)
                except Exception:
                    st.session_state.expr = "오류"
            elif label in ("sin", "cos", "tan", "log", "ln"):
                st.session_state.expr += f"{label}("
            else:
                st.session_state.expr += label
            st.rerun()