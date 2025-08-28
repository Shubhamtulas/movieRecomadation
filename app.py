import streamlit as st
import pandas as pd
import requests
import pickle
import os
import ast

# Function to create movie data if it doesn't exist
def create_movie_data():
    """Create movie_data.pkl if it doesn't exist"""
    if not os.path.exists('movie_data.pkl'):
        with st.spinner("Creating movie data... This may take a few minutes on first run."):
            try:
                # Check if CSV files exist
                if not (os.path.exists('tmdb_5000_credits.csv') and os.path.exists('tmdb_5000_movies (1).csv')):
                    st.error("CSV files not found. Please ensure tmdb_5000_credits.csv and tmdb_5000_movies (1).csv are in the repository.")
                    return False
                
                # Load and process CSV files
                credits = pd.read_csv('tmdb_5000_credits.csv')
                movies = pd.read_csv('tmdb_5000_movies (1).csv')
                
                # Merge data
                movies = movies.merge(credits, left_on='title', right_on='title')
                movies = movies[['movie_id', 'title', 'overview', 'genres', 'keywords', 'cast', 'crew']]
                
                # Process features
                def convert(obj):
                    try:
                        L = []
                        for i in ast.literal_eval(obj):
                            L.append(i['name'])
                        return L
                    except:
                        return []
                
                movies['genres'] = movies['genres'].apply(convert)
                movies['keywords'] = movies['keywords'].apply(convert)
                movies['cast'] = movies['cast'].apply(lambda x: [i['name'] for i in ast.literal_eval(x)[:3]] if isinstance(x, str) else [])
                movies['crew'] = movies['crew'].apply(lambda x: [i['name'] for i in ast.literal_eval(x) if i['job'] == 'Director'] if isinstance(x, str) else [])
                
                # Create tags
                movies['tags'] = movies['genres'] + movies['keywords'] + movies['cast'] + movies['crew']
                movies['tags'] = movies['tags'].apply(lambda x: ' '.join(x) if isinstance(x, list) else '')
                movies['tags'] = movies['tags'].apply(lambda x: x.lower())
                
                # Vectorize and calculate similarity
                from sklearn.feature_extraction.text import TfidfVectorizer
                from sklearn.metrics.pairwise import cosine_similarity
                
                tfidf = TfidfVectorizer(stop_words='english')
                tfidf_matrix = tfidf.fit_transform(movies['tags'])
                cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
                
                # Save processed data
                with open('movie_data.pkl', 'wb') as file:
                    pickle.dump((movies, cosine_sim), file)
                
                st.success("Movie data created successfully!")
                return True
                
            except Exception as e:
                st.error(f"Error creating movie data: {str(e)}")
                return False
    return True

# Try to load existing data, create if not exists
try:
    if not os.path.exists('movie_data.pkl'):
        if not create_movie_data():
            st.error("Failed to create movie data. Please check the CSV files.")
            st.stop()
    
    # Load the processed data and similarity matrix
    with open('movie_data.pkl', 'rb') as file:
        movies, cosine_sim = pickle.load(file)
        
except Exception as e:
    st.error(f"Error loading movie data: {str(e)}")
    st.stop()

# Function to get movie recommendations
def get_recommendations(title, cosine_sim=cosine_sim):
    idx = movies[movies['title'] == title].index[0]
    sim_scores = list(enumerate(cosine_sim[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    sim_scores = sim_scores[1:11]  # Get top 10 similar movies
    movie_indices = [i[0] for i in sim_scores]
    return movies[['title', 'movie_id']].iloc[movie_indices]

# Fetch movie poster from TMDB API with error handling
def fetch_poster(movie_id):
    try:
        api_key = '7b995d3c6fd91a2284b4ad8cb390c7b8'  # Replace with your TMDB API key
        url = f'https://api.themoviedb.org/3/movie/{movie_id}?api_key={api_key}'
        response = requests.get(url, timeout=10)  # Add timeout
        
        if response.status_code == 200:
            data = response.json()
            poster_path = data.get('poster_path')
            if poster_path:
                full_path = f"https://image.tmdb.org/t/p/w500{poster_path}"
                return full_path
            else:
                return None
        else:
            return None
            
    except requests.exceptions.ConnectionError:
        st.warning("⚠️ Connection error - unable to fetch movie poster")
        return None
    except requests.exceptions.Timeout:
        st.warning("⚠️ Request timeout - unable to fetch movie poster")
        return None
    except Exception as e:
        st.warning(f"⚠️ Error fetching poster: {str(e)}")
        return None

# Streamlit UI
st.title("Movie Recommendation System")

selected_movie = st.selectbox("Select a movie:", movies['title'].values)

if st.button('Recommend'):
    recommendations = get_recommendations(selected_movie)
    st.write("Top 10 recommended movies:")

    # Create a 2x5 grid layout
    for i in range(0, 10, 5):  # Loop over rows (2 rows, 5 movies each)
        cols = st.columns(5)  # Create 5 columns for each row
        for col, j in zip(cols, range(i, i+5)):
            if j < len(recommendations):
                movie_title = recommendations.iloc[j]['title']
                movie_id = recommendations.iloc[j]['movie_id']
                
                with col:
                    # Try to fetch poster, but handle errors gracefully
                    poster_url = fetch_poster(movie_id)
                    if poster_url:
                        try:
                            st.image(poster_url, width=130)
                        except Exception:
                            st.write("🎬")  # Fallback emoji
                    else:
                        st.write("🎬")  # Fallback emoji
                    
                    st.write(movie_title)