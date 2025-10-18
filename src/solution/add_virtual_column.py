import ast
import operator as op
import re
import pandas as pd

_OP_MAP = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
}

_LABEL_RE = re.compile(r"^[A-Za-z_]+$")


def _eval_node(node, env):
    if isinstance(node, ast.Name):
        return env[node.id]
    if isinstance(node, ast.BinOp) and type(node.op) in _OP_MAP:
        left  = _eval_node(node.left,  env)
        right = _eval_node(node.right, env)
        return _OP_MAP[type(node.op)](left, right)
    raise ValueError("Incorrect syntax")


def _validate_input(df: pd.DataFrame, role: str, new_col: str):
    if not isinstance(df, pd.DataFrame):
        raise ValueError("df has an incorrect type")
    if any(not _LABEL_RE.fullmatch(c) for c in df.columns):
        raise ValueError("Column names are incorrect")
    if not _LABEL_RE.fullmatch(new_col):
        raise ValueError("Column names are incorrect")
    if not isinstance(role, str):
        raise ValueError("role has an incorrect type")


def add_virtual_column(df: pd.DataFrame, role: str, new_col: str) -> pd.DataFrame:
    """Returns a new DF with a virtual column calculated according to ‘role’; empty DF on error."""
    
    try:
        _validate_input(df, role, new_col)
    except ValueError:
        return pd.DataFrame([])

    role = role.strip()

    try:
        tree = ast.parse(role, mode="eval")
        print(tree)
    except SyntaxError:
        return pd.DataFrame([])
    
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    if not names.issubset(df.columns):
        return pd.DataFrame([])
    
    try:
        result = _eval_node(tree.body, df)
    except ValueError:
        return pd.DataFrame([])
    
    out = df.copy()
    out[new_col] = result
    return out
