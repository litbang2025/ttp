import streamlit as st
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
import io
import random
import string
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader


# ------------------ CONFIG DASAR ------------------ #
st.set_page_config(page_title="🧩 Puzzle Generator", layout="wide")

# ------------------ SIDEBAR ------------------ #
with st.sidebar:
    st.image("https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEgJJaAl7gbH1QJiq7ETMO0Vv1fTFYYXE2TVXvI7fhtaWhxWAiNMPgNTyMEx7rRTbPPiC7MXtya_Xpag-2Ez6rGZxJUTAK2H7zaXsysFCNdNj4efwRe0BgRSstyriuqjkLK9uWOmZOeski78t1y_-COd15Vd9f2iKzdQmw4xdYG4C6qplsdKpmEX8RTu0kz7/s320/avatar14-fotor-20250806105116.png", width=80)
    st.markdown("## 📘 Petunjuk")
    st.info("1. Unggah file CSV\n2. Pilih tab Puzzle\n3. Klik tombol Generate")

    grid_size = st.slider("Ukuran Grid", 10, 25, 20)
    font_size = st.slider("Ukuran Font", 12, 24, 16)
    cell_size = st.slider("Ukuran Sel", 30, 60, 40)
    show_answer = st.checkbox("🔓 Tampilkan Kunci Jawaban", value=False)
    dark_mode = st.toggle("🌗 Mode Gelap")

    st.markdown("---")
    st.markdown("Created with ❤️ by Ahmad")

img_size = grid_size * cell_size

# ------------------ HEADER ------------------ #
st.title("🧩 Puzzle Generator Free")

col1, col2 = st.columns(2)
with col1:
    uploaded_file = st.file_uploader("📤 Unggah file soal (CSV)", type=["csv"])
with col2:
    bg_file = st.file_uploader("🖼️ Background Puzzle (Opsional)", type=["jpg", "jpeg", "png"])

judul = st.text_input("📌 Judul Puzzle untuk PDF", value="Puzzle Sekolah")
generate = st.button("🔁 Generate Puzzle")

tab1, tab2 = st.tabs(["🧩 Teka-Teki Silang", "🔍 Word Search"])

# ------------------ FONT & BACKGROUND ------------------ #
def generate_font(size=14):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except:
        return ImageFont.load_default()

def draw_grid_background(bg_file):
    if bg_file:
        bg = Image.open(bg_file).convert("RGB").resize((img_size, img_size))
        return bg.copy()
    else:
        bg_color = "#222" if dark_mode else "#fafafa"
        grid_color = "#555" if dark_mode else "#ddd"
        bg = Image.new("RGB", (img_size, img_size), bg_color)
        draw = ImageDraw.Draw(bg)
        for x in range(0, img_size, cell_size):
            draw.line((x, 0, x, img_size), fill=grid_color)
        for y in range(0, img_size, cell_size):
            draw.line((0, y, img_size, y), fill=grid_color)
        return bg

# ------------------ PDF EXPORT ------------------ #
def export_to_pdf(title, img_bytes, filename="puzzle.pdf"):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(width/2, height - 50, title)
    c.drawImage(Image.open(io.BytesIO(img_bytes)), 50, 200, width=500, preserveAspectRatio=True, mask='auto')
    c.save()
    buffer.seek(0)
    return buffer

# ------------------ LOGIKA PENEMPATAN KATA ------------------ #
def place_word(word, direction, row, col, grid, grid_size):
    word = word.upper()
    if direction == 'Mendatar':
        if col + len(word) > grid_size:
            return False
        for i in range(len(word)):
            if grid[row][col + i] not in ('', word[i]):
                return False
        for i in range(len(word)):
            grid[row][col + i] = word[i]
        return True
    elif direction == 'Menurun':
        if row + len(word) > grid_size:
            return False
        for i in range(len(word)):
            if grid[row + i][col] not in ('', word[i]):
                return False
        for i in range(len(word)):
            grid[row + i][col] = word[i]
        return True
    return False

# ------------------ WORD SEARCH LOGIC ------------------ #
def generate_wordsearch_grid(words, size=15):
    grid = [['' for _ in range(size)] for _ in range(size)]
    directions = [(0,1), (1,0), (1,1), (-1,1), (0,-1), (-1,0), (-1,-1), (1,-1)]

    for word in words:
        word = word.upper()
        placed = False
        attempts = 0
        while not placed and attempts < 100:
            dir = random.choice(directions)
            row = random.randint(0, size - 1)
            col = random.randint(0, size - 1)
            end_row = row + dir[0]*len(word)
            end_col = col + dir[1]*len(word)

            if 0 <= end_row < size and 0 <= end_col < size:
                conflict = False
                for i in range(len(word)):
                    r = row + dir[0]*i
                    c = col + dir[1]*i
                    if grid[r][c] not in ('', word[i]):
                        conflict = True
                        break
                if not conflict:
                    for i in range(len(word)):
                        r = row + dir[0]*i
                        c = col + dir[1]*i
                        grid[r][c] = word[i]
                    placed = True
            attempts += 1

    for i in range(size):
        for j in range(size):
            if grid[i][j] == '':
                grid[i][j] = random.choice(string.ascii_uppercase)
    return grid

def draw_wordsearch(grid):
    size = len(grid)
    bg_color = "#222" if dark_mode else "#fff"
    text_color = "#fff" if dark_mode else "#000"
    grid_line = "#999" if not dark_mode else "#555"

    img = Image.new("RGB", (size * cell_size, size * cell_size), bg_color)
    draw = ImageDraw.Draw(img)
    font = generate_font(font_size)

    for i in range(size):
        for j in range(size):
            x = j * cell_size
            y = i * cell_size
            draw.rectangle([x, y, x + cell_size, y + cell_size], outline=grid_line, fill=None)
            bbox = draw.textbbox((0, 0), grid[i][j], font=font)
            w = bbox[2] - bbox[0]
            h = bbox[3] - bbox[1]
            draw.text((x + (cell_size - w) / 2, y + (cell_size - h) / 2), grid[i][j], font=font, fill=text_color)

    return img

# ------------------ PROSES ------------------ #
# [kode proses utama tetap, akan lanjut di bagian berikutnya jika diminta]

