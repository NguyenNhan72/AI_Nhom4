"""Các thành phần trình bày dùng chung cho bản mẫu. Chỉ dùng HTML tĩnh trong card."""

from html import escape

import streamlit as st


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


def chart(title, caption, placeholder):
    return card(
        title,
        f'<p>{escape(caption)}</p>'
        f'<div class="sg-plot"><span>{escape(placeholder)}</span></div>',
    )


def table(headers, rows):
    columns = "".join(f'<th scope="col">{escape(h)}</th>' for h in headers)
    body = "".join(
        "<tr>" + "".join(f"<td>{escape(value)}</td>" for value in values) + "</tr>"
        for values in rows
    )
    return (
        '<div class="sg-table"><table>'
        f"<thead><tr>{columns}</tr></thead><tbody>{body}</tbody></table></div>"
    )


def note(message):
    st.html(f'<div class="sg-note">{escape(message)}</div>')
