"""Plotly theme helpers and chart styling."""

import plotly.graph_objects as go
import plotly.express as px

PALETTE = ['#6366f1', '#22d3ee', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#2dd4bf', '#f472b6']

LAYOUT = dict(
    template='plotly_dark',
    paper_bgcolor='rgba(0,0,0,0)',
    plot_bgcolor='rgba(26,34,51,0.6)',
    font=dict(family='Inter, Segoe UI, system-ui, sans-serif', color='#e5e7eb', size=12),
    title=dict(font=dict(size=14, color='#e5e7eb'), x=0.02, xanchor='left'),
    margin=dict(l=40, r=20, t=45, b=40),
    legend=dict(bgcolor='rgba(0,0,0,0)', font=dict(color='#9ca3af', size=11)),
    xaxis=dict(gridcolor='#2a3347', zerolinecolor='#2a3347', tickfont=dict(color='#9ca3af', size=11)),
    yaxis=dict(gridcolor='#2a3347', zerolinecolor='#2a3347', tickfont=dict(color='#9ca3af', size=11)),
)


def style_fig(fig, title=None, height=420, showlegend=None):
    fig.update_layout(**LAYOUT)
    if title:
        fig.update_layout(title=title)
    fig.update_layout(height=height)
    if showlegend is not None:
        fig.update_layout(showlegend=showlegend)
    return fig


def hover(fig, template):
    fig.update_traces(hovertemplate=template)
    return fig


def color_scale(name='Blues'):
    return name
