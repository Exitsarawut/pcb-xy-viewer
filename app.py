import io
import re
import streamlit as st
import pandas as pd
import plotly.express as px

# =========================
# Stroke Font for Gerber Text
# =========================

FONT = {
    "0": [(0,0,1,0),(1,0,1,1),(1,1,0,1),(0,1,0,0)],
    "1": [(0.5,0,0.5,1)],
    "2": [(0,1,1,1),(1,1,1,0.5),(1,0.5,0,0.5),(0,0.5,0,0),(0,0,1,0)],
    "3": [(0,1,1,1),(1,1,1,0),(0,0.5,1,0.5),(0,0,1,0)],
    "4": [(0,1,0,0.5),(0,0.5,1,0.5),(1,1,1,0)],
    "5": [(1,1,0,1),(0,1,0,0.5),(0,0.5,1,0.5),(1,0.5,1,0),(1,0,0,0)],
    "6": [(1,1,0,1),(0,1,0,0),(0,0,1,0),(1,0,1,0.5),(1,0.5,0,0.5)],
    "7": [(0,1,1,1),(1,1,0.5,0)],
    "8": [(0,0,1,0),(1,0,1,1),(1,1,0,1),(0,1,0,0),(0,0.5,1,0.5)],
    "9": [(1,0,1,1),(1,1,0,1),(0,1,0,0.5),(0,0.5,1,0.5)],
    "A": [(0,0,0,1),(1,0,1,1),(0,1,1,1),(0,0.5,1,0.5)],
    "B": [(0,0,0,1),(0,1,0.8,1),(0.8,1,0.8,0.5),(0.8,0.5,0,0.5),(0.8,0.5,0.8,0),(0.8,0,0,0)],
    "C": [(1,1,0,1),(0,1,0,0),(0,0,1,0)],
    "D": [(0,0,0,1),(0,1,0.8,1),(0.8,1,1,0.5),(1,0.5,0.8,0),(0.8,0,0,0)],
    "E": [(1,1,0,1),(0,1,0,0),(0,0.5,0.8,0.5),(0,0,1,0)],
    "F": [(0,0,0,1),(0,1,1,1),(0,0.5,0.8,0.5)],
    "G": [(1,1,0,1),(0,1,0,0),(0,0,1,0),(1,0,1,0.4),(1,0.4,0.6,0.4)],
    "H": [(0,0,0,1),(1,0,1,1),(0,0.5,1,0.5)],
    "I": [(0,1,1,1),(0.5,1,0.5,0),(0,0,1,0)],
    "J": [(0,1,1,1),(0.5,1,0.5,0),(0.5,0,0,0),(0,0,0,0.3)],
    "K": [(0,0,0,1),(0,0.5,1,1),(0,0.5,1,0)],
    "L": [(0,1,0,0),(0,0,1,0)],
    "M": [(0,0,0,1),(0,1,0.5,0.5),(0.5,0.5,1,1),(1,1,1,0)],
    "N": [(0,0,0,1),(0,1,1,0),(1,0,1,1)],
    "O": [(0,0,1,0),(1,0,1,1),(1,1,0,1),(0,1,0,0)],
    "P": [(0,0,0,1),(0,1,1,1),(1,1,1,0.5),(1,0.5,0,0.5)],
    "Q": [(0,0,1,0),(1,0,1,1),(1,1,0,1),(0,1,0,0),(0.6,0.4,1,0)],
    "R": [(0,0,0,1),(0,1,1,1),(1,1,1,0.5),(1,0.5,0,0.5),(0,0.5,1,0)],
    "S": [(1,1,0,1),(0,1,0,0.5),(0,0.5,1,0.5),(1,0.5,1,0),(1,0,0,0)],
    "T": [(0,1,1,1),(0.5,1,0.5,0)],
    "U": [(0,1,0,0),(0,0,1,0),(1,0,1,1)],
    "V": [(0,1,0.5,0),(0.5,0,1,1)],
    "W": [(0,1,0.2,0),(0.2,0,0.5,0.5),(0.5,0.5,0.8,0),(0.8,0,1,1)],
    "X": [(0,0,1,1),(0,1,1,0)],
    "Y": [(0,1,0.5,0.5),(1,1,0.5,0.5),(0.5,0.5,0.5,0)],
    "Z": [(0,1,1,1),(1,1,0,0),(0,0,1,0)],
    "-": [(0,0.5,1,0.5)],
    "_": [(0,0,1,0)],
    ".": [(0.4,0,0.6,0),(0.6,0,0.6,0.2),(0.6,0.2,0.4,0.2),(0.4,0.2,0.4,0)],
}

