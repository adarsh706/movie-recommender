import pandas as pd
import pickle
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import ast

# 1. Load data
movies = pd.read_csv('tmdb_5000_movies.csv')
credits = pd.read_csv('tmdb_5000_credits.csv')

# 2. Merge datasets
movies = movies.merge(credits, on='title')

# 3. Data Cleaning & Feature Selection
# Hum extra columns (vote_average, release_date) rakh rahe hain display ke liye
movies = movies[['movie_id', 'title', 'overview', 'genres', 'keywords', 'cast', 'crew', 'vote_average', 'release_date']]
movies.dropna(inplace=True)

# 4. Helper Functions
def convert(obj):
    try:
        L = []
        for i in ast.literal_eval(obj):
            L.append(i['name'])
        return L
    except:
        return []

def convert_cast(obj):
    try:
        L = []
        count = 0
        for i in ast.literal_eval(obj):
            if count < 3:
                L.append(i['name'])
                count += 1
            else:
                break
        return L
    except:
        return []

def fetch_director(obj):
    try:
        for i in ast.literal_eval(obj):
            if i['job'] == 'Director':
                return [i['name']]
        return []
    except:
        return []

# 5. Apply Transformations (Tags creation ke liye)
# Hum original columns ko 'tags' banane ke liye use karenge, lekin display ke liye original data bhi bacha kar rakhenge.
movies['genres_list'] = movies['genres'].apply(convert)
movies['keywords_list'] = movies['keywords'].apply(convert)
movies['cast_list'] = movies['cast'].apply(convert_cast)
movies['crew_list'] = movies['crew'].apply(fetch_director)

movies['overview_list'] = movies['overview'].apply(lambda x: x.split())

# Tags create karna
movies['tags'] = movies['overview_list'] + movies['genres_list'] + movies['keywords_list'] + movies['cast_list'] + movies['crew_list']
movies['tags'] = movies['tags'].apply(lambda x: " ".join(x))
movies['tags'] = movies['tags'].apply(lambda x: x.lower())

# 6. Final Dataframe structure
# Hamein App me ye sab chahiye:
final_df = movies[['movie_id', 'title', 'tags', 'overview', 'vote_average', 'release_date', 'genres_list']]

# 7. Vectorization & Similarity
print("Vectorization started... (Thoda time lagega)")
cv = CountVectorizer(max_features=5000, stop_words='english')
vectors = cv.fit_transform(final_df['tags']).toarray()

similarity = cosine_similarity(vectors)

# 8. Save Files
pickle.dump(final_df, open('movies.pkl', 'wb'))
pickle.dump(similarity, open('similarity.pkl', 'wb'))

print("Success! main.py run ho gaya. Ab app.py run kar.")