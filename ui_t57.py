"""Các thành phần trình bày dùng chung cho 5 trang."""

import json
from contextlib import contextmanager
from html import escape

import altair as alt
import streamlit as st

from src.config import ROOT_DIR
from web_resources import ResourceError, read_bytes

GREEN, INK, MUTED, GRID = "#00796d", "#14353a", "#526d70", "#e5edeb"
MAP_COLORS = ["#d5ece4", "#9fd3c4", "#58ad9b", "#1b7f72", "#0b4a44"]
TYPE_ICONS = {"Căn hộ chung cư": ":material/apartment:", "Nhà riêng": ":material/house:", "Đất": ":material/landscape:"}


@contextmanager
def resource_panel(*, required=False):
    """Giữ điều hướng và các khối độc lập khi tài nguyên bị thiếu hoặc hỏng."""
    try:
        yield
    except ResourceError as exc:
        st.error(str(exc))
        if required:
            st.stop()


def vn(value, digits=0):
    """1234.5 -> '1.234,5'."""
    return f"{value:,.{digits}f}".translate(str.maketrans(",.", ".,"))


def heading(title, description):
    st.html(
        f'<div class="sg-heading"><h1>{escape(title)}</h1>'
        f'<p>{escape(description)}</p></div>'
    )


def row(*cards):
    st.html(f'<div class="sg-row">{"".join(cards)}</div>')


def card(title, body, *, dark=False):
    style = "sg-card sg-dark" if dark else "sg-card"
    return f'<article class="{style}"><h2>{escape(title)}</h2>{body}</article>'


def table(headers, rows):
    columns = "".join(f'<th scope="col">{escape(h)}</th>' for h in headers)
    body = "".join(
        "<tr>" + "".join(f'<td title="{escape(label)}">{escape(value)}</td>'
                              for label, value in zip(headers, values, strict=True)) + "</tr>"
        for values in rows
    )
    return (
        '<div class="sg-table" tabindex="0" role="region" aria-label="Bảng dữ liệu"><table>'
        f"<thead><tr>{columns}</tr></thead><tbody>{body}</tbody></table></div>"
    )


def note(message):
    st.html(f'<div class="sg-note">{escape(message)}</div>')


def show_chart(key, title, caption, chart):
    """Khung trắng có tiêu đề, chú thích và biểu đồ Altair."""
    chart = (chart.configure_view(stroke=None)
             .configure_axis(labelColor=MUTED, titleColor=MUTED, gridColor=GRID, domain=False, ticks=False,
                             labelFontSize=13, titleFontSize=13, titleFontWeight="normal", labelLimit=220))
    with st.container(key=f"sg-box-{key}"):
        st.html(f"<h2>{escape(title)}</h2><p>{escape(caption)}</p>")
        st.altair_chart(chart, width="stretch", theme=None, alt=f"{title}. {caption}")


def district_map(series, unit):
    """Tô màu 22 quận, huyện theo series (index là tên khu vực)."""
    try:
        shapes = json.loads(read_bytes(ROOT_DIR / "assets" / "hcmc_districts.geojson"))["features"]
        if not isinstance(shapes, list) or not shapes:
            raise ValueError
        for shape in shapes:
            value = float(series[shape["properties"]["district"]])
            shape["properties"].update(value=value, text=vn(value))
    except (KeyError, TypeError, ValueError) as exc:
        raise ResourceError("Không thể ghép bản đồ với dữ liệu quận, huyện.") from exc
    return alt.Chart(alt.Data(values=shapes), height=640).mark_geoshape(stroke="white", strokeWidth=1).encode(
        color=alt.Color("properties.value:Q", scale=alt.Scale(type="threshold", domain=[30, 60, 90, 140], range=MAP_COLORS),
                        legend=alt.Legend(title=unit, orient="bottom-left", labelFontSize=13, titleFontSize=13,
                                          titleFontWeight="normal", labelColor=MUTED, titleColor=MUTED)),
        tooltip=[alt.Tooltip("properties.district:N", title="Khu vực"), alt.Tooltip("properties.text:N", title=unit)],
    ).project(type="identity", reflectY=True)


def bar_chart(series, unit, digits=0):
    """Thanh ngang theo đúng thứ tự của series, ghi số ở cuối thanh."""
    data = series.rename("value").rename_axis("name").reset_index()
    data["text"] = [vn(v, digits) for v in data["value"]]
    base = alt.Chart(data, height=alt.Step(30)).encode(
        y=alt.Y("name:N", sort=None, title=None),
        x=alt.X("value:Q", title=unit, scale=alt.Scale(domain=[min(0, float(series.min())), max(0, float(series.max())) * 1.18 or 1]),
                axis=alt.Axis(labels=False, grid=False)),
        tooltip=[alt.Tooltip("name:N", title="Nhóm"), alt.Tooltip("text:N", title=unit)],
    )
    return (base.mark_bar(color=GREEN, size=18, cornerRadiusEnd=4)
            + base.mark_text(align="left", dx=5, color=INK, fontSize=13).encode(text="text:N"))
