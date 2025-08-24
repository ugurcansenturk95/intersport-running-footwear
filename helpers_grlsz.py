
import streamlit as st
import pandas as pd
import unicodedata, re
from pathlib import Path

def strip_accents(s: str) -> str:
    s = str(s)
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))

def norm_token(s: str) -> str:
    s = strip_accents(str(s)).lower().strip()
    s = re.sub(r"\s+", " ", s)
    return s

def pick(df: pd.DataFrame, key):
    if key in df.columns:
        return df[key]
    if isinstance(key, int) and str(key) in df.columns:
        return df[str(key)]
    return pd.Series([None]*len(df), index=df.index)

def build_normalized_view(df: pd.DataFrame) -> pd.DataFrame:
    dfn = df.copy()
    c1 = pick(dfn, 1).astype(str)
    c2 = pick(dfn, 2).astype(str)
    c3 = pick(dfn, 3).astype(str)
    c4 = pick(dfn, 4).astype(str)
    c5 = pick(dfn, 5).astype(str)
    c6 = pick(dfn, 6)
    c7 = pick(dfn, 7).astype(str)

    # Q1: Gender
    dfn["q1"] = c1.map(lambda x: "erkek" if "erkek" in norm_token(x) or "male" in norm_token(x) else ("kadin" if "kadin" in norm_token(x) or "female" in norm_token(x) else None))

    # Q2: Surface
    def map_surface(x):
        t = norm_token(x)
        if "yol" in t or "road" in t:
            return "road"
        if "patika" in t or "trail" in t:
            return "trail"
        return None
    dfn["q2"] = c2.map(map_surface)

    # Q3: Goal
    def map_goal(x):
        t = norm_token(x)
        if "yaris" in t or "race" in t:
            return "yaris"
        if "antrenman" in t or "training" in t:
            return "antrenman"
        return None
    dfn["q3"] = c3.map(map_goal)

    # Q4: Durability long
    def map_durability_long(x):
        t = norm_token(x)
        return ("uzun" in t) and ("omurlu" in t or "omur" in t)
    dfn["q4_is_long"] = c4.map(map_durability_long)

    # Q5: Distance group
    def map_distance_group(x):
        t = norm_token(x)
        if ("orta" in t and "mesafe" in t) or ("medium" in t):
            return "orta mesafe"
        if ("uzun" in t and "mesafe" in t) or ("long" in t):
            return "uzun mesafe"
        if ("kisa" in t and "mesafe" in t) or ("short" in t):
            return "kisa mesafe"
        return None
    dfn["q5_group"] = c5.map(map_distance_group)

    # Q6: Injury ok
    def map_injury_ok(x):
        try:
            xv = float(x)
            return abs(xv - 1.2) < 1e-6
        except Exception:
            t = norm_token(str(x))
            return ("evet" in t) or ("uygun" in t) or ("yes" in t)
    dfn["q6_injury_ok"] = c6.map(map_injury_ok)

    # Q7: Pronation yes
    def map_pronation_yes(x):
        t = norm_token(x)
        return ("evet" in t) or (t == "1") or ("yes" in t)
    dfn["q7_pronation_yes"] = c7.map(map_pronation_yes)

    return dfn

def excel_letter_to_name(cols, letter: str) -> str:
    alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    val = 0
    for ch in letter:
        val = val * 26 + (alpha.index(ch.upper()) + 1)
    idx = val - 1
    if idx < 0 or idx >= len(cols):
        raise IndexError(f"Column letter {letter} is out of range for this sheet.")
    return str(cols[idx])

def resolve_output_columns(df: pd.DataFrame):
    letters = ["B","C","D","H","K","L","M","N","O","P"]
    names = []
    for L in letters:
        try:
            name = excel_letter_to_name(df.columns, L)
            if name in df.columns:
                names.append(name)
        except Exception:
            pass
    return names

def apply_filters(df_norm: pd.DataFrame, params: dict) -> pd.DataFrame:
    f = df_norm.copy()
    f = f[f["q1"] == ("erkek" if params["gender"] == "Erkek" else "kadin")]
    f = f[f["q2"] == ("road" if params["surface"] == "Road" else "trail")]
    f = f[f["q3"] == ("yaris" if params["goal"] == "Yaris" else "antrenman")]
    if params["freq"] == "4 ve daha fazla":
        f = f[f["q4_is_long"] == True]
    if params["distance"] == "20 km ve daha fazla":
        f = f[f["q5_group"].isin(["orta mesafe", "uzun mesafe"])]
    if params["injury"] == "Var":
        f = f[f["q6_injury_ok"] == True]
    if params["pronation"] == "Evet":
        f = f[f["q7_pronation_yes"] == True]
    return f

def load_df(preferred_names=None):
    if preferred_names is None:
        preferred_names = ["Kod _n_ son grlsz.xlsx", "Kod _n_ son.xlsx", "Kod Önü son.xlsx", "data.xlsx"]
    candidates = [Path(name) for name in preferred_names] + [Path("/mnt/data") / name for name in preferred_names]
    data_path = next((p for p in candidates if p.exists()), None)
    df_raw = None
    source_label = None
    if data_path is not None:
        try:
            df_raw = pd.read_excel(data_path, sheet_name="Data")
            source_label = f"Yerel: {data_path.name} (Data)"
        except Exception:
            df_raw = pd.read_excel(data_path, sheet_name="DATA")
            source_label = f"Yerel: {data_path.name} (DATA)"
    if df_raw is None:
        uploaded = st.file_uploader("Excel yükle (.xlsx) — Data/DATA sayfası olmalı", type=["xlsx"])
        if uploaded is not None:
            try:
                df_raw = pd.read_excel(uploaded, sheet_name="Data")
                source_label = "Yüklenen dosya (Data)"
            except Exception:
                uploaded.seek(0)
                df_raw = pd.read_excel(uploaded, sheet_name="DATA")
                source_label = "Yüklenen dosya (DATA)"
    if df_raw is None:
        st.info("Aynı klasöre 'Kod _n_ son grlsz.xlsx' koyun ya da Excel yükleyin.")
        st.stop()
    return df_raw, source_label
