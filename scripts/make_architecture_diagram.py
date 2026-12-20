"""Write the system architecture diagram as a draw.io file and export it for the report.

    python scripts/make_architecture_diagram.py

Writes docs/figures/architecture.drawio (editable in draw.io / diagrams.net) and, when the draw.io desktop app is
installed, exports architecture.png (2x) and architecture.svg next to it. Every connection is an orthogonal line
with explicit waypoints along the gaps between boxes, so none crosses a box.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from html import escape
from pathlib import Path
from xml.sax.saxutils import quoteattr

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "figures"
FONT = "Segoe UI"
INK, MUTED = "#1f2430", "#5b6170"

cells: list[str] = []


def style(**kw) -> str:
    return ";".join(f"{k}={v}" for k, v in kw.items()) + ";"


def label(title: str | None = None, lines=(), title_size=13, size=11, color=MUTED) -> str:
    parts = [f'<b style="font-size:{title_size}px;color:{INK}">{escape(title)}</b>'] if title else []
    parts += [f'<span style="font-size:{size}px;color:{color}">{escape(l)}</span>' for l in lines]
    return "<br>".join(parts)


def node(cid, x, y, w, h, value, **st):
    base = dict(rounded=1, whiteSpace="wrap", html=1, fontFamily=FONT, fontColor=INK, arcSize=8)
    base.update(st)
    cells.append(f'<mxCell id="{cid}" value={quoteattr(value)} style="{style(**base)}" vertex="1" parent="1">'
                 f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')


def text(cid, x, y, w, h, value, size=11, color=MUTED, align="left", bold=False, italic=False):
    node(cid, x, y, w, h, escape(value).replace("\n", "<br>"), rounded=0, fillColor="none", strokeColor="none",
         align=align, verticalAlign="middle", fontSize=size, fontColor=color,
         fontStyle=(1 if bold else 0) | (2 if italic else 0))


def edge(cid, src, tgt, points=(), value="", both=False, dashed=False, color="#2d3340", exit=None, entry=None,
         label_offset=None):
    st = dict(edgeStyle="orthogonalEdgeStyle", rounded=0, html=1, endArrow="block", endFill=1, strokeWidth=1.6,
              strokeColor=color, fontFamily=FONT, fontSize=11, fontColor=color, labelBackgroundColor="#ffffff",
              startArrow="block" if both else "none", startFill=1 if both else 0, dashed=1 if dashed else 0)
    if exit:
        st.update(exitX=exit[0], exitY=exit[1], exitDx=0, exitDy=0)
    if entry:
        st.update(entryX=entry[0], entryY=entry[1], entryDx=0, entryDy=0)
    pts = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in points)
    off = f'<mxPoint x="{label_offset[0]}" y="{label_offset[1]}" as="offset"/>' if label_offset else ""
    cells.append(f'<mxCell id="{cid}" value={quoteattr(escape(value).replace(chr(10), "<br>"))} '
                 f'style="{style(**st)}" edge="1" parent="1" source="{src}" target="{tgt}">'
                 f'<mxGeometry relative="1" as="geometry"><Array as="points">{pts}</Array>{off}</mxGeometry>'
                 f'</mxCell>')


C = {  # fill, stroke
    "frontend": ("#e3edfb", "#4a78c2"), "backend": ("#f4f5f8", "#7b8190"), "part": ("#ffffff", "#a3a9b5"),
    "store": ("#fdf3d8", "#c79a1e"), "external": ("#f6f0fd", "#8a5cc7"), "offline": ("#eef7f1", "#4f9e6b"),
}
SHADOW = dict(shadow=1)

# ---- titles ----------------------------------------------------------------------------------------------------
text("title", 20, 10, 1200, 34, "Visual-to-Soundtrack — system architecture", size=24, color=INK, bold=True)
text("subtitle", 20, 46, 1500, 24, "Online: four containers started by one Docker Compose command, images on "
     "Docker Hub. Offline: data mining and index building, whose results ship inside the backend image.", size=13)

# ---- Docker Compose boundary ------------------------------------------------------------------------------------
node("compose", 140, 96, 1100, 664, "", fillColor="#fbfcfd", strokeColor="#9aa0ad", dashed=1, dashPattern="8 6",
     arcSize=3, strokeWidth=1.5)
text("compose_t", 156, 102, 900, 24, "Docker Compose — one internal network; only the frontend is published "
     "(127.0.0.1:8080)", size=12, italic=True)

node("user", 34, 370, 72, 92, label("User", ["web browser"], title_size=13, size=11), shape="actor",
     fillColor=C["frontend"][0], strokeColor=C["frontend"][1], verticalLabelPosition="bottom", verticalAlign="top",
     labelPosition="center", align="center")

node("frontend", 166, 214, 206, 400, label("frontend", ["nginx + React", "(Vite, TypeScript)", "", "Studio",
                                                      "image and brief, emotion", "map, matches, agent note,",
                                                      "tool timeline, export", "", "License assistant",
                                                      "Saved projects"], title_size=15, size=12),
     fillColor=C["frontend"][0], strokeColor=C["frontend"][1], strokeWidth=1.6, **SHADOW)

# backend container and parts
node("backend", 400, 150, 600, 590, "", fillColor=C["backend"][0], strokeColor=C["backend"][1], arcSize=3,
     strokeWidth=1.6, **SHADOW)
text("backend_t", 400, 158, 600, 26, "backend — FastAPI (Python)", size=16, color=INK, align="center", bold=True)
text("backend_s", 400, 186, 600, 40, "documented endpoints (/docs): /api/predict · /api/qa · /api/agent\n"
     "/api/projects (upload, target) · /api/tracks · /api/health", size=11, align="center")

P = dict(fillColor=C["part"][0], strokeColor=C["part"][1], strokeWidth=1.3)
node("agent", 420, 240, 262, 210, label("Agent (LangGraph)", ["plans the steps of a request", "and calls four tools:",
                                                              "", "• recommend_music — prediction",
                                                              "• search_license_knowledge",
                                                              "\u00a0\u00a0\u00a0— retrieval",
                                                              "• save_project — action", "• create_video — action"],
                                        title_size=14, size=12), align="left", spacingLeft=14,
     verticalAlign="top", spacingTop=14, fillColor="#ffffff", strokeColor="#6d8fd6", strokeWidth=1.6)
node("image", 728, 240, 252, 100, label("Image analysis", ["image + words → weighted", "mood words → target emotion"],
                                        size=12), **P)
node("model", 728, 378, 252, 140, label("Data mining model", ["served at /api/predict",
                                                              "eGeMAPS + MERT (856 features)",
                                                              "Ridge → valence · SVR → arousal",
                                                              "37 catalog tracks"], size=12), **P)
node("rag", 420, 560, 262, 150, label("RAG pipeline", ["licence-aware retrieval (top 5)", "→ answer citing passages",
                                                       "+ the app's export rules", "(also /api/qa directly)"],
                                      size=12), **P)
node("media", 728, 610, 252, 100, label("Media", ["FFmpeg: image + excerpt → MP4,", "end credit, attribution file"],
                                        size=12), **P)

# stores
S = dict(shape="cylinder3", boundedLbl=1, backgroundOutline=1, size=14, fillColor=C["store"][0],
         strokeColor=C["store"][1], strokeWidth=1.6, rounded=0, **SHADOW)
node("mongo", 1046, 240, 170, 230, label("MongoDB", ["projects", "agent_runs", "predictions", "qa_logs"],
                                         title_size=14, size=12), **S)
node("volume", 1046, 500, 170, 96, label("media volume", ["images, MP4s, credits"], title_size=13, size=11), **S)
node("qdrant", 1046, 616, 170, 110, label("Qdrant", ["245 CC licence", "chunks, 768-d"], title_size=14, size=12), **S)

# external hosted APIs
node("llm", 1276, 150, 300, 430, "", fillColor=C["external"][0], strokeColor=C["external"][1], dashed=1,
     dashPattern="8 6", arcSize=4, strokeWidth=1.5)
text("llm_t", 1276, 158, 300, 26, "Hosted LLM APIs", size=16, color=INK, align="center", bold=True)
text("llm_s", 1276, 184, 300, 20, "outside Docker", size=11, align="center", italic=True)
E = dict(fillColor="#ffffff", strokeColor=C["external"][1], strokeWidth=1.4, **SHADOW)
node("deepseek", 1296, 216, 260, 96, label("DeepSeek API", ["deepseek-flash: default chat,",
                                                            "image reading, tool calls"], size=12), **E)
node("gemini", 1296, 352, 260, 118, label("Gemini API", ["gemini-3.5-flash-lite: fallback",
                                                         "and Gemini-only setup",
                                                         "gemini-embedding-001: queries"], size=12), **E)
node("openrouter", 1296, 506, 260, 52, label("OpenRouter (optional)", title_size=13), **E)

# ---- connections ------------------------------------------------------------------------------------------------
edge("e_user", "user", "frontend", both=True, exit=(1, 0.5), entry=(0, 0.505))
edge("e_api", "frontend", "backend", both=True, value="/api", exit=(1, 0.515), entry=(0, 0.4576),
     label_offset=(0, -16))
edge("e_target", "image", "agent", value="target", exit=(0, 0.5), entry=(1, 0.238),
     label_offset=(0, -14))
edge("e_predict", "agent", "model", value="HTTP", exit=(1, 0.857), entry=(0, 0.3), label_offset=(0, -14))
edge("e_retrieve", "agent", "rag", value="retrieval", exit=(0.5, 1), entry=(0.5, 0))
edge("e_video", "agent", "media", points=[(705, 440), (705, 562), (854, 562)], value="video",
     exit=(1, 0.952), entry=(0.5, 0))
edge("e_save", "agent", "mongo", value="save · requests, tool calls, replies logged", exit=(1, 0.567),
     entry=(0, 0.517))
edge("e_files", "media", "volume", points=[(1018, 660), (1018, 548)], value="files", exit=(1, 0.5),
     entry=(0, 0.5))
edge("e_vector", "rag", "qdrant", points=[(500, 751), (1030, 751), (1030, 690)], value="vector search",
     exit=(0.3, 1), entry=(0, 0.67))
edge("e_llm", "backend", "llm", both=True, value="chat model: image reading, agent steps,\ncited answers · Gemini: query embeddings",
     exit=(1, 0.085), entry=(0, 0.116))
edge("e_fallback", "deepseek", "gemini", value="fallback", dashed=True, exit=(0.5, 1), entry=(0.5, 0),
     color=C["external"][1])

# ---- offline ----------------------------------------------------------------------------------------------------
node("offline", 20, 800, 1556, 170, "", fillColor=C["offline"][0], strokeColor=C["offline"][1], dashed=1,
     dashPattern="8 6", arcSize=6, strokeWidth=1.5)
text("offline_t", 40, 806, 600, 26, "Offline — not part of the running app", size=15, color=INK, bold=True)
O = dict(fillColor="#ffffff", strokeColor=C["offline"][1], strokeWidth=1.4)
node("deam", 44, 842, 280, 100, label("DEAM: 1,744 clips", ["audio + human valence/arousal", "ratings; split by artist"],
                                      size=12), **O)
node("features", 374, 842, 280, 100, label("Feature extraction", ["openSMILE eGeMAPS (88)",
                                                                  "MERT-v1-95M layer 7 (768)"], size=12), **O)
node("notebook", 704, 842, 380, 100, label("Notebook (Task 2a, 2b)", ["EDA: quality, Spearman, K-Means;",
                                                                      "3 algorithms × 3 feature sets, grouped CV",
                                                                      "→ test → retrain → model.joblib"], size=12), **O)
node("index", 1134, 842, 420, 100, label("Catalog features, RAG index", ["37 CC tracks → same features → catalog.json",
                                                                        "14 CC pages → chunks → Gemini embeddings"],
                                         size=12), **O)
edge("e_o1", "deam", "features")
edge("e_o2", "features", "notebook")
edge("e_o3", "notebook", "backend", points=[(894, 780)], dashed=True, color=C["offline"][1], exit=(0.5, 0),
     entry=(0.82, 1))
edge("e_o4", "index", "backend", points=[(1344, 780), (950, 780)], dashed=True, color=C["offline"][1],
     value="model, catalog features and RAG vectors ship in the backend image", exit=(0.5, 0), entry=(0.917, 1),
     label_offset=(0, -12))

text("caption", 20, 980, 1556, 62, "A soundtrack request: the user uploads an image and a brief; the hosted chat "
     "model reads the image into weighted mood words, which give the target valence and arousal, saved with the "
     "project for the agent. The agent plans "
     "the steps: the prediction tool calls /api/predict over HTTP for the eligible catalog tracks, the retrieval tool "
     "looks up each licence among the picks, and the save action stores the result; a track the user chooses is "
     "rendered by the video action. Requests, tool calls, predictions and replies are kept in MongoDB. If the default "
     "chat model fails before any action has run, the request goes to the fallback model; after a save or an export, "
     "the reply is written from the results already obtained.", size=12, color=INK)

XML = ('<mxfile host="visual-to-soundtrack"><diagram id="architecture" name="Architecture">'
       '<mxGraphModel dx="1600" dy="1060" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
       'fold="1" page="0" pageScale="1" pageWidth="1600" pageHeight="1060" math="0" shadow="0"><root>'
       '<mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + "</root></mxGraphModel></diagram></mxfile>")


def drawio_exe() -> str | None:
    for cand in (shutil.which("draw.io"), os.path.expandvars(r"%LOCALAPPDATA%\Programs\draw.io\draw.io.exe"),
                 r"C:\Program Files\draw.io\draw.io.exe"):
        if cand and Path(cand).is_file():
            return cand
    return None


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    src = OUT / "architecture.drawio"
    src.write_text(XML, encoding="utf-8", newline="\n")
    exe = drawio_exe()
    if exe is None:
        print("wrote", src, "(install draw.io desktop to export PNG/SVG)")
        return
    for fmt, extra in (("png", ["--scale", "2"]), ("svg", [])):
        subprocess.run([exe, "--export", "--format", fmt, *extra, "--border", "16", "--output",
                        str(OUT / f"architecture.{fmt}"), str(src)], check=True, capture_output=True)
    print("wrote", src, "and architecture.png / .svg")


if __name__ == "__main__":
    main()
