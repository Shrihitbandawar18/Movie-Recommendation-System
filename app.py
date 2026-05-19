import pickle
import streamlit as st
import requests

# ---------------- PAGE CONFIG ---------------- #

st.set_page_config(
    page_title="Movie Recommender",
    page_icon="🎬",
    layout="wide"
)

# ---------------- CUSTOM CSS ---------------- #

st.markdown("""
<style>

.main {
    background-color: #0E1117;
}

h1 {
    color: white;
    text-align: center;
    font-size: 50px;
}

.stSelectbox label {
    font-size: 20px;
    font-weight: bold;
    color: white;
}

.stButton>button {
    width: 100%;
    background-color: #E50914;
    color: white;
    border-radius: 10px;
    height: 3em;
    font-size: 18px;
    font-weight: bold;
    border: none;
}

.stButton>button:hover {
    background-color: #ff1e2d;
    color: white;
}

</style>
""", unsafe_allow_html=True)

# ---------------- LOAD FILES ---------------- #

@st.cache_resource
def load_data():

    movies = pickle.load(open('model/movie_list.pkl', 'rb'))
    similarity = pickle.load(open('model/similarity.pkl', 'rb'))

    return movies, similarity

movies, similarity = load_data()

# ---------------- FETCH POSTER ---------------- #

@st.cache_data
def fetch_poster(movie_id):

    try:

        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=8265bd1679663a7ea12ac168da84d2e8&language=en-US"

        response = requests.get(url, timeout=3)

        data = response.json()

        poster_path = data.get("poster_path")

        if poster_path:

            return f"https://image.tmdb.org/t/p/w500/{poster_path}"

        else:

            return "https://via.placeholder.com/300x450?text=No+Poster"

    except:

        return "https://via.placeholder.com/300x450?text=Error"
# ---------------- RECOMMEND FUNCTION ---------------- #

def recommend(movie):

    movie_index = movies[movies['title'] == movie].index[0]

    distances = similarity[movie_index]

    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommended_movie_names = []
    recommended_movie_posters = []

    for i in movies_list[:5]:

        if i[0] < len(movies):

            movie_id = movies.iloc[i[0]]['movie_id']

            poster = fetch_poster(movie_id)

            if poster:

                recommended_movie_posters.append(poster)

                recommended_movie_names.append(
                    movies.iloc[i[0]].title
                )

    return recommended_movie_names, recommended_movie_posters

# ---------------- UI ---------------- #

st.title("🎬 Movie Recommender System")

st.write("Get top 5 similar movie recommendations instantly.")

movie_list = movies['title'].values

selected_movie = st.selectbox(
    "Search or select a movie",
    movie_list
)

# ---------------- BUTTON ACTION ---------------- #

if st.button("Show Recommendations"):

    with st.spinner("Fetching recommendations..."):

        recommended_movie_names, recommended_movie_posters = recommend(selected_movie)

        cols = st.columns(5)

total = min(
    len(recommended_movie_names),
    len(recommended_movie_posters),
    5
)

for idx in range(total):

    with cols[idx]:

        st.image(
            recommended_movie_posters[idx],
            use_container_width=True
        )

        st.markdown(
            f"""
            <div style='text-align:center;
                        font-size:16px;
                        font-weight:bold;
                        color:white;
                        margin-top:10px;'>
                {recommended_movie_names[idx]}
            </div>
            """,
            unsafe_allow_html=True
        )