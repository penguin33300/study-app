import streamlit as st
import pandas as pd
import sqlite3
import datetime
import base64
import os

# --- ページ設定 ---
st.set_page_config(
    page_title="Study Pro",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 定数設定 ---
DB_FILE = 'study_app.db'
BG_FILE = 'custom_background_image'
THEME_FILE = 'theme_config.txt'

# --- データベース設定 & 関数 ---
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS study_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            book_name TEXT,
            start_page INTEGER,
            end_page INTEGER,
            pages_done INTEGER,
            memo TEXT
        )
    ''')
    try:
        c.execute("SELECT memo FROM study_logs LIMIT 1")
    except sqlite3.OperationalError:
        c.execute('ALTER TABLE study_logs ADD COLUMN memo TEXT')
        conn.commit()

    c.execute('''
        CREATE TABLE IF NOT EXISTS books (
            book_name TEXT PRIMARY KEY,
            total_pages INTEGER
        )
    ''')
    conn.commit()
    conn.close()

def get_connection():
    return sqlite3.connect(DB_FILE)

init_db()

# --- テーマ管理関数 ---
def save_theme(mode, value, text_color='#ffffff', shadow_color='rgba(0,0,0,0.8)'):
    with open(THEME_FILE, 'w') as f:
        f.write(f"{mode},{value},{text_color},{shadow_color}")

def load_theme():
    if not os.path.exists(THEME_FILE):
        return 'default', '', '#ffffff', 'rgba(0,0,0,0.8)'
    try:
        with open(THEME_FILE, 'r') as f:
            content = f.read().strip().split(',')
            if len(content) >= 4:
                return content[0], content[1], content[2], content[3]
            elif len(content) >= 2:
                return content[0], content[1], '#ffffff', 'rgba(0,0,0,0.8)'
    except:
        pass
    return 'default', '', '#ffffff', 'rgba(0,0,0,0.8)'

# --- ストリーク計算関数 ---
def calculate_streak(df):
    if df.empty: return 0
    dates = pd.to_datetime(df['date']).dt.date.unique()
    dates = sorted(dates, reverse=True)
    if not dates: return 0
    today = datetime.date.today()
    yesterday = today - datetime.timedelta(days=1)
    if dates[0] != today and dates[0] != yesterday: return 0
    streak = 1
    for i in range(len(dates) - 1):
        if (dates[i] - dates[i+1]).days == 1: streak += 1
        else: break
    return streak

# --- セッションステート初期化 ---
if 'daily_plans' not in st.session_state:
    st.session_state.daily_plans = []

# =========================================================
# サイドバー (ここに「本追加」を戻しました)
# =========================================================
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2232/2232688.png", width=50)
    st.title("Study Pro")
    
    st.write("")
    page = st.radio("Menu", ["🏠 Dashboard", "⚙️ Settings"], label_visibility="collapsed")
    
    st.write("---")
    
    # ▼▼▼ 復活！サイドバーでの本追加 ▼▼▼
    with st.expander("➕ Add New Book"):
        new_book = st.text_input("Title")
        new_total = st.number_input("Pages", min_value=1, value=100)
        
        if st.button("Register", use_container_width=True):
            if new_book:
                conn = get_connection()
                try:
                    conn.execute('INSERT INTO books (book_name, total_pages) VALUES (?, ?)', 
                                 (new_book, new_total))
                    conn.commit()
                    st.success(f"Added: {new_book}")
                    st.rerun()
                except sqlite3.IntegrityError:
                    st.error("Already registered.")
                finally:
                    conn.close()
    
    st.write("---")
    
    with st.expander("🎧 BGM Player"):
        bgm_option = st.selectbox(
            "Select Music", 
            ["OFF", "Lo-Fi Girl", "Classical", "Rain Sounds", "Custom URL"]
        )
        if bgm_option == "Lo-Fi Girl":
            st.video("https://www.youtube.com/watch?v=jfKfPfyJRdk")
        elif bgm_option == "Classical":
            st.video("https://www.youtube.com/watch?v=Rb0UmrCXxVA")
        elif bgm_option == "Rain Sounds":
            st.video("https://www.youtube.com/watch?v=mPZkdNFkNps")
        elif bgm_option == "Custom URL":
            c_url = st.text_input("URL")
            if c_url: st.video(c_url)
    
    st.write("---")
    st.caption("Ultimate Learning Manager")


# =========================================================
# テーマ設定とCSS生成
# =========================================================
current_mode, current_value, text_color, shadow_color = load_theme()
background_css = ""

if current_mode == 'default':
    background_css = "background: linear-gradient(135deg, #0f2027 0%, #203a43 50%, #2c5364 100%);"
elif current_mode == 'image':
    if os.path.exists(BG_FILE):
        try:
            with open(BG_FILE, "rb") as image_file:
                encoded_string = base64.b64encode(image_file.read()).decode()
            background_css = f"""
                background-image: url("data:image/png;base64,{encoded_string}");
                background-size: cover;
                background-position: center center;
                background-repeat: no-repeat;
                background-attachment: fixed;
            """
        except:
            background_css = "background: #203a43;"
elif current_mode == 'color':
    background_css = f"background-color: {current_value};"

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;700&display=swap');
    html, body, [class*="css"] {{
        font-family: 'Noto Sans JP', sans-serif;
    }}
    .stApp {{ {background_css} }}
    section[data-testid="stSidebar"] {{
        background-color: rgba(0, 0, 0, 0.6) !important;
        backdrop-filter: blur(20px);
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }}
    h1, h2, h3, h4, p, label, span, div[data-testid="stMetricLabel"], div[data-testid="stMarkdownContainer"] p {{
        color: {text_color} !important;
        text-shadow: 0 0 5px {shadow_color}, 0 0 10px {shadow_color} !important;
    }}
    .stCaption, div[data-testid="stMetricLabel"] {{
        color: {text_color} !important;
        opacity: 0.8;
    }}
    div[data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: rgba(0, 0, 0, 0.85) !important; 
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.3);
        padding: 25px;
        backdrop-filter: blur(20px);
        box-shadow: 0 8px 32px rgba(0,0,0,0.5);
    }}
    div[data-testid="stContainer"] {{
        background-color: transparent;
        box-shadow: none;
        border: none;
    }}
    div.stButton > button {{
        background: linear-gradient(90deg, #4b6cb7 0%, #182848 100%);
        color: white;
        border: none;
        border-radius: 6px;
        font-weight: bold;
    }}
    div.stButton > button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(75, 108, 183, 0.6);
    }}
    input[type="number"], input[type="text"], textarea, div[data-baseweb="select"] > div {{
        background-color: rgba(30, 30, 30, 0.9) !important;
        border: 1px solid rgba(255, 255, 255, 0.4) !important;
        color: white !important;
        border-radius: 6px !important;
    }}
    div[data-testid="stProgress"] > div > div {{
        background-color: #00d2ff;
        background-image: linear-gradient(90deg, #00d2ff 0%, #3a7bd5 100%);
    }}
</style>
""", unsafe_allow_html=True)


# =========================================================
# ページ1: Dashboard
# =========================================================
if page == "🏠 Dashboard":
    st.title("🔥 Dashboard")

    conn = get_connection()
    df_log = pd.read_sql('SELECT * FROM study_logs', conn)
    df_books = pd.read_sql('SELECT * FROM books', conn)
    conn.close()

    books_dict = {}
    if not df_books.empty:
        books_dict = df_books.set_index('book_name')['total_pages'].to_dict()

    # ストリーク計算
    current_streak = calculate_streak(df_log)

    # スタッツパネル
    with st.container(border=True):
        col_m1, col_m2, col_m3, col_m4 = st.columns(4)
        with col_m1:
            total_pages_done = df_log['pages_done'].sum() if not df_log.empty else 0
            st.metric(label="Total Pages", value=f"{total_pages_done} p")
        with col_m2:
            study_days = df_log['date'].nunique() if not df_log.empty else 0
            st.metric(label="Study Days", value=f"{study_days} days")
        with col_m3:
            st.metric(label="Current Streak", value=f"{current_streak} days 🔥")
        with col_m4:
            books_count = len(books_dict)
            st.metric(label="Books", value=f"{books_count} books")

    st.write("")
    tab1, tab2 = st.tabs(["🚀 Today's Mission", "📜 History"])

    with tab1:
        st.write("")
        # 目標設定
        with st.container(border=True):
            st.subheader("1️⃣ Set Your Goals")
            st.markdown("---")
            
            if not books_dict:
                st.warning("👈 Add a book from the Sidebar first.")
            else:
                c1, c2, c3, c4 = st.columns([3, 2, 2, 2], vertical_alignment="bottom")
                with c1:
                    plan_book = st.selectbox("Select Book", list(books_dict.keys()))
                    conn = get_connection()
                    cur = conn.cursor()
                    cur.execute('SELECT MAX(end_page) FROM study_logs WHERE book_name = ?', (plan_book,))
                    result = cur.fetchone()[0]
                    conn.close()
                    last_page = result if result else 0
                with c2:
                    plan_start = st.number_input("Start", min_value=0, value=last_page, key=f"ps_{plan_book}_{last_page}")
                with c3:
                    plan_end = st.number_input("Goal", min_value=0, value=last_page + 10, key=f"pe_{plan_book}_{last_page}")
                with c4:
                    if st.button("Add +", use_container_width=True):
                        if plan_end > plan_start:
                            st.session_state.daily_plans.append({"book": plan_book, "start": plan_start, "goal": plan_end})
                            st.success("Added!")
                            st.rerun()
                        else:
                            st.error("Invalid range")

        st.write("")
        # 進捗チェック
        with st.container(border=True):
            st.subheader("2️⃣ Progress Check")
            st.markdown("---")
            if st.session_state.daily_plans:
                for i, plan in enumerate(st.session_state.daily_plans):
                    c_t, c_d = st.columns([5, 1])
                    with c_t: st.markdown(f"### 📘 {plan['book']}")
                    with c_d:
                        if st.button("✕", key=f"del_{i}"):
                            del st.session_state.daily_plans[i]
                            st.rerun()
                    
                    c_s, c_g, c_a = st.columns(3, vertical_alignment="bottom")
                    with c_s: e_s = st.number_input("Start", min_value=0, value=plan['start'], key=f"s_{i}")
                    with c_g: e_g = st.number_input("Goal", min_value=0, value=plan['goal'], key=f"g_{i}")
                    with c_a: a_e = st.number_input("Actual", min_value=e_s, value=e_g, key=f"a_{i}")
                    
                    memo = st.text_input("Memo", placeholder="ひとことメモ...", key=f"m_{i}")
                    
                    st.write("")
                    if st.button(f"Complete ✅", key=f"b_{i}", use_container_width=True):
                        done = a_e - e_s
                        if done > 0:
                            conn = get_connection()
                            conn.execute('INSERT INTO study_logs (date, book_name, start_page, end_page, pages_done, memo) VALUES (?,?,?,?,?,?)',
                                         (datetime.date.today(), plan['book'], e_s, a_e, done, memo))
                            conn.commit()
                            conn.close()
                            del st.session_state.daily_plans[i]
                            st.balloons()
                            st.rerun()
                    st.markdown("---")
            else:
                st.info("No active plans.")
        
        st.write("")
        # 全体進捗
        with st.container(border=True):
            st.subheader("📊 Progress Overview")
            st.markdown("---")
            if not df_log.empty and books_dict:
                df_log['date'] = pd.to_datetime(df_log['date']).dt.date
                for book, total in books_dict.items():
                    current = df_log[df_log['book_name'] == book]['end_page'].max()
                    if pd.isna(current): current = 0
                    prog = current / total if total > 0 else 0
                    st.write(f"**{book}**")
                    cb, ct = st.columns([5, 1])
                    with cb: st.progress(min(prog, 1.0))
                    with ct: st.caption(f"{int(current)}/{int(total)}")
            else:
                st.caption("No data.")

    # 履歴
    with tab2:
        st.write("")
        with st.container(border=True):
            st.subheader("History")
            if not df_log.empty:
                csv = df_log.to_csv(index=False).encode('utf-8')
                st.download_button("💾 Download CSV", csv, "study_logs.csv", "text/csv")
            st.markdown("---")
            if not df_log.empty:
                df_view = df_log.sort_values(by='date', ascending=False)
                opts = {f"{r['date']} | {r['book_name']} (+{r['pages_done']}p)": r['id'] for i, r in df_view.iterrows()}
                sel = st.selectbox("Select record", list(opts.keys()))
                tid = opts[sel]
                trow = df_log[df_log['id'] == tid].iloc[0]

                st.info(f"Editing: {sel}")
                ed = st.date_input("Date", pd.to_datetime(trow['date']).date(), key="ed")
                bl = list(books_dict.keys())
                if trow['book_name'] not in bl: bl.append(trow['book_name'])
                try: idx = bl.index(trow['book_name'])
                except: idx = 0
                eb = st.selectbox("Book", bl, index=idx, key="eb")
                
                c1, c2 = st.columns(2)
                with c1: es = st.number_input("Start", min_value=0, value=int(trow['start_page']), key="es")
                with c2: ee = st.number_input("End", min_value=0, value=int(trow['end_page']), key="ee")
                em = st.text_input("Memo", value=trow['memo'] if trow['memo'] else "", key="em")

                st.write("")
                cu, cd = st.columns([3, 1])
                with cu:
                    if st.button("Update", type="primary", use_container_width=True):
                        conn = get_connection()
                        conn.execute('UPDATE study_logs SET date=?, book_name=?, start_page=?, end_page=?, pages_done=?, memo=? WHERE id=?',
                                     (ed, eb, es, ee, ee-es, em, int(tid)))
                        conn.commit()
                        conn.close()
                        st.success("Updated!")
                        st.rerun()
                with cd:
                    if st.button("Delete", type="secondary", use_container_width=True):
                        conn = get_connection()
                        conn.execute('DELETE FROM study_logs WHERE id=?', (int(tid),))
                        conn.commit()
                        conn.close()
                        st.warning("Deleted.")
                        st.rerun()
                st.markdown("---")
                st.dataframe(df_view, use_container_width=True)
            else:
                st.write("No history.")

# =========================================================
# ページ2: Settings (壁紙設定・本棚メンテナンス)
# =========================================================
elif page == "⚙️ Settings":
    st.title("⚙️ Settings")
    
    with st.container(border=True):
        st.subheader("🖼️ Background Settings")
        st.caption("好みのスタイルを選んでください")
        st.markdown("---")
        
        bg_mode = st.radio("Background Type", ["🌌 Default (Gradient)", "📷 Custom Image", "🎨 Solid Color"], horizontal=True)
        
        if bg_mode == "📷 Custom Image":
            st.info("画像をアップロードして、文字の見やすさを選んでください")
            uploaded_file = st.file_uploader("Upload Image", type=['png', 'jpg', 'jpeg'])
            
            st.write("文字の色を選択:")
            col_t1, col_t2 = st.columns(2)
            text_color_choice = st.radio("Text Color", ["White (Dark BG)", "Black (Light BG)"], label_visibility="collapsed")
            
            if st.button("Apply Image & Text Color"):
                t_col = '#ffffff'
                s_col = 'rgba(0,0,0,0.8)'
                if text_color_choice == "Black (Light BG)":
                    t_col = '#000000'
                    s_col = 'rgba(255,255,255,0.8)'
                
                if uploaded_file:
                    with open(BG_FILE, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                
                save_theme('image', '', t_col, s_col)
                st.success("Saved!")
                st.rerun()
        
        elif bg_mode == "🎨 Solid Color":
            st.write("Select a color:")
            c1, c2, c3, c4, c5, c6 = st.columns(6)
            if c1.button("⚫️ Black"):
                save_theme('color', '#000000', '#ffffff', 'rgba(0,0,0,0.8)')
                st.rerun()
            if c2.button("⚪️ White"):
                save_theme('color', '#f8f9fa', '#333333', 'rgba(255,255,255,0.8)')
                st.rerun()
            if c3.button("🔵 Blue"):
                save_theme('color', '#dcf2ff', '#003366', 'rgba(255,255,255,0.8)')
                st.rerun()
            if c4.button("🌸 Pink"):
                save_theme('color', '#ffebf0', '#660033', 'rgba(255,255,255,0.8)')
                st.rerun()
            if c5.button("🌿 Green"):
                save_theme('color', '#e6ffec', '#003300', 'rgba(255,255,255,0.8)')
                st.rerun()
            if c6.button("🍋 Yellow"):
                save_theme('color', '#ffffe0', '#666600', 'rgba(255,255,255,0.8)')
                st.rerun()
            if current_mode == 'color': st.success(f"Color Applied!")

        else: 
            if st.button("Apply Default"):
                save_theme('default', '', '#ffffff', 'rgba(0,0,0,0.8)')
                st.rerun()

    st.write("")

    # 本棚メンテナンス（名前変更・削除のみ）
    with st.container(border=True):
        st.subheader("📚 Library Maintenance")
        st.caption("名前の変更や削除はこちらで行います（追加はサイドバーから）")
        st.markdown("---")
        
        conn = get_connection()
        df_b = pd.read_sql('SELECT * FROM books', conn)
        conn.close()
        
        if not df_b.empty:
            bd = df_b.set_index('book_name')['total_pages'].to_dict()
            st.write("**Registered Books**")
            for b, t in bd.items():
                with st.expander(f"📘 {b} ({t}p)"):
                    nn = st.text_input("New Name", value=b, key=f"rn_{b}")
                    if st.button("Update", key=f"br_{b}"):
                        if nn and nn!=b:
                            conn = get_connection()
                            try:
                                conn.execute("PRAGMA foreign_keys=ON")
                                conn.execute('UPDATE books SET book_name=? WHERE book_name=?', (nn, b))
                                conn.execute('UPDATE study_logs SET book_name=? WHERE book_name=?', (nn, b))
                                conn.commit()
                                st.rerun()
                            except: st.error("Error")
                            finally: conn.close()
                    st.write("")
                    if st.button("Delete", key=f"bd_{b}", type="secondary"):
                        st.session_state[f"cf_{b}"] = True
                    if st.session_state.get(f"cf_{b}"):
                        st.error("Sure?")
                        cy, cn = st.columns(2)
                        with cy:
                            if st.button("Yes", key=f"y_{b}"):
                                conn = get_connection()
                                conn.execute('DELETE FROM books WHERE book_name=?', (b,))
                                conn.commit()
                                conn.close()
                                st.rerun()
                        with cn:
                            if st.button("No", key=f"n_{b}"):
                                st.session_state[f"cf_{b}"] = False
                                st.rerun()
        else:
            st.info("No books.")