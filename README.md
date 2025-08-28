# Movie Recommendation System

A powerful movie recommendation system built with Streamlit and machine learning that suggests similar movies based on content-based filtering.

## 🎬 Features

- **Content-based filtering** using TF-IDF and cosine similarity
- **Beautiful Streamlit UI** with responsive design
- **Movie posters** from TMDB API (optional)
- **Fast recommendations** with pre-computed similarity matrix
- **4,809 movies** in the dataset
- **Mobile-friendly** interface

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/Shubhamtulas/movieRecomadation.git
cd movieRecomadation
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Set Up Data
The system needs processed movie data. You have two options:

#### Option A: Use Pre-built Data (Recommended)
Download the processed data:
```bash
# Download movie_data.pkl (188MB)
wget https://your-data-host.com/movie_data.pkl
```

#### Option B: Build Data from Scratch
If you have the raw CSV files:
```bash
python3 -c "
import pandas as pd
import numpy as np
import ast
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pickle

# Load and process CSV files
credits = pd.read_csv('tmdb_5000_credits.csv')
movies = pd.read_csv('tmdb_5000_movies.csv')

# Merge and process data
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
tfidf = TfidfVectorizer(stop_words='english')
tfidf_matrix = tfidf.fit_transform(movies['tags'])
cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)

# Save processed data
with open('movie_data.pkl', 'wb') as file:
    pickle.dump((movies, cosine_sim), file)

print('Data processing complete!')
"
```

### 4. Set Up TMDB API (Optional)
For movie posters:
1. Get API key from [TMDB Settings](https://www.themoviedb.org/settings/api)
2. Create `.env` file:
```bash
echo "TMDB_API_KEY=your_api_key_here" > .env
```

### 5. Run the Application
```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

## 🎯 How It Works

1. **Data Processing**: Movies are analyzed for genres, keywords, cast, and crew
2. **Feature Engineering**: Text features are converted to TF-IDF vectors
3. **Similarity Calculation**: Cosine similarity finds movies with similar content
4. **Recommendations**: Top 10 most similar movies are returned
5. **UI Display**: Beautiful cards show recommendations with optional posters

## 📊 Dataset

- **Source**: TMDB 5000 Movies Dataset
- **Movies**: 4,809 films
- **Features**: Genres, keywords, cast, crew, overview
- **Processing**: TF-IDF vectorization + cosine similarity

## 🔧 Technical Stack

- **Frontend**: Streamlit
- **Backend**: Python, Pandas, NumPy
- **ML**: Scikit-learn (TF-IDF, cosine similarity)
- **Data**: TMDB API for posters
- **Storage**: Pickle files for processed data

## 🚀 Deployment

### Streamlit Cloud
1. Push to GitHub
2. Connect repository to [share.streamlit.io](https://share.streamlit.io)
3. Deploy automatically

### Heroku
1. Add `Procfile`:
```
web: streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
```
2. Deploy using Heroku CLI

### Local Development
```bash
streamlit run app.py --server.port 8501
```

## 📁 Project Structure

```
movieRecomadation/
├── app.py                           # Main Streamlit application
├── requirements.txt                 # Python dependencies
├── README.md                       # This file
├── .gitignore                      # Git ignore rules
├── Movie_Recommendation_System.ipynb # Data processing notebook
└── movie_data.pkl                  # Processed movie data (not in repo)
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- TMDB for movie data and API
- Streamlit for the web framework
- Scikit-learn for machine learning tools

---

**Made with ❤️ for movie lovers everywhere!** 🎬✨
