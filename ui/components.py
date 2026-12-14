"""Reusable presentation components."""

import streamlit as st


def page_header(title, subtitle=None, breadcrumb=None):
    if breadcrumb:
        st.markdown(f'<div style="color:#9ca3af;font-size:0.8rem;margin-bottom:0.2rem;">{breadcrumb}</div>',
                    unsafe_allow_html=True)
    st.markdown(f'<h1 style="margin:0;">{title}</h1>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<p style="color:#9ca3af;margin:0.3rem 0 0.8rem;font-size:0.95rem;">{subtitle}</p>',
                    unsafe_allow_html=True)


def hero(title, subtitle, chips=None):
    chips_html = ''
    if chips:
        chips_html = '<div class="hero-chips">' + ''.join(
            f'<span class="chip">{c}</span>' for c in chips) + '</div>'
    st.markdown(
        f'<div class="hero"><div class="hero-title">{title}</div>'
        f'<div class="hero-sub">{subtitle}</div>{chips_html}</div>',
        unsafe_allow_html=True)


def kpi_card(label, value, icon=''):
    icon_html = f'<div class="kpi-icon">{icon}</div>' if icon else ''
    st.markdown(
        f'<div class="kpi-card">{icon_html}<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div></div>',
        unsafe_allow_html=True)


def kpi_row(items):
    st.markdown('<div class="kpi-grid">', unsafe_allow_html=True)
    for label, value, icon in items:
        kpi_card(label, value, icon)
    st.markdown('</div>', unsafe_allow_html=True)


def section(title, subtitle=None):
    sub = f'<span class="sub">{subtitle}</span>' if subtitle else ''
    st.markdown(
        f'<div class="section-h"><span class="title">{title}</span>{sub}</div>',
        unsafe_allow_html=True)


def card(title=None, body=None):
    inner = ''
    if title:
        inner += f'<div class="ml-card-title">{title}</div>'
    if body:
        inner += f'<div>{body}</div>'
    st.markdown(f'<div class="ml-card">{inner}</div>', unsafe_allow_html=True)


def empty_state(title, message):
    st.markdown(
        f'<div class="empty-state"><div class="title">{title}</div>'
        f'<div class="msg">{message}</div></div>',
        unsafe_allow_html=True)


def status_badge(mode):
    cls = 'status-real'
    if 'reference' in mode.lower() or 'reference-validated' in mode.lower():
        cls = 'status-ref'
    elif 'local' in mode.lower():
        cls = 'status-local'
    return f'<span class="status-badge {cls}">{mode}</span>'


def layer_block(name, tech, desc):
    st.markdown(
        f'<div class="layer"><div class="name">{name}</div>'
        f'<div class="tech">{tech}</div><div class="desc">{desc}</div></div>',
        unsafe_allow_html=True)


def phase_block(num, title, desc, tech=None):
    tech_html = f'<div class="phase-tech">{tech}</div>' if tech else ''
    st.markdown(
        f'<div class="phase"><div class="phase-num">{num}</div><div>'
        f'<div class="phase-title">{title}</div><div class="phase-desc">{desc}</div>'
        f'{tech_html}</div></div>',
        unsafe_allow_html=True)


def capability_grid(items):
    html = '<div class="cap-grid">'
    for icon, name, desc in items:
        html += (f'<div class="cap-card"><div class="cap-icon">{icon}</div>'
                 f'<div><div class="cap-name">{name}</div><div class="cap-desc">{desc}</div></div></div>')
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)