# ------------------ PROSES ------------------ #
if uploaded_file and (generate or "generated" not in st.session_state):
    try:
        df = pd.read_csv(uploaded_file)
        if not set(["Pertanyaan", "Jawaban", "Arah"]).issubset(df.columns):
            st.error("❌ Kolom wajib: Pertanyaan, Jawaban, Arah")
            st.stop()

        st.success("✅ File berhasil dimuat!")

        st.markdown("### 📋 Pratinjau Soal")
        st.dataframe(df.head())

        with st.spinner("🔄 Membuat Puzzle..."):
            # === Proses TTS ===
            grid = [['' for _ in range(grid_size)] for _ in range(grid_size)]
            cell_marks = [['' for _ in range(grid_size)] for _ in range(grid_size)]
            answer_positions = []

            for idx, row in df.iterrows():
                placed = False
                attempts = 0
                arah = row['Arah'].strip().capitalize()
                while not placed and attempts < 100:
                    r = random.randint(0, grid_size - 1)
                    c = random.randint(0, grid_size - 1)
                    if place_word(row['Jawaban'], arah, r, c, grid, grid_size):
                        answer_positions.append((idx + 1, r, c, arah, row['Jawaban']))
                        cell_marks[r][c] = str(idx + 1)
                        placed = True
                    attempts += 1

            # === TAB TTS ===
            with tab1:
                img = draw_grid_background(bg_file)
                draw = ImageDraw.Draw(img)
                font = generate_font(font_size)

                for i in range(grid_size):
                    for j in range(grid_size):
                        x = j * cell_size
                        y = i * cell_size
                        if grid[i][j] == '':
                            draw.rectangle([x, y, x + cell_size, y + cell_size], fill="#e0e0e0", outline="#ccc")
                        else:
                            draw.rectangle([x, y, x + cell_size, y + cell_size], fill=None, outline="black")
                        if cell_marks[i][j] != '':
                            draw.text((x + 3, y + 2), cell_marks[i][j], font=font, fill="black")

                st.image(img, caption="🧩 Teka-Teki Silang", use_container_width=True)

                st.markdown("### 📝 Petunjuk Soal")
                mendatar, menurun = [], []
                for idx, row in df.iterrows():
                    nomor = idx + 1
                    arah = row['Arah'].strip().capitalize()
                    soal = f"**{nomor}.** {row['Pertanyaan']}"
                    if arah == "Mendatar":
                        mendatar.append(soal)
                    elif arah == "Menurun":
                        menurun.append(soal)

                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("#### ➡️ Mendatar")
                    for soal in mendatar:
                        st.markdown(soal)
                with col2:
                    st.markdown("#### ⬇️ Menurun")
                    for soal in menurun:
                        st.markdown(soal)

                if show_answer:
                    st.markdown("### 🔑 Kunci Jawaban")
                    for no, r, c, arah, ans in answer_positions:
                        st.markdown(f"**{no}.** ({arah}) — {ans.upper()}")

                buf = io.BytesIO()
                img.save(buf, format="PNG")
                st.download_button("📥 Unduh Gambar TTS", buf.getvalue(), file_name="puzzle_tts.png", mime="image/png")

                from reportlab.lib.utils import ImageReader

                # PDF TTS
                pdf_buf = io.BytesIO()
                c = canvas.Canvas(pdf_buf, pagesize=A4)
                width, height = A4
                c.setFont("Helvetica-Bold", 16)
                c.drawCentredString(width / 2, height - 50, f"{judul} - Teka-Teki Silang")
                img_io = ImageReader(io.BytesIO(buf.getvalue()))
                c.drawImage(img_io, 50, 200, width=500, preserveAspectRatio=True, mask='auto')
                c.save()
                pdf_buf.seek(0)
                st.download_button("📄 Unduh PDF TTS", pdf_buf.getvalue(), file_name="tts_puzzle.pdf", mime="application/pdf")

            # === TAB WORD SEARCH ===
            with tab2:
                st.markdown("### 🔍 Word Search Puzzle")
                word_list = df['Jawaban'].dropna().astype(str).str.upper().unique().tolist()
                ws_grid = generate_wordsearch_grid(word_list, size=grid_size)
                ws_img = draw_wordsearch(ws_grid)

                st.image(ws_img, caption="🔤 Word Search", use_container_width=True)

                with st.expander("📌 Daftar Kata"):
                    st.markdown(", ".join(word_list))

                ws_buf = io.BytesIO()
                ws_img.save(ws_buf, format="PNG")
                st.download_button("📥 Unduh Word Search", ws_buf.getvalue(), file_name="word_search.png", mime="image/png")

                # PDF Word Search
                ws_pdf_buf = io.BytesIO()
                c = canvas.Canvas(ws_pdf_buf, pagesize=A4)
                width, height = A4
                c.setFont("Helvetica-Bold", 16)
                c.drawCentredString(width / 2, height - 50, f"{judul} - Word Search")
                img_io2 = ImageReader(io.BytesIO(ws_buf.getvalue()))
                c.drawImage(img_io2, 50, 200, width=500, preserveAspectRatio=True, mask='auto')
                c.save()
                ws_pdf_buf.seek(0)
                st.download_button("📄 Unduh PDF Word Search", ws_pdf_buf.getvalue(), file_name="wordsearch_puzzle.pdf", mime="application/pdf")

        st.session_state.generated = True

    except Exception as e:
        st.error(f"⚠️ Terjadi kesalahan: {e}")
