import streamlit as st
import pandas as pd
import plotly.express as px

# =========================
# Simple Stroke Font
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
    "L": [(0,1,0,0),(0,0,1,0)],
    "N": [(0,0,0,1),(0,1,1,0),(1,0,1,1)],
    "O": [(0,0,1,0),(1,0,1,1),(1,1,0,1),(0,1,0,0)],
    "P": [(0,0,0,1),(0,1,1,1),(1,1,1,0.5),(1,0.5,0,0.5)],
    "R": [(0,0,0,1),(0,1,1,1),(1,1,1,0.5),(1,0.5,0,0.5),(0,0.5,1,0)],
    "S": [(1,1,0,1),(0,1,0,0.5),(0,0.5,1,0.5),(1,0.5,1,0),(1,0,0,0)],
    "T": [(0,1,1,1),(0.5,1,0.5,0)],
    "U": [(0,1,0,0),(0,0,1,0),(1,0,1,1)],
    "X": [(0,0,1,1),(0,1,1,0)],
    "Y": [(0,1,0.5,0.5),(1,1,0.5,0.5),(0.5,0.5,0.5,0)],
    "Z": [(0,1,1,1),(1,1,0,0),(0,0,1,0)],
    "-": [(0,0.5,1,0.5)],
    "_": [(0,0,1,0)],
    ".": [(0.4,0,0.6,0),(0.6,0,0.6,0.2),(0.6,0.2,0.4,0.2),(0.4,0.2,0.4,0)],
}

def fmt(v):
    return f"{int(round(v * 10000)):07d}"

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

    g.append("G04 PCB XY Viewer Export With Point Text Outline*")
    g.append("%FSLAX24Y24*%")
    g.append("%MOMM*%")
    g.append(f"%ADD10C,{point_size:.3f}*%")
    g.append("%ADD11C,0.100*%")

    # Component point
    g.append("D10*")
    for _, row in df.iterrows():
        x = float(row["Plot-X(mm)"])
        y = float(row["Plot-Y(mm)"])
        g.append(f"X{fmt(x)}Y{fmt(y)}D03*")

    # Outline and text
    g.append("D11*")

    draw_line(g, 0, 0, board_width, 0)
    draw_line(g, board_width, 0, board_width, board_height)
    draw_line(g, board_width, board_height, 0, board_height)
    draw_line(g, 0, board_height, 0, 0)

    for _, row in df.iterrows():
        x = float(row["Plot-X(mm)"])
        y = float(row["Plot-Y(mm)"])
        ref = row["Designator"]
        draw_text(g, ref, x + 0.5, y + 0.5, text_size)

    g.append("M02*")

    return "\n".join(g)

def parse_altium_txt(uploaded_file):
    content = uploaded_file.getvalue().decode(
        "utf-8",
        errors="ignore"
    )

    lines = content.splitlines()

    rows = []
    start_read = False

    for line in lines:
        raw_line = line
        line = line.strip()

        if line.startswith("Designator"):
            start_read = True
            continue

        if not start_read:
            continue

        if line == "":
            continue

        parts = line.split()

        if len(parts) < 4:
            continue

        # หา Layer จากทั้งบรรทัด ไม่ใช้ตำแหน่ง parts[-2]
        layer = ""
        if "TopLayer" in raw_line:
            layer = "TopLayer"
        elif "BottomLayer" in raw_line:
            layer = "BottomLayer"

        if layer == "":
            continue

        try:
            designator = parts[0]
            footprint = parts[1]
            center_x = float(parts[2])
            center_y = float(parts[3])

            # หา rotation จากตัวเลขหลัง Layer
            rotation = ""
            for i, p in enumerate(parts):
                if p in ["TopLayer", "BottomLayer"]:
                    if i + 1 < len(parts):
                        rotation = parts[i + 1]
                    break

            rows.append(
                {
                    "Designator": designator,
                    "Footprint": footprint,
                    "Center-X(mm)": center_x,
                    "Center-Y(mm)": center_y,
                    "Layer": layer,
                    "Rotation": rotation,
                }
            )

        except:
            pass

    return pd.DataFrame(rows)

# =========================
# Page
# =========================

st.set_page_config(
    page_title="PCB XY Viewer",
    layout="wide"
)

st.title("PCB XY Viewer")

uploaded_file = st.file_uploader(
    "Upload Altium Pick & Place TXT",
    type=["txt"]
)

if uploaded_file is not None:

    try:
        df = parse_altium_txt(uploaded_file)

        if len(df) == 0:
            st.error("No component found")
            st.stop()

        auto_width = round(float(df["Center-X(mm)"].max()) + 5, 1)
        auto_height = round(float(df["Center-Y(mm)"].max()) + 5, 1)

        # =========================
        # Sidebar
        # =========================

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
        # Info
        # =========================

        top_count = len(df[df["Layer"] == "TopLayer"])
        bottom_count = len(df[df["Layer"] == "BottomLayer"])

        st.success(f"Total Components : {len(df)}")
        st.info(f"TopLayer : {top_count} | BottomLayer : {bottom_count}")

        layer_filter = st.selectbox(
            "Layer Filter",
            [
                "All",
                "TopLayer",
                "BottomLayer"
            ]
        )

        search_text = st.text_input("Search Designator")

        # =========================
        # Filter
        # =========================

        df_plot = df.copy()

        if layer_filter != "All":
            df_plot = df_plot[
                df_plot["Layer"] == layer_filter
            ]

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
            bottom_mask = df_plot["Layer"] == "BottomLayer"
            df_plot.loc[bottom_mask, "Plot-X(mm)"] = (
                board_width - df_plot.loc[bottom_mask, "Center-X(mm)"]
            )

        st.warning(f"Showing Components : {len(df_plot)}")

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

        fig.update_xaxes(
            range=[0, board_width]
        )

        fig.update_yaxes(
            range=[0, board_height],
            scaleanchor="x",
            scaleratio=1
        )

        fig.update_layout(
            height=900,
            showlegend=True
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # =========================
        # Data Preview
        # =========================

        with st.expander("Data Preview"):
            st.dataframe(df_plot.head(200))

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

        if layer_filter == "All":
            file_layer_name = "ALL"
        elif layer_filter == "TopLayer":
            file_layer_name = "TOP"
        else:
            file_layer_name = "BOTTOM"

        st.download_button(
            label="📥 Download Gerber With Text (.gbr)",
            data=gerber_text,
            file_name=f"PCB_LAYOUT_{file_layer_name}.gbr",
            mime="text/plain"
        )

    except Exception as e:
        st.error(str(e))