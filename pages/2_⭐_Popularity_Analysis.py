import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

st.set_page_config(page_title="Popularity Analysis", page_icon="⭐", layout="wide")

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv('dataset.csv', index_col=0)
    df['duration_min'] = df['duration_ms'] / 60000
    return df

df = load_data()

# Header
st.markdown("# ⭐ Popularity Analysis")
st.markdown("Analyze track popularity patterns and trends")
st.markdown("---")

# Popularity statistics
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("Average Popularity", f"{df['popularity'].mean():.2f}")

with col2:
    st.metric("Median Popularity", f"{df['popularity'].median():.0f}")

with col3:
    st.metric("Std Deviation", f"{df['popularity'].std():.2f}")

with col4:
    st.metric("Max Popularity", int(df['popularity'].max()))

with col5:
    high_pop = len(df[df['popularity'] >= 80])
    st.metric("High Popularity (≥80)", f"{high_pop:,}")

st.markdown("---")

# Popularity distribution
st.markdown("## 📊 Popularity Distribution")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Histogram")
    fig = px.histogram(
        df,
        x='popularity',
        nbins=50,
        labels={'popularity': 'Popularity Score', 'count': 'Number of Tracks'},
        color_discrete_sequence=['#1DB954']
    )
    fig.add_vline(
        x=df['popularity'].mean(),
        line_dash="dash",
        line_color="red",
        annotation_text=f"Mean: {df['popularity'].mean():.1f}"
    )
    fig.update_layout(
        height=400,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("### Box Plot")
    fig = px.box(
        df,
        y='popularity',
        labels={'popularity': 'Popularity Score'},
        color_discrete_sequence=['#1DB954']
    )
    fig.update_layout(
        height=400,
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Popularity by category
st.markdown("## 📈 Popularity by Category")

# Create popularity categories
df['popularity_category'] = pd.cut(
    df['popularity'],
    bins=[0, 20, 40, 60, 80, 100],
    labels=['Very Low (0-20)', 'Low (20-40)', 'Medium (40-60)', 'High (60-80)', 'Very High (80-100)']
)

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Distribution by Category")
    category_counts = df['popularity_category'].value_counts().sort_index()
    
    fig = px.pie(
        values=category_counts.values,
        names=category_counts.index,
        color_discrete_sequence=px.colors.sequential.Greens_r
    )
    fig.update_layout(
        height=400,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("### Category Statistics")
    category_stats = df.groupby('popularity_category').agg({
        'track_id': 'count',
        'popularity': 'mean'
    }).round(2)
    category_stats.columns = ['Track Count', 'Avg Popularity']
    st.dataframe(category_stats, use_container_width=True)

st.markdown("---")

# Popularity by genre
st.markdown("## 🎭 Popularity by Genre")

# Top genres by average popularity
top_n = st.slider("Number of genres to display", 10, 30, 15)

genre_popularity = df.groupby('track_genre').agg({
    'popularity': ['mean', 'count']
}).round(2)
genre_popularity.columns = ['avg_popularity', 'track_count']
genre_popularity = genre_popularity.sort_values('avg_popularity', ascending=False).head(top_n)

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown(f"### Top {top_n} Genres by Average Popularity")
    fig = px.bar(
        x=genre_popularity['avg_popularity'],
        y=genre_popularity.index,
        orientation='h',
        labels={'x': 'Average Popularity', 'y': 'Genre'},
        color=genre_popularity['avg_popularity'],
        color_continuous_scale='Viridis'
    )
    fig.update_layout(
        height=500,
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("### Genre Details")
    st.dataframe(
        genre_popularity.reset_index().rename(columns={
            'track_genre': 'Genre',
            'avg_popularity': 'Avg Popularity',
            'track_count': 'Tracks'
        }),
        use_container_width=True,
        hide_index=True
    )

st.markdown("---")

# Box plot by genre
st.markdown("### Popularity Distribution by Genre")
selected_genres = st.multiselect(
    "Select genres to compare",
    options=sorted(df['track_genre'].unique()),
    default=list(df['track_genre'].value_counts().head(5).index)
)

if selected_genres:
    filtered_df = df[df['track_genre'].isin(selected_genres)]
    fig = px.box(
        filtered_df,
        x='track_genre',
        y='popularity',
        labels={'track_genre': 'Genre', 'popularity': 'Popularity Score'},
        color='track_genre'
    )
    fig.update_layout(
        height=500,
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Top tracks
st.markdown("## 🏆 Top Tracks by Popularity")

n_tracks = st.selectbox("Number of tracks to display", [10, 20, 50, 100], index=0)

top_tracks = df.nlargest(n_tracks, 'popularity')[
    ['track_name', 'artists', 'album_name', 'track_genre', 'popularity', 'duration_min']
].reset_index(drop=True)
top_tracks.index = top_tracks.index + 1

st.dataframe(
    top_tracks.rename(columns={
        'track_name': 'Track',
        'artists': 'Artist',
        'album_name': 'Album',
        'track_genre': 'Genre',
        'popularity': 'Popularity',
        'duration_min': 'Duration (min)'
    }),
    use_container_width=True
)

st.markdown("---")

# Popularity vs audio features
st.markdown("## 🎼 Popularity vs Audio Features")

col1, col2 = st.columns(2)

with col1:
    feature1 = st.selectbox(
        "Select first feature",
        ['danceability', 'energy', 'valence', 'acousticness', 'instrumentalness', 'liveness', 'speechiness'],
        index=0
    )

with col2:
    feature2 = st.selectbox(
        "Select second feature",
        ['danceability', 'energy', 'valence', 'acousticness', 'instrumentalness', 'liveness', 'speechiness'],
        index=1
    )

# Scatter plots
col1, col2 = st.columns(2)

with col1:
    st.markdown(f"### Popularity vs {feature1.capitalize()}")
    fig = px.scatter(
        df.sample(min(5000, len(df))),  # Sample for performance
        x=feature1,
        y='popularity',
        color='popularity',
        color_continuous_scale='Viridis',
        opacity=0.6,
        labels={feature1: feature1.capitalize(), 'popularity': 'Popularity'}
    )
    fig.update_layout(
        height=400,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown(f"### Popularity vs {feature2.capitalize()}")
    fig = px.scatter(
        df.sample(min(5000, len(df))),
        x=feature2,
        y='popularity',
        color='popularity',
        color_continuous_scale='Viridis',
        opacity=0.6,
        labels={feature2: feature2.capitalize(), 'popularity': 'Popularity'}
    )
    fig.update_layout(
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
    low_pop_pct = (len(df[df['popularity'] < 20]) / len(df)) * 100
    st.info(f"**{low_pop_pct:.1f}%** of tracks have very low popularity (<20)")

with col2:
    high_pop_pct = (len(df[df['popularity'] >= 80]) / len(df)) * 100
    st.success(f"**{high_pop_pct:.1f}%** of tracks are highly popular (≥80)")

with col3:
    median_pop = df['popularity'].median()
    st.warning(f"**Median popularity is {median_pop:.0f}**, showing the long-tail effect")