# =========================
# Gerber Functions
# =========================

def fmt(v):
    return f"{int(round(float(v) * 10000)):07d}"

def draw_line(g, x1, y1, x2, y2):
    g.append(f"X{fmt(x1)}Y{fmt(y1)}D02*")
    g.append(f"X{fmt(x2)}Y{fmt(y2)}D01*")

def draw_text(g, text, x, y, size=1.0):
    text = str(text).upper()
    cx = x

    for ch in text:
        if ch in FONT:
            for x1, y1, x2, y2 in FONT[ch]:
                draw_line(
                    g,
                    cx + x1 * size,
                    y + y1 * size,
                    cx + x2 * size,
                    y + y2 * size
                )
        cx += size * 1.35

def export_gerber(df, board_width, board_height, point_size, text_size):
    g = []

    g.append("G04 PCB XY Viewer Export*")
    g.append("%FSLAX24Y24*%")
    g.append("%MOMM*%")
    g.append(f"%ADD10C,{point_size:.3f}*%")
    g.append("%ADD11C,0.100*%")

    g.append("D10*")
    for _, row in df.iterrows():
        g.append(f"X{fmt(row['Plot-X(mm)'])}Y{fmt(row['Plot-Y(mm)'])}D03*")

    g.append("D11*")
    draw_line(g, 0, 0, board_width, 0)
    draw_line(g, board_width, 0, board_width, board_height)
    draw_line(g, board_width, board_height, 0, board_height)
    draw_line(g, 0, board_height, 0, 0)

    for _, row in df.iterrows():
        draw_text(
            g,
            row["Designator"],
            float(row["Plot-X(mm)"]) + 0.5,
            float(row["Plot-Y(mm)"]) + 0.5,
            text_size
        )

    g.append("M02*")
    return "\n".join(g)

# =========================
# File Reading
# =========================

def split_line(line):
    return re.findall(r'"[^"]*"|\S+', line.strip())

def detect_header_line(lines):
    keywords = [
        "designator", "refdes", "reference", "ref",
        "center-x", "center-y", "x", "y",
        "layer", "side", "rotation", "angle"
    ]

    best_index = 0
    best_score = -1

    for i, line in enumerate(lines[:80]):
        low = line.lower()
        score = sum(1 for k in keywords if k in low)

        if score > best_score:
            best_score = score
            best_index = i

    return best_index

def make_unique_columns(cols):
    result = []
    seen = {}

    for col in cols:
        col = str(col).strip().replace('"', '')
        if col == "":
            col = "Blank"

        if col not in seen:
            seen[col] = 1
            result.append(col)
        else:
            seen[col] += 1
            result.append(f"{col}_{seen[col]}")

    return result

def read_txt_flexible(uploaded_file):
    content = uploaded_file.getvalue().decode("utf-8", errors="ignore")
    lines = content.splitlines()

    header_index = detect_header_line(lines)

    header_cols = split_line(lines[header_index])
    header_cols = make_unique_columns(header_cols)

    rows = []

    for line in lines[header_index + 1:]:
        if line.strip() == "":
            continue

        parts = split_line(line)

        if len(parts) < 2:
            continue

        if len(parts) > len(header_cols):
            parts = parts[:len(header_cols) - 1] + [" ".join(parts[len(header_cols) - 1:])]

        while len(parts) < len(header_cols):
            parts.append("")

        rows.append(parts)

    df = pd.DataFrame(rows, columns=header_cols)
    return df, header_index + 1

def read_uploaded_file(uploaded_file):
    name = uploaded_file.name.lower()

    if name.endswith(".xlsx") or name.endswith(".xls"):
        df = pd.read_excel(uploaded_file)
        return df, "Excel header"

    if name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
        return df, "CSV header"

    df, header_line = read_txt_flexible(uploaded_file)
    return df, f"TXT detected header line: {header_line}"

# =========================
# Auto Column Guess
# =========================

