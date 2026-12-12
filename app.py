import json
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="NutriLens - Theo dõi Dinh dưỡng & Sức khỏe AI",
    page_icon="🥦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        html, body,
        [data-testid="stAppViewContainer"],
        [data-testid="stApp"],
        [data-testid="stMain"],
        .main,
        .main .block-container,
        div[data-testid="stAppViewBlockContainer"] {
            background-color: #F3FDF7 !important;
            background: linear-gradient(180deg, #CFF7E2 0%, #F3FDF7 280px, #F3FDF7 100%) !important;
            max-width: 100% !important;
            width: 100% !important;
            min-width: 100% !important;
            padding: 0 !important;
            margin: 0 !important;
            border: none !important;
            box-shadow: none !important;
            overflow-x: hidden !important;
        }

        header[data-testid="stHeader"],
        [data-testid="stToolbar"],
        [data-testid="stDecoration"],
        [data-testid="stStatusWidget"],
        #MainMenu,
        footer {
            display: none !important;
        }

        div[data-testid="stComponentFrame"],
        div[data-testid="stComponentFrame"] > iframe,
        iframe {
            width: 100% !important;
            max-width: 100% !important;
            border: none !important;
            outline: none !important;
            box-shadow: none !important;
            background: transparent !important;
            display: block !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def load_gemini_keys() -> list[str]:
    keys: list[str] = []
    list_val = st.secrets.get("GEMINI_API_KEYS", None)
    if isinstance(list_val, (list, tuple)):
        for item in list_val:
            val = str(item).strip()
            if val and val not in keys and not val.startswith("YOUR_"):
                keys.append(val)
    for i in range(1, 31):
        val = str(st.secrets.get(f"GEMINI_API_KEY_{i}", "")).strip()
        if val and val not in keys and not val.startswith("YOUR_"):
            keys.append(val)
    single_val = str(st.secrets.get("GEMINI_API_KEY", "")).strip()
    if single_val and single_val not in keys and not single_val.startswith("YOUR_"):
        keys.append(single_val)
    return keys


def get_gemini_model() -> str:
    configured = str(st.secrets.get("GEMINI_MODEL", "")).strip()
    return configured if configured else "gemini-3.5-flash-lite"


def find_html_file() -> Path | None:
    base_dir = Path(__file__).parent
    preferred = [
        base_dir / "nutrilens_anti_cheat.html",
        base_dir / "nutrilens_fixed_v2.html",
        base_dir / "nutrilens_fixed_v4.html",
        base_dir / "nutrilens_fixed_v3.html",
        base_dir / "nutrilens_fixed.html",
        base_dir / "nutrilens_fixed_2.html",
        base_dir / "nutrilens-v10.html",
        base_dir / "nutrilens-v9.html",
        base_dir / "nutrilens-v8.html",
        base_dir / "nutrilens-v7.html",
        base_dir / "nutrilens-v6.html",
        base_dir / "nutrilens-v5.html",
        base_dir / "nutrilens-v4.html",
        base_dir / "nutrilens_fixed_v4.html",
        base_dir / "nutrilens_fixed_v3.html",
        base_dir / "nutrilens_fixed_v2.html",
    ]
    for p in preferred:
        if p.exists():
            return p
    html_files = sorted(base_dir.glob("*.html"))
    return html_files[0] if html_files else None


keys = load_gemini_keys()
model_name = get_gemini_model()
html_path = find_html_file()

if not html_path:
    st.error("Không tìm thấy file .html nào cùng thư mục với app.py.")
    st.stop()

html_content = html_path.read_text(encoding="utf-8")

html_content = html_content.replace("max-width: 480px;", "max-width: 100%;")
if "html, body" not in html_content:
    html_content = html_content.replace(
        "body {",
        "html, body { background: transparent !important; overflow-x: hidden !important; max-width: 100% !important; }\n        body {",
        1,
    )

inject_script = f"""<script>
window.__STREAMLIT_GEMINI_KEYS__ = {json.dumps(keys)};
window.__STREAMLIT_START_KEY_INDEX__ = 0;
window.__STREAMLIT_GEMINI_MODEL__ = {json.dumps(model_name)};
</script>"""

if "</head>" in html_content:
    html_content = html_content.replace("</head>", f"{inject_script}\n</head>", 1)
else:
    html_content = inject_script + "\n" + html_content

components.html(html_content, height=1120, scrolling=True)
