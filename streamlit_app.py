import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Spotify Data Analysis Dashboard",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1DB954;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #282828;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #1DB954;
    }
    .insight-box {
        background-color: #282828;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
        border-left: 4px solid #1DB954;
    }
    </style>
""", unsafe_allow_html=True)

# Data loading with caching
@st.cache_data
def load_data():
    """Load the Spotify dataset with caching for performance"""
    df = pd.read_csv('dataset.csv', index_col=0)
    # Convert duration from ms to minutes
    df['duration_min'] = df['duration_ms'] / 60000
    return df

# Load data
try:
    df = load_data()
    data_loaded = True
except Exception as e:
    st.error(f"Error loading data: {e}")
    data_loaded = False

if data_loaded:
    # Sidebar
    st.sidebar.markdown("# 🎵 Spotify Dashboard")
    st.sidebar.markdown("---")
    
    # Filters
    st.sidebar.markdown("## 🔍 Filters")
    
    # Genre filter
    all_genres = sorted(df['track_genre'].unique())
    selected_genres = st.sidebar.multiselect(
        "Select Genres",
        options=all_genres,
        default=None,
        help="Filter data by specific genres"
    )
    
    # Popularity filter
    popularity_range = st.sidebar.slider(
        "Popularity Range",
        min_value=0,
        max_value=100,
        value=(0, 100),
        help="Filter tracks by popularity score"
    )
    
    # Duration filter
    duration_range = st.sidebar.slider(
        "Duration (minutes)",
        min_value=0.0,
        max_value=float(df['duration_min'].max()),
        value=(0.0, float(df['duration_min'].max())),
        help="Filter tracks by duration"
    )
    
    # Apply filters
    filtered_df = df.copy()
    
    if selected_genres:
        filtered_df = filtered_df[filtered_df['track_genre'].isin(selected_genres)]
    
    filtered_df = filtered_df[
        (filtered_df['popularity'] >= popularity_range[0]) &
        (filtered_df['popularity'] <= popularity_range[1]) &
        (filtered_df['duration_min'] >= duration_range[0]) &
        (filtered_df['duration_min'] <= duration_range[1])
    ]
    
    st.sidebar.markdown("---")
    st.sidebar.markdown(f"**Filtered Tracks:** {len(filtered_df):,} / {len(df):,}")
    
    # Main content
    st.markdown('<h1 class="main-header">🎵 Spotify Music Data Analysis Dashboard</h1>', unsafe_allow_html=True)
    
    st.markdown("""
    <div style='text-align: center; margin-bottom: 2rem;'>
        <p style='font-size: 1.2rem; color: #B3B3B3;'>
            Explore insights from 114,000 Spotify tracks across 114 genres
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Key metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            label="📀 Total Tracks",
            value=f"{len(filtered_df):,}",
            delta=f"{len(filtered_df) - len(df):,}" if len(filtered_df) != len(df) else None
        )
    
    with col2:
        st.metric(
            label="🎭 Genres",
            value=filtered_df['track_genre'].nunique()
        )
    
    with col3:
        st.metric(
            label="🎤 Artists",
            value=f"{filtered_df['artists'].nunique():,}"
        )
    
    with col4:
        st.metric(
            label="⭐ Avg Popularity",
            value=f"{filtered_df['popularity'].mean():.1f}"
        )
    
    with col5:
        st.metric(
            label="⏱️ Avg Duration",
            value=f"{filtered_df['duration_min'].mean():.2f} min"
        )
    
    st.markdown("---")
    
    # Overview visualizations
    st.markdown("## 📊 Quick Overview")
    
    # Two columns for charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🎭 Top 10 Genres by Track Count")
        genre_counts = filtered_df['track_genre'].value_counts().head(10)
        fig = px.bar(
            x=genre_counts.values,
            y=genre_counts.index,
            orientation='h',
            labels={'x': 'Number of Tracks', 'y': 'Genre'},
            color=genre_counts.values,
            color_continuous_scale='Viridis'
        )
        fig.update_layout(
            showlegend=False,
            height=400,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white')
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### ⭐ Popularity Distribution")
        fig = px.histogram(
            filtered_df,
            x='popularity',
            nbins=50,
            labels={'popularity': 'Popularity Score', 'count': 'Number of Tracks'},
            color_discrete_sequence=['#1DB954']
        )
        fig.update_layout(
            showlegend=False,
            height=400,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white')
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Audio features overview
    st.markdown("## 🎼 Audio Features Overview")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📈 Average Audio Features")
        features = ['danceability', 'energy', 'valence', 'acousticness', 
                   'instrumentalness', 'liveness', 'speechiness']
        feature_means = [filtered_df[f].mean() for f in features]
        
        fig = go.Figure(data=[
            go.Bar(
                x=feature_means,
                y=[f.capitalize() for f in features],
                orientation='h',
                marker=dict(
                    color=feature_means,
                    colorscale='Viridis',
                    showscale=True
                )
            )
        ])
        fig.update_layout(
            xaxis_title="Average Value (0-1)",
            yaxis_title="Feature",
            height=400,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white')
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### 🎤 Top 10 Artists by Track Count")
        artist_counts = filtered_df['artists'].value_counts().head(10)
        fig = px.bar(
            x=artist_counts.values,
            y=artist_counts.index,
            orientation='h',
            labels={'x': 'Number of Tracks', 'y': 'Artist'},
            color=artist_counts.values,
            color_continuous_scale='Greens'
        )
        fig.update_layout(
            showlegend=False,
            height=400,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white')
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Key insights
    st.markdown("## 💡 Key Insights")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="insight-box">
            <h4>🎭 Genre Diversity</h4>
            <p>The dataset contains <strong>114 unique genres</strong>, showcasing incredible musical diversity from acoustic to opera.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="insight-box">
            <h4>⚡ High Energy Music</h4>
            <p>Average energy level is <strong>0.64</strong>, indicating a preference for energetic, upbeat tracks.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="insight-box">
            <h4>⏱️ Optimal Duration</h4>
            <p>Most tracks are <strong>3-4 minutes</strong> long, optimized for radio and streaming platforms.</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Sample data table
    st.markdown("## 📋 Sample Data")
    
    # Display options
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown("Explore the raw data with applied filters")
    with col2:
        num_rows = st.selectbox("Rows to display", [10, 25, 50, 100], index=0)
    
    # Select columns to display
    display_cols = ['track_name', 'artists', 'album_name', 'track_genre', 
                   'popularity', 'duration_min', 'danceability', 'energy', 'valence']
    
    st.dataframe(
        filtered_df[display_cols].head(num_rows),
        use_container_width=True,
        hide_index=True
    )
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #B3B3B3; padding: 2rem;'>
        <p>📊 Spotify Data Analysis Dashboard | 114,000 Tracks | 114 Genres | 31,437 Artists</p>
        <p style='font-style: italic;'>🎵 Music is data, but data is not music. 🎵</p>
    </div>
    """, unsafe_allow_html=True)

else:
    st.error("Unable to load data. Please ensure 'dataset.csv' is in the correct location.")
