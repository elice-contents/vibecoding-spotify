import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

st.set_page_config(page_title="Duration Analysis", page_icon="⏱️", layout="wide")

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv('dataset.csv', index_col=0)
    df['duration_min'] = df['duration_ms'] / 60000
    return df

df = load_data()

# Header
st.markdown("# ⏱️ Track Duration Analysis")
st.markdown("Analyze track length patterns and trends")
st.markdown("---")

# Duration statistics
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("Avg Duration", f"{df['duration_min'].mean():.2f} min")

with col2:
    st.metric("Median Duration", f"{df['duration_min'].median():.2f} min")

with col3:
    st.metric("Shortest Track", f"{df['duration_min'].min():.2f} min")

with col4:
    st.metric("Longest Track", f"{df['duration_min'].max():.2f} min")

with col5:
    std_duration = df['duration_min'].std()
    st.metric("Std Deviation", f"{std_duration:.2f} min")

st.markdown("---")

# Duration distribution
st.markdown("## 📊 Duration Distribution")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Histogram")
    fig = px.histogram(
        df[df['duration_min'] < 15],  # Filter outliers for better visualization
        x='duration_min',
        nbins=60,
        labels={'duration_min': 'Duration (minutes)'},
        color_discrete_sequence=['#1DB954']
    )
    fig.add_vline(
        x=df['duration_min'].mean(),
        line_dash="dash",
        line_color="red",
        annotation_text=f"Mean: {df['duration_min'].mean():.2f} min"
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
        df[df['duration_min'] < 15],
        y='duration_min',
        labels={'duration_min': 'Duration (minutes)'},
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

# Duration categories
st.markdown("## 📈 Duration Categories")

# Create duration categories
df['duration_category'] = pd.cut(
    df['duration_min'],
    bins=[0, 2, 3, 4, 5, 100],
    labels=['Very Short (0-2 min)', 'Short (2-3 min)', 'Medium (3-4 min)', 'Long (4-5 min)', 'Very Long (5+ min)']
)

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Distribution by Category")
    category_counts = df['duration_category'].value_counts().sort_index()
    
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
    category_stats = df.groupby('duration_category').agg({
        'track_id': 'count',
        'duration_min': 'mean',
        'popularity': 'mean'
    }).round(2)
    category_stats.columns = ['Track Count', 'Avg Duration (min)', 'Avg Popularity']
    st.dataframe(category_stats, use_container_width=True)

st.markdown("---")

# Duration by genre
st.markdown("## 🎭 Duration by Genre")

# Calculate average duration per genre
genre_duration = df.groupby('track_genre').agg({
    'duration_min': ['mean', 'count']
}).round(2)
genre_duration.columns = ['avg_duration', 'track_count']
genre_duration = genre_duration.sort_values('avg_duration', ascending=False)

col1, col2 = st.columns([2, 1])

with col1:
    n_genres = st.slider("Number of genres to display", 10, 30, 20)
    
    # Top genres by duration
    st.markdown(f"### Top {n_genres} Genres by Average Duration")
    top_duration_genres = genre_duration.head(n_genres)
    
    fig = px.bar(
        x=top_duration_genres['avg_duration'],
        y=top_duration_genres.index,
        orientation='h',
        labels={'x': 'Average Duration (minutes)', 'y': 'Genre'},
        color=top_duration_genres['avg_duration'],
        color_continuous_scale='Viridis'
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
    st.markdown("### Genre Details")
    st.dataframe(
        top_duration_genres.head(15).reset_index().rename(columns={
            'track_genre': 'Genre',
            'avg_duration': 'Avg Duration',
            'track_count': 'Tracks'
        }),
        use_container_width=True,
        hide_index=True
    )

st.markdown("---")

# Duration vs popularity
st.markdown("## ⭐ Duration vs Popularity")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Scatter Plot")
    # Sample for performance
    sample_df = df[df['duration_min'] < 15].sample(min(5000, len(df)))
    
    fig = px.scatter(
        sample_df,
        x='duration_min',
        y='popularity',
        color='popularity',
        labels={'duration_min': 'Duration (minutes)', 'popularity': 'Popularity'},
        opacity=0.5,
        color_continuous_scale='Viridis'
    )
    fig.update_layout(
        height=400,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("### Duration Range vs Avg Popularity")
    duration_bins = pd.cut(df['duration_min'], bins=10)
    duration_pop = df.groupby(duration_bins)['popularity'].mean()
    
    fig = px.line(
        x=[f"{interval.left:.1f}-{interval.right:.1f}" for interval in duration_pop.index],
        y=duration_pop.values,
        labels={'x': 'Duration Range (minutes)', 'y': 'Average Popularity'},
        markers=True
    )
    fig.update_layout(
        height=400,
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    st.plotly_chart(fig, use_container_width=True)

# Correlation
corr = df['duration_min'].corr(df['popularity'])
st.info(f"**Correlation between duration and popularity: {corr:.3f}**")

st.markdown("---")

# Extreme durations
st.markdown("## 🎵 Extreme Durations")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### 🏃 Shortest Tracks")
    shortest = df.nsmallest(10, 'duration_min')[
        ['track_name', 'artists', 'track_genre', 'duration_min', 'popularity']
    ].reset_index(drop=True)
    shortest.index = shortest.index + 1
    
    st.dataframe(
        shortest.rename(columns={
            'track_name': 'Track',
            'artists': 'Artist',
            'track_genre': 'Genre',
            'duration_min': 'Duration (min)',
            'popularity': 'Popularity'
        }),
        use_container_width=True
    )

with col2:
    st.markdown("### 🐌 Longest Tracks")
    longest = df.nlargest(10, 'duration_min')[
        ['track_name', 'artists', 'track_genre', 'duration_min', 'popularity']
    ].reset_index(drop=True)
    longest.index = longest.index + 1
    
    st.dataframe(
        longest.rename(columns={
            'track_name': 'Track',
            'artists': 'Artist',
            'track_genre': 'Genre',
            'duration_min': 'Duration (min)',
            'popularity': 'Popularity'
        }),
        use_container_width=True
    )

st.markdown("---")

# Duration and audio features
st.markdown("## 🎼 Duration vs Audio Features")

feature = st.selectbox(
    "Select audio feature to compare with duration",
    ['danceability', 'energy', 'valence', 'acousticness', 'instrumentalness', 'liveness', 'speechiness']
)

col1, col2 = st.columns([2, 1])

with col1:
    sample_df = df[df['duration_min'] < 15].sample(min(5000, len(df)))
    
    fig = px.scatter(
        sample_df,
        x='duration_min',
        y=feature,
        color=feature,
        labels={'duration_min': 'Duration (minutes)', feature: feature.capitalize()},
        opacity=0.5,
        color_continuous_scale='Viridis'
    )
    fig.update_layout(
        height=400,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    corr_feature = df['duration_min'].corr(df[feature])
    st.metric(f"Correlation with {feature}", f"{corr_feature:.3f}")
    
    st.markdown("#### Feature Statistics by Duration")
    duration_categories = ['Very Short (0-2 min)', 'Short (2-3 min)', 'Medium (3-4 min)', 'Long (4-5 min)', 'Very Long (5+ min)']
    feature_by_duration = df.groupby('duration_category')[feature].mean()
    
    for cat in duration_categories:
        if cat in feature_by_duration.index:
            st.metric(cat, f"{feature_by_duration[cat]:.3f}")

st.markdown("---")

# Key insights
st.markdown("## 💡 Key Insights")

col1, col2, col3 = st.columns(3)

with col1:
    optimal_range = df[(df['duration_min'] >= 3) & (df['duration_min'] <= 4)]
    pct = (len(optimal_range) / len(df)) * 100
    st.success(f"**{pct:.1f}%** of tracks are 3-4 minutes (optimal length)")

with col2:
    avg_pop_optimal = optimal_range['popularity'].mean()
    avg_pop_overall = df['popularity'].mean()
    st.info(f"**3-4 min tracks** have avg popularity of {avg_pop_optimal:.1f} vs {avg_pop_overall:.1f} overall")

with col3:
    very_long = df[df['duration_min'] > 10]
    st.warning(f"**{len(very_long):,}** tracks are longer than 10 minutes")
