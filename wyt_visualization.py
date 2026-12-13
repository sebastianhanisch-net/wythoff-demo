"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

import plotly.graph_objects as go

import wyt_constants as C
import wyt_search as S


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=380):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.22), plot_bgcolor="rgba(0,0,0,0)")
    return lock_axes(fig)


def build_outcome(n, p, beatty, pos):
    """P-Stellungen der Rückwärtsinduktion (gefüllt) und die Beatty-Vorhersage (offene Kreise), dazu die gewählte Stellung.
    Der Hintergrund ist N: von jeder Stellung außerhalb der Punkte gibt es einen Zug auf einen Punkt."""
    pts = sorted(p)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[a for a, _ in pts], y=[b for _, b in pts], mode="markers", name="P-Stellung (Rückwärtsinduktion)",
                             marker=dict(color=C.COLOR_P, size=7), hovertemplate="(%{x}, %{y}) ist P<extra></extra>"))
    bt = sorted(beatty)
    fig.add_trace(go.Scatter(x=[a for a, _ in bt], y=[b for _, b in bt], mode="markers", name="Beatty-Paar (Formel)",
                             marker=dict(color="rgba(0,0,0,0)", size=12, line=dict(color=C.COLOR_BEATTY, width=2)), hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=[pos[0]], y=[pos[1]], mode="markers", name=f"gewählte Stellung ({pos[0]}, {pos[1]})",
                             marker=dict(color=C.COLOR_LINE, size=14, symbol="star"), hovertemplate="(%{x}, %{y})<extra></extra>"))
    fig.update_xaxes(title_text="Haufen 1 (a)", range=[-n * 0.02 - 1, n + n * 0.02 + 1])
    fig.update_yaxes(title_text="Haufen 2 (b)", range=[-n * 0.02 - 1, n + n * 0.02 + 1])
    return _base(fig, 420)


def build_xor_map(n, g):
    """Karte der Zellen mit Haufen <= n: dunkel = G gleich a XOR b, hell = verschieden."""
    z = [[1 if g[a][b] == (a ^ b) else 0 for b in range(n + 1)] for a in range(n + 1)]
    fig = go.Figure(go.Heatmap(z=z, colorscale=[[0, "rgba(200,200,200,0.35)"], [1, C.COLOR_P]], showscale=False, zmin=0, zmax=1,
                               hovertemplate="a = %{y}, b = %{x}: %{z} (1 = G gleich a XOR b)<extra></extra>"))
    fig.update_xaxes(title_text="Haufen 2 (b)")
    fig.update_yaxes(title_text="Haufen 1 (a)")
    return _base(fig, 380)


def build_grundy_map(n, g):
    """Grundy-Werte der Zellen mit Haufen <= n (n höchstens GRUNDY_MAP_MAX, damit die Figur klein bleibt)."""
    z = [row[: n + 1] for row in g[: n + 1]]
    fig = go.Figure(go.Heatmap(z=z, colorscale="Viridis", colorbar=dict(title="G", thickness=12), hovertemplate="G(%{y}, %{x}) = %{z}<extra></extra>"))
    fig.update_xaxes(title_text="Haufen 2 (b)")
    fig.update_yaxes(title_text="Haufen 1 (a)")
    return _base(fig, 380)


def build_row(d, y0, p, row):
    """G(x, y) − y über die Spalten des Fensters; die Vorperiode ist schattiert, die erste Periode umrandet."""
    ys = list(range(len(d)))
    fig = go.Figure(go.Scatter(x=ys, y=d, mode="lines", line=dict(color=C.COLOR_LINE, width=1.5), name=f"G({row}, y) − y", hovertemplate="y = %{x}: %{y}<extra></extra>"))
    if y0 is not None and p is not None:
        fig.add_vrect(x0=0, x1=y0, fillcolor="rgba(150,150,150,0.2)", line_width=0, annotation_text="Vorperiode", annotation_position="top left")
        fig.add_vrect(x0=y0, x1=min(y0 + p, len(d)), fillcolor="rgba(47,107,101,0.25)", line_width=0, annotation_text="eine Periode", annotation_position="top left")
    fig.update_xaxes(title_text="Spalte y")
    fig.update_yaxes(title_text=f"G({row}, y) − y")
    return _base(fig, 340)


def build_search(tbl):
    """Mittel der besuchten Stellungen je Ausgangsklasse: beide Zugreihenfolgen und alle erreichbaren (gleiche Zähleinheit, nicht die Formel)."""
    classes = [("P", "P-Starts"), ("N", "N-Starts")]
    fig = go.Figure()
    for o, color in (("gross", C.COLOR_P), ("klein", C.COLOR_BEATTY)):
        fig.add_trace(go.Bar(x=[lab for _, lab in classes], y=[tbl[c][o]["mean"] for c, _ in classes], name=S.ORDER_LABEL[o], marker_color=color,
                             hovertemplate="%{x}: %{y:.1f}<extra></extra>"))
    fig.add_trace(go.Bar(x=[lab for _, lab in classes], y=[tbl[c]["reach"]["mean"] for c, _ in classes], name="alle erreichbaren", marker_color=C.COLOR_OTHER,
                         hovertemplate="%{x}: %{y:.1f}<extra></extra>"))
    fig.update_layout(barmode="group")
    fig.update_yaxes(title_text="besuchte Stellungen (Mittel, a ≤ b)")
    return _base(fig, 340)


def build_variant(n, p, classic):
    """Stellungen mit a <= b: P der veränderten Regel (grün: auch Beatty-Paar, rot: kein Beatty-Paar) und Beatty-Paare, die in der Variante nicht P sind (offen)."""
    both = sorted(p & classic)
    only_p = sorted(p - classic)
    only_b = sorted(classic - p)
    fig = go.Figure()
    for pts, name, style in (
        (both, "P und in der Beatty-Vorhersage", dict(color=C.COLOR_P, size=8)),
        (only_p, "P, aber nicht in der Beatty-Vorhersage", dict(color=C.COLOR_BAD, size=8)),
        (only_b, "in der Beatty-Vorhersage, aber nicht P", dict(color="rgba(0,0,0,0)", size=11, line=dict(color=C.COLOR_BEATTY, width=2))),
    ):
        fig.add_trace(go.Scatter(x=[a for a, _ in pts], y=[b for _, b in pts], mode="markers", name=f"{name} ({len(pts)})", marker=style,
                                 hovertemplate="(%{x}, %{y})<extra></extra>"))
    fig.update_xaxes(title_text="kleinerer Haufen (a)", range=[-n * 0.02 - 1, n + n * 0.02 + 1])
    fig.update_yaxes(title_text="größerer Haufen (b)", range=[-n * 0.02 - 1, n + n * 0.02 + 1])
    return _base(fig, 400)
