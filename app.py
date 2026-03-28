import streamlit as st
import pickle
import requests
import time
from streamlit_lottie import st_lottie

# --- 1. Page Configuration (Must be first) ---
st.set_page_config(
    page_title="CineMatch AI 2.0",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 2. Custom CSS for "Techy" Look ---
def local_css():
    st.markdown("""
    <style>
    /* Background Gradient */
    .stApp {
        background: linear-gradient(to right, #0f2027, #203a43, #2c5364);
        color: white;
    }
    /* Button Styling */
    .stButton>button {
        background: linear-gradient(45deg, #FF4B2B, #FF416C);
        color: white;
        border-radius: 25px;
        height: 50px;
        width: 100%;
        font-weight: bold;
        border: none;
        box-shadow: 0px 5px 15px rgba(255, 65, 108, 0.4);
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: scale(1.02);
        box-shadow: 0px 8px 20px rgba(255, 65, 108, 0.6);
    }
    /* Text Styling */
    h1, h2, h3 {
        font-family: 'Helvetica Neue', sans-serif;
        text-shadow: 2px 2px 4px #000000;
    }
    /* Card Hover Effect */
    div[data-testid="stImage"] {
        transition: transform .2s;
        border-radius: 10px;
    }
    div[data-testid="stImage"]:hover {
        transform: scale(1.05);
        border: 2px solid #FF416C;
    }
    </style>
    """, unsafe_allow_html=True)

local_css()

# --- 3. Helper Functions ---
API_KEY = "c0a1401551fc013d90ce1cfebb709161"

def load_lottieurl(url):
    try:
        r = requests.get(url)
        if r.status_code != 200:
            return None
        return r.json()
    except:
        return None

def fetch_poster(movie_title):
    try:
        url = f"https://api.themoviedb.org/3/search/movie?api_key={API_KEY}&query={movie_title}"
        response = requests.get(url, timeout=5)
        data = response.json()
        if data['results']:
            poster_path = data['results'][0]['poster_path']
            return "https://image.tmdb.org/t/p/w500/" + poster_path
        else:
            return "https://via.placeholder.com/300x450?text=No+Poster"
    except:
        return "https://via.placeholder.com/300x450?text=Error"

def recommend(movie):
    movie = movie.lower()
    if movie not in movies['title'].str.lower().values:
        return []

    index = movies[movies['title'].str.lower() == movie].index[0]
    distances = list(enumerate(similarity[index]))
    movies_list = sorted(distances, reverse=True, key=lambda x: x[1])[1:6]

    recommendations = []
    for i in movies_list:
        title = movies.iloc[i[0]].title
        overview = movies.iloc[i[0]].overview
        rating = movies.iloc[i[0]].vote_average
        date = movies.iloc[i[0]].release_date
        poster = fetch_poster(title)
        
        recommendations.append({
            "title": title,
            "poster": poster,
            "overview": overview,
            "rating": rating,
            "date": date
        })
    return recommendations

# --- 4. Load Data ---
try:
    movies = pickle.load(open('movies.pkl', 'rb'))
    similarity = pickle.load(open('similarity.pkl', 'rb'))
except FileNotFoundError:
    st.error("🚨 Critical Error: Data files missing. Run 'python main.py' first.")
    st.stop()

# --- 5. UI Layout ---

# Load Animation (With Fallback)
# New Stable URL for Robot Animation
lottie_ai = load_lottieurl("https://lottie.host/6c547844-4822-4464-b52e-9d20c578f774/9u3i4t506a.json")

# --- SIDEBAR (Controls) ---
with st.sidebar:
    # Error Handling for Animation
    if lottie_ai:
        st_lottie(lottie_ai, height=150, key="ai_anim")
    else:
        # Fallback image agar animation fail ho jaye
        st.image("https://cdn-icons-png.flaticon.com/512/4712/4712027.png", width=100)
        
    st.title("🎛️ Control Panel")
    st.markdown("---")
    st.write("Select a movie to trigger the AI Neural Network.")
    
    selected_movie_name = st.selectbox(
        "👇 Select Movie",
        movies['title'].values
    )
    
    st.markdown("###") # Spacer
    
    search_btn = st.button("🚀 Launch Recommendation")
    
    st.markdown("---")
    st.info("💡 **Pro Tip:** Try selecting 'Avatar' or 'The Dark Knight'")

# --- MAIN PAGE ---
st.title("🎬 CINE-MATCH `AI 2.0`")
st.markdown("##### *Powered by Machine Learning & Content-Based Filtering*")

# Create Tabs
tab1, tab2 = st.tabs(["🔮 AI Recommendations", "📈 Global Trending"])

# --- Tab 1: Logic ---
with tab1:
    if search_btn:
        st.markdown(f"### 🤖 Analyzing DNA of: **{selected_movie_name}**...")
        
        # Techy Progress Bar
        my_bar = st.progress(0)
        for percent_complete in range(100):
            time.sleep(0.01)
            my_bar.progress(percent_complete + 1)
        
        results = recommend(selected_movie_name)
        
        if results:
            st.success("✅ Match Found! Here are the top picks:")
            
            # Display Recommendations
            cols = st.columns(5)
            for i, movie in enumerate(results):
                with cols[i]:
                    st.image(movie['poster'], use_column_width=True)
                    st.markdown(f"**{movie['title']}**")
                    st.caption(f"⭐ {movie['rating']} | 📅 {str(movie['date']).split('-')[0]}")
                    
                    # Modern Trailer Button
                    yt_link = f"https://www.youtube.com/results?search_query={movie['title']}+trailer"
                    st.markdown(f"[🎥 Watch Trailer]({yt_link})")
                    
                    with st.expander("📜 Plot Summary"):
                        st.write(movie['overview'])
        else:
            st.error("❌ Movie data corrupted or not found.")
    else:
        # Default State
        st.info("👈 Please select a movie from the Sidebar to start the Engine.")
        col1, col2 = st.columns([1, 2])
        with col1:
             st.markdown("### How it works?")
             st.markdown("""
             1. **Vectorization:** Converts movie plot to numbers.
             2. **Cosine Similarity:** Measures angle between vectors.
             3. **Ranking:** Sorts closest matches.
             """)

# --- Tab 2: Trending (Popularity) ---
with tab2:
    st.header("🔥 Top 50 Global Hits")
    top_movies = movies.sort_values(by='vote_average', ascending=False).head(10)
    
    # Alternate Grid Layout
    for i in range(0, 10, 5):
        cols = st.columns(5)
        for j in range(5):
            if i + j < 10:
                row = top_movies.iloc[i+j]
                with cols[j]:
                    st.image(fetch_poster(row['title']), use_column_width=True)
                    st.write(f"**#{i+j+1} {row['title']}**")
                    st.caption(f"⭐ {row['vote_average']}")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: grey;">
    Built with ❤️ by <b>Adarsh</b> | B.Tech CSE (AI & ML) <br>
    <i>Submission for 5th Semester Project</i>
</div>
""", unsafe_allow_html=True)