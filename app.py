import streamlit as st
from rembg import remove
from PIL import Image, ImageFilter, ImageEnhance, ImageOps
import io
import numpy as np

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Background Remover",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* Dark background */
.stApp { background: #0d0d1a; color: #e8eaf6; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: #16182a !important;
    border-right: 1px solid #2e3158;
}
[data-testid="stSidebar"] * { color: #e8eaf6 !important; }

/* Buttons */
.stButton > button {
    width: 100%;
    background: linear-gradient(135deg, #7c6bff, #5a4be0) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 14px !important;
    font-size: 1rem !important;
    font-weight: 700 !important;
    transition: opacity .2s !important;
}
.stButton > button:hover { opacity: 0.88 !important; }

/* Download button */
.stDownloadButton > button {
    background: linear-gradient(135deg, #00d4aa, #0099aa) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    width: 100%;
    padding: 12px !important;
}

/* Radio buttons */
.stRadio > label { color: #8890b8 !important; font-size: .78rem; text-transform: uppercase; letter-spacing: .06em; }
.stRadio div[role="radiogroup"] { gap: 8px; }

/* File uploader */
[data-testid="stFileUploader"] {
    background: #1e2138;
    border: 2px dashed #2e3158;
    border-radius: 12px;
    padding: 10px;
}
[data-testid="stFileUploader"]:hover { border-color: #7c6bff; }

/* Image display */
[data-testid="stImage"] img {
    border-radius: 14px;
    border: 1px solid #2e3158;
}

/* Title gradient */
.title-gradient {
    background: linear-gradient(135deg, #7c6bff, #00d4aa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 2.2rem;
    font-weight: 800;
    margin-bottom: 0;
}
.subtitle { color: #8890b8; font-size: .92rem; margin-top: 2px; }

/* Cards */
.card {
    background: #1e2138;
    border: 1px solid #2e3158;
    border-radius: 14px;
    padding: 18px;
    margin-bottom: 12px;
}
.card-title {
    font-size: .72rem;
    text-transform: uppercase;
    letter-spacing: .08em;
    color: #8890b8;
    margin-bottom: 10px;
    font-weight: 600;
}

/* Checker pattern for transparent result */
.checker-bg {
    background-image:
        linear-gradient(45deg,#2a2a3e 25%,transparent 25%),
        linear-gradient(-45deg,#2a2a3e 25%,transparent 25%),
        linear-gradient(45deg,transparent 75%,#2a2a3e 75%),
        linear-gradient(-45deg,transparent 75%,#2a2a3e 75%);
    background-size:20px 20px;
    background-position:0 0,0 10px,10px -10px,-10px 0px;
    border-radius:14px;
    padding:10px;
}

/* Spinner */
.stSpinner > div { border-top-color: #7c6bff !important; }

/* Hide Streamlit branding */
#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ── Style helpers ──────────────────────────────────────────────────────────────
def apply_style(img_rgba: Image.Image, style: str) -> Image.Image:
    r, g, b, a = img_rgba.split()
    rgb = Image.merge("RGB", (r, g, b))

    if style == "None":
        styled = rgb
    elif style == "🌸 Anime":
        styled = ImageEnhance.Color(rgb).enhance(2.0)
        styled = styled.filter(ImageFilter.SMOOTH_MORE)
        styled = ImageOps.posterize(styled, 4)
    elif style == "🖌️ Oil Paint":
        styled = rgb.filter(ImageFilter.GaussianBlur(radius=1.2))
        styled = ImageEnhance.Color(styled).enhance(1.8)
        styled = ImageEnhance.Contrast(styled).enhance(1.5)
        styled = styled.filter(ImageFilter.SHARPEN)
    elif style == "✏️ Sketch":
        grey = rgb.convert("L")
        edges = grey.filter(ImageFilter.FIND_EDGES)
        styled = ImageOps.invert(edges).convert("RGB")
    elif style == "💜 Neon":
        inverted = ImageOps.invert(rgb)
        styled = ImageEnhance.Color(inverted).enhance(3.0)
        styled = ImageEnhance.Brightness(styled).enhance(1.4)
        styled = styled.filter(ImageFilter.SHARPEN)
    elif style == "📷 Vintage":
        styled = ImageEnhance.Color(rgb).enhance(0.4)
        styled = ImageEnhance.Contrast(styled).enhance(1.2)
        r2, g2, b2 = styled.split()
        r2 = r2.point(lambda i: min(255, i + 30))
        b2 = b2.point(lambda i: max(0, i - 20))
        styled = Image.merge("RGB", (r2, g2, b2))
    elif style == "🤖 Cyberpunk":
        styled = ImageEnhance.Color(rgb).enhance(2.5)
        r2, g2, b2 = styled.split()
        r2 = r2.point(lambda i: min(255, int(i * 1.1)))
        b2 = b2.point(lambda i: min(255, int(i * 1.3)))
        styled = Image.merge("RGB", (r2, g2, b2))
        styled = ImageEnhance.Contrast(styled).enhance(1.6)
    else:
        styled = rgb

    out = styled.convert("RGBA")
    out.putalpha(a)
    return out


def make_gradient(size):
    arr = np.zeros((size[1], size[0], 4), dtype=np.uint8)
    for y in range(size[1]):
        t = y / size[1]
        arr[y, :] = [int(t*138), int(128-t*128), int(128+t*72), 255]
    return Image.fromarray(arr, "RGBA")


def composite(fg_rgba, bg_type, bg_color_hex, bg_pil):
    size = fg_rgba.size
    alpha = fg_rgba.split()[3]

    if bg_type == "Transparent":
        return fg_rgba
    elif bg_type == "Solid Color":
        h = bg_color_hex.lstrip("#")
        rv, gv, bv = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
        bg = Image.new("RGBA", size, (rv, gv, bv, 255))
        bg.paste(fg_rgba, mask=alpha)
        return bg
    elif bg_type == "Gradient":
        bg = make_gradient(size)
        bg.paste(fg_rgba, mask=alpha)
        return bg
    elif bg_type == "Custom Image" and bg_pil is not None:
        bg = bg_pil.convert("RGBA").resize(size, Image.LANCZOS)
        bg.paste(fg_rgba, mask=alpha)
        return bg
    return fg_rgba


def to_download_bytes(img: Image.Image, fmt="PNG") -> bytes:
    buf = io.BytesIO()
    img.save(buf, format=fmt, quality=95)
    return buf.getvalue()


# ── UI ─────────────────────────────────────────────────────────────────────────
st.markdown('<p class="title-gradient">✨ AI Background Studio</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Remove backgrounds · Apply AI styles · Swap backgrounds — 100% free & online</p>', unsafe_allow_html=True)
st.markdown("---")

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 📁 Upload Image")
    uploaded = st.file_uploader(
        "Drag or click to upload",
        type=["png","jpg","jpeg","webp","bmp"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("### 🎨 AI Style")
    style = st.radio(
        "style",
        ["None","🌸 Anime","🖌️ Oil Paint","✏️ Sketch","💜 Neon","📷 Vintage","🤖 Cyberpunk"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("### 🌄 Background")
    bg_type = st.radio(
        "Background type",
        ["Transparent","Solid Color","Gradient","Custom Image"],
        label_visibility="collapsed"
    )

    bg_color = "#ffffff"
    bg_pil = None

    if bg_type == "Solid Color":
        bg_color = st.color_picker("Pick a color", "#ffffff")

    if bg_type == "Custom Image":
        bg_file = st.file_uploader("Upload background image", type=["png","jpg","jpeg","webp"], key="bg")
        if bg_file:
            bg_pil = Image.open(bg_file)

    st.markdown("---")
    process = st.button("✨ Process Image")


# ── Main canvas ────────────────────────────────────────────────────────────────
col1, col2 = st.columns(2, gap="large")

with col1:
    st.markdown('<div class="card-title">📷 Original</div>', unsafe_allow_html=True)
    if uploaded:
        orig = Image.open(uploaded).convert("RGBA")
        st.image(orig, use_container_width=True)
    else:
        st.markdown("""
        <div style="background:#1e2138;border:2px dashed #2e3158;border-radius:14px;
                    padding:60px 20px;text-align:center;color:#8890b8;">
            <div style="font-size:3rem;opacity:.4;">🖼️</div>
            <p style="margin-top:10px;">Upload an image from the sidebar</p>
        </div>
        """, unsafe_allow_html=True)

with col2:
    st.markdown('<div class="card-title">✨ Result</div>', unsafe_allow_html=True)

    if process and uploaded:
        with st.spinner("🤖 AI is processing your image..."):
            try:
                # Read bytes
                uploaded.seek(0)
                raw = uploaded.read()

                # 1. Remove background
                removed = remove(raw)
                fg = Image.open(io.BytesIO(removed)).convert("RGBA")

                # 2. Apply style
                fg = apply_style(fg, style)

                # 3. Composite background
                result = composite(fg, bg_type, bg_color, bg_pil)

                # Store in session
                st.session_state["result"] = result
                st.session_state["bg_type"] = bg_type
                st.success("✅ Done!")

            except Exception as e:
                st.error(f"❌ Error: {e}")

    if "result" in st.session_state:
        res = st.session_state["result"]
        bg_t = st.session_state.get("bg_type","Transparent")

        # Show with checker if transparent
        if bg_t == "Transparent":
            st.markdown('<div class="checker-bg">', unsafe_allow_html=True)
        st.image(res, use_container_width=True)
        if bg_t == "Transparent":
            st.markdown('</div>', unsafe_allow_html=True)

        # Download button
        fmt = "PNG"
        mime = "image/png"
        dl_bytes = to_download_bytes(res, fmt)
        st.download_button(
            label="⬇️ Download Result",
            data=dl_bytes,
            file_name=f"result.{fmt.lower()}",
            mime=mime,
            use_container_width=True
        )
    else:
        st.markdown("""
        <div style="background:#1e2138;border:2px dashed #2e3158;border-radius:14px;
                    padding:60px 20px;text-align:center;color:#8890b8;">
            <div style="font-size:3rem;opacity:.4;">🎭</div>
            <p style="margin-top:10px;">Your result will appear here</p>
        </div>
        """, unsafe_allow_html=True)

# ── How-to footer ──────────────────────────────────────────────────────────────
st.markdown("---")
with st.expander("ℹ️ How to use"):
    st.markdown("""
    1. **Upload** your photo from the sidebar (PNG, JPG, WEBP)
    2. Pick an **AI Style** to transform the subject
    3. Choose a **Background** — transparent, color, gradient or your own image
    4. Click **✨ Process Image**
    5. **Download** the result as PNG
    """)
