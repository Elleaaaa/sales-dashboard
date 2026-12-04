"""Cafe Sales Dashboard application package.

Layering (dependencies point inwards only):

    ui  ->  services  ->  domain
     |          |
     +------> charts, io

`domain` is pure pandas and must never import streamlit or plotly.
"""
