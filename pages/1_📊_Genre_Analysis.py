import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

st.set_page_config(page_title="Genre Analysis", page_icon="🎭", layout="wide")

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv('dataset.csv', index_col=0)
    df['duration_min'] = df['duration_ms'] / 60000
    return df

df = load_data()

# Header
st.markdown("# 🎭 Genre Analysis")
st.markdown("Explore the distribution and characteristics of different music genres")
st.markdown("---")

# Genre statistics
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Genres", df['track_genre'].nunique())

with col2:
    top_genre = df['track_genre'].value_counts().index[0]
    st.metric("Most Common Genre", top_genre)

with col3:
    avg_tracks_per_genre = len(df) / df['track_genre'].nunique()
    st.metric("Avg Tracks/Genre", f"{avg_tracks_per_genre:.0f}")

with col4:
    st.metric("Total Tracks", f"{len(df):,}")

st.markdown("---")

# Genre distribution
st.markdown("## 📊 Genre Distribution")

col1, col2 = st.columns([2, 1])

with col1:
    # Top 20 genres bar chart
    st.markdown("### Top 20 Genres by Track Count")
    genre_counts = df['track_genre'].value_counts().head(20)
    
    fig = px.bar(
        x=genre_counts.values,
        y=genre_counts.index,
        orientation='h',
        labels={'x': 'Number of Tracks', 'y': 'Genre'},
        color=genre_counts.values,
        color_continuous_scale='Viridis',
        title="Most Popular Genres"
    )
    fig.update_layout(
        height=600,
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    # Genre selector
    st.markdown("### 🔍 Genre Explorer")
    selected_genre = st.selectbox(
        "Select a genre to explore",
        options=sorted(df['track_genre'].unique())
    )
    
    if selected_genre:
        genre_data = df[df['track_genre'] == selected_genre]
        
        st.markdown(f"#### {selected_genre.title()}")
        st.metric("Tracks", len(genre_data))
        st.metric("Avg Popularity", f"{genre_data['popularity'].mean():.1f}")
        st.metric("Avg Duration", f"{genre_data['duration_min'].mean():.2f} min")
        st.metric("Unique Artists", genre_data['artists'].nunique())
        
        # Audio features for selected genre
        st.markdown("#### Audio Features")
        features = ['danceability', 'energy', 'valence', 'acousticness']
        for feature in features:
            value = genre_data[feature].mean()
            st.progress(value, text=f"{feature.capitalize()}: {value:.2f}")

st.markdown("---")

# Genre characteristics heatmap
st.markdown("## 🎼 Genre Characteristics Heatmap")
st.markdown("Compare audio features across different genres")

# Select top N genres for heatmap
n_genres = st.slider("Number of genres to display", 10, 30, 15)
top_genres = df['track_genre'].value_counts().head(n_genres).index

# Calculate average features for each genre
features = ['danceability', 'energy', 'valence', 'acousticness', 
           'instrumentalness', 'liveness', 'speechiness']

heatmap_data = []
for genre in top_genres:
    genre_df = df[df['track_genre'] == genre]
    genre_features = [genre_df[f].mean() for f in features]
    heatmap_data.append(genre_features)

heatmap_df = pd.DataFrame(
    heatmap_data,
    columns=[f.capitalize() for f in features],
    index=[g.title() for g in top_genres]
)

fig = px.imshow(
    heatmap_df,
    labels=dict(x="Audio Feature", y="Genre", color="Value"),
    color_continuous_scale='RdYlGn',
    aspect="auto"
)
fig.update_layout(
    height=600,
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)',
    font=dict(color='white')
)
st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Genre comparison
st.markdown("## 🔄 Compare Genres")

col1, col2 = st.columns(2)

with col1:
    genre1 = st.selectbox("Select first genre", sorted(df['track_genre'].unique()), key='genre1')

with col2:
    genre2 = st.selectbox("Select second genre", sorted(df['track_genre'].unique()), key='genre2')

if genre1 and genre2:
    genre1_data = df[df['track_genre'] == genre1]
    genre2_data = df[df['track_genre'] == genre2]
    
    # Radar chart comparison
    features = ['danceability', 'energy', 'valence', 'acousticness', 
               'instrumentalness', 'liveness', 'speechiness']
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=[genre1_data[f].mean() for f in features],
        theta=[f.capitalize() for f in features],
        fill='toself',
        name=genre1.title()
    ))
    
    fig.add_trace(go.Scatterpolar(
        r=[genre2_data[f].mean() for f in features],
        theta=[f.capitalize() for f in features],
        fill='toself',
        name=genre2.title()
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 1]
            )
        ),
        showlegend=True,
        height=500,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Comparison table
    st.markdown("### 📊 Detailed Comparison")
    
    comparison_data = {
        'Metric': ['Tracks', 'Avg Popularity', 'Avg Duration (min)', 'Unique Artists'],
        genre1.title(): [
            len(genre1_data),
            f"{genre1_data['popularity'].mean():.1f}",
            f"{genre1_data['duration_min'].mean():.2f}",
            genre1_data['artists'].nunique()
        ],
        genre2.title(): [
            len(genre2_data),
            f"{genre2_data['popularity'].mean():.1f}",
            f"{genre2_data['duration_min'].mean():.2f}",
            genre2_data['artists'].nunique()
        ]
    }
    
    st.dataframe(pd.DataFrame(comparison_data), use_container_width=True, hide_index=True)

st.markdown("---")

# Genre insights
st.markdown("## 💡 Genre Insights")

col1, col2, col3 = st.columns(3)

with col1:
    # Most danceable genre
    genre_dance = df.groupby('track_genre')['danceability'].mean().idxmax()
    dance_score = df.groupby('track_genre')['danceability'].mean().max()
    st.info(f"**Most Danceable:** {genre_dance.title()} ({dance_score:.2f})")

with col2:
    # Most energetic genre
    genre_energy = df.groupby('track_genre')['energy'].mean().idxmax()
    energy_score = df.groupby('track_genre')['energy'].mean().max()
    st.info(f"**Most Energetic:** {genre_energy.title()} ({energy_score:.2f})")

with col3:
    # Most acoustic genre
    genre_acoustic = df.groupby('track_genre')['acousticness'].mean().idxmax()
    acoustic_score = df.groupby('track_genre')['acousticness'].mean().max()
    st.info(f"**Most Acoustic:** {genre_acoustic.title()} ({acoustic_score:.2f})")