def normalize_name(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())

def guess_column(columns, aliases, default=0):
    norm_cols = [normalize_name(c) for c in columns]

    for alias in aliases:
        alias_norm = normalize_name(alias)
        for i, col in enumerate(norm_cols):
            if col == alias_norm:
                return i

    for alias in aliases:
        alias_norm = normalize_name(alias)
        for i, col in enumerate(norm_cols):
            if alias_norm in col:
                return i

    return default

def normalize_layer_value(value):
    v = str(value).strip().lower()

    if "top" in v:
        return "TopLayer"

    if "bottom" in v or "bot" in v:
        return "BottomLayer"

    return str(value).strip()

# =========================
# Page
# =========================

st.set_page_config(page_title="PCB XY Viewer", layout="wide")
st.title("PCB XY Viewer")

uploaded_file = st.file_uploader(
    "Upload XY File",
    type=["txt", "csv", "xlsx", "xls"]
)

if uploaded_file is not None:

    try:
        df_raw, header_info = read_uploaded_file(uploaded_file)

        if df_raw.empty:
            st.error("No data found")
            st.stop()

        df_raw.columns = make_unique_columns(df_raw.columns)

        st.success(f"File loaded: {uploaded_file.name}")
        st.info(header_info)

        with st.expander("Raw Data Preview"):
            st.dataframe(df_raw.head(30))
            st.write("Columns Found:")
            st.write(list(df_raw.columns))

        columns = list(df_raw.columns)
        none_option = "None"
        layer_options = [none_option] + columns
        rotation_options = [none_option] + columns

        # Auto guess
        idx_designator = guess_column(
            columns,
            ["Designator", "RefDes", "Reference", "Ref", "Part", "Component"],
            0
        )

        idx_x = guess_column(
            columns,
            ["Center-X(mm)", "CenterX", "X", "X(mm)", "PosX", "PositionX", "MidX"],
            min(2, len(columns) - 1)
        )

        idx_y = guess_column(
            columns,
            ["Center-Y(mm)", "CenterY", "Y", "Y(mm)", "PosY", "PositionY", "MidY"],
            min(3, len(columns) - 1)
        )

        idx_layer_guess = guess_column(
            columns,
            ["Layer", "Side", "MountSide", "BoardSide"],
            0
        )

        idx_rotation_guess = guess_column(
            columns,
            ["Rotation", "Angle", "Rot", "Theta"],
            0
        )

        st.subheader("Column Mapping")

        c1, c2, c3, c4, c5 = st.columns(5)

        with c1:
            designator_col = st.selectbox(
                "Designator Column",
                columns,
                index=idx_designator
            )

        with c2:
            x_col = st.selectbox(
                "X Column",
                columns,
                index=idx_x
            )

        with c3:
            y_col = st.selectbox(
                "Y Column",
                columns,
                index=idx_y
            )

        with c4:
            layer_col = st.selectbox(
                "Layer Column",
                layer_options,
                index=idx_layer_guess + 1 if columns else 0
            )
        with c5:
            rotation_col = st.selectbox(
                "Rotation Column",
                rotation_options,
                index=idx_rotation_guess + 1 if columns else 0
            )





        # =========================
        # Build Clean Data
        # =========================

        df = pd.DataFrame()

        df["Designator"] = df_raw[designator_col].astype(str).str.strip()
        df["Center-X(mm)"] = pd.to_numeric(df_raw[x_col], errors="coerce")
        df["Center-Y(mm)"] = pd.to_numeric(df_raw[y_col], errors="coerce")

        if layer_col != none_option:
            df["Layer"] = df_raw[layer_col].apply(normalize_layer_value)
        else:
            df["Layer"] = "All"

        if rotation_col != none_option:
            df["Rotation"] = df_raw[rotation_col].astype(str)
        else:
            df["Rotation"] = ""

        # Optional footprint
        footprint_guess = guess_column(columns, ["Footprint", "Package", "PartName", "Pattern"], 0)
        footprint_col = columns[footprint_guess]
        df["Footprint"] = df_raw[footprint_col].astype(str)

        df = df.dropna(subset=["Center-X(mm)", "Center-Y(mm)"])
        df = df[df["Designator"] != ""]

        if df.empty:
            st.error("No valid X/Y data. Please check Column Mapping.")
            st.stop()

        # =========================
        # Sidebar
        # =========================

        auto_width = round(float(df["Center-X(mm)"].max()) + 5, 1)
        auto_height = round(float(df["Center-Y(mm)"].max()) + 5, 1)

        st.sidebar.header("Board Setting")

        board_width = st.sidebar.number_input(
            "Board Width (mm)",
            min_value=1.0,
            value=auto_width
        )

        board_height = st.sidebar.number_input(
            "Board Height (mm)",
            min_value=1.0,
            value=auto_height
        )

        st.sidebar.header("Gerber Setting")

        point_size = st.sidebar.number_input(
            "Gerber Point Size (mm)",
            min_value=0.1,
            value=0.5
        )

        text_size = st.sidebar.number_input(
            "Gerber Text Size (mm)",
            min_value=0.3,
            value=1.0
        )

        mirror_bottom = st.sidebar.checkbox(
            "Mirror Bottom Layer",
            value=False
        )

        show_text = st.sidebar.checkbox(
            "Show Designator Text",
            value=True
        )

        # =========================
        # Filter
        # =========================

        layer_list = ["All"] + sorted([x for x in df["Layer"].dropna().unique().tolist() if x != "All"])

        layer_filter = st.selectbox(
            "Layer Filter",
            layer_list
        )

        search_text = st.text_input("Search Designator")

        df_plot = df.copy()

        if layer_filter != "All":
            df_plot = df_plot[df_plot["Layer"] == layer_filter]

        if search_text:
            df_plot = df_plot[
                df_plot["Designator"].str.contains(
                    search_text,
                    case=False,
                    na=False
                )
            ]

        df_plot = df_plot.copy()

        df_plot["Plot-X(mm)"] = df_plot["Center-X(mm)"]
        df_plot["Plot-Y(mm)"] = df_plot["Center-Y(mm)"]

        if mirror_bottom:
            bottom_mask = df_plot["Layer"].str.contains("Bottom", case=False, na=False)
            df_plot.loc[bottom_mask, "Plot-X(mm)"] = (
                board_width - df_plot.loc[bottom_mask, "Center-X(mm)"]
            )

        # =========================
        # Info
        # =========================

        st.success(f"Total Components: {len(df)}")
        st.warning(f"Showing Components: {len(df_plot)}")

        if "TopLayer" in df["Layer"].values or "BottomLayer" in df["Layer"].values:
            top_count = len(df[df["Layer"] == "TopLayer"])
            bottom_count = len(df[df["Layer"] == "BottomLayer"])
            st.info(f"TopLayer: {top_count} | BottomLayer: {bottom_count}")

        # =========================
        # Plot
        # =========================

        fig = px.scatter(
            df_plot,
            x="Plot-X(mm)",
            y="Plot-Y(mm)",
            text="Designator" if show_text else None,
            color="Layer",
            hover_name="Designator",
            hover_data=[
                "Footprint",
                "Center-X(mm)",
                "Center-Y(mm)",
                "Layer",
                "Rotation"
            ],
            title="PCB Component Layout"
        )

        fig.update_traces(
            textposition="top center",
            marker=dict(size=8)
        )

        fig.add_shape(
            type="rect",
            x0=0,
            y0=0,
            x1=board_width,
            y1=board_height,
            line=dict(width=2)
        )

        fig.update_xaxes(range=[0, board_width])
        fig.update_yaxes(
            range=[0, board_height],
            scaleanchor="x",
            scaleratio=1
        )

        fig.update_layout(
            height=900,
            showlegend=True
        )

        st.plotly_chart(fig, use_container_width=True)

        with st.expander("Clean Data Preview"):
            st.dataframe(df_plot.head(300))

        # =========================
        # Export Gerber
        # =========================

        gerber_text = export_gerber(
            df_plot,
            board_width,
            board_height,
            point_size,
            text_size
        )

        safe_layer = layer_filter.replace(" ", "_").replace("/", "_")

        st.download_button(
            label="📥 Download Gerber With Text (.gbr)",
            data=gerber_text,
            file_name=f"PCB_LAYOUT_{safe_layer}.gbr",
            mime="text/plain"
        )

    except Exception as e:
        st.error(str(e))
