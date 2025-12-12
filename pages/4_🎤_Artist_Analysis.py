import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

st.set_page_config(page_title="Artist Analysis", page_icon="🎤", layout="wide")

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv('dataset.csv', index_col=0)
    df['duration_min'] = df['duration_ms'] / 60000
    return df

df = load_data()

# Header
st.markdown("# 🎤 Artist Analysis")
st.markdown("Explore artist statistics and rankings")
st.markdown("---")

# Artist statistics
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Artists", f"{df['artists'].nunique():,}")

with col2:
    avg_tracks = len(df) / df['artists'].nunique()
    st.metric("Avg Tracks/Artist", f"{avg_tracks:.1f}")

with col3:
    top_artist = df['artists'].value_counts().index[0]
    st.metric("Most Prolific", top_artist)

with col4:
    top_artist_count = df['artists'].value_counts().iloc[0]
    st.metric("Their Track Count", top_artist_count)

st.markdown("---")

# Top artists
st.markdown("## 🏆 Top Artists by Track Count")

n_artists = st.slider("Number of artists to display", 10, 50, 20)

artist_counts = df['artists'].value_counts().head(n_artists)

col1, col2 = st.columns([2, 1])

with col1:
    fig = px.bar(
        x=artist_counts.values,
        y=artist_counts.index,
        orientation='h',
        labels={'x': 'Number of Tracks', 'y': 'Artist'},
        color=artist_counts.values,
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
    st.markdown("### Artist Details")
    artist_details = []
    for artist in artist_counts.head(10).index:
        artist_df = df[df['artists'] == artist]
        artist_details.append({
            'Artist': artist,
            'Tracks': len(artist_df),
            'Avg Pop': f"{artist_df['popularity'].mean():.1f}",
            'Genres': artist_df['track_genre'].nunique()
        })
    
    st.dataframe(
        pd.DataFrame(artist_details),
        use_container_width=True,
        hide_index=True
    )

st.markdown("---")

# Artist search
st.markdown("## 🔍 Artist Search")

search_term = st.text_input("Search for an artist", placeholder="Enter artist name...")

if search_term:
    matching_artists = df[df['artists'].str.contains(search_term, case=False, na=False)]['artists'].unique()
    
    if len(matching_artists) > 0:
        st.success(f"Found {len(matching_artists)} matching artist(s)")
        
        selected_artist = st.selectbox("Select an artist", sorted(matching_artists))
        
        if selected_artist:
            artist_df = df[df['artists'] == selected_artist]
            
            # Artist overview
            st.markdown(f"### 📊 {selected_artist} - Overview")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Tracks", len(artist_df))
            
            with col2:
                st.metric("Avg Popularity", f"{artist_df['popularity'].mean():.1f}")
            
            with col3:
                st.metric("Genres", artist_df['track_genre'].nunique())
            
            with col4:
                st.metric("Avg Duration", f"{artist_df['duration_min'].mean():.2f} min")
            
            # Artist's genres
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### Genre Distribution")
                genre_dist = artist_df['track_genre'].value_counts().head(10)
                fig = px.pie(
                    values=genre_dist.values,
                    names=genre_dist.index,
                    color_discrete_sequence=px.colors.sequential.Greens
                )
                fig.update_layout(
                    height=400,
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='white')
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.markdown("#### Audio Features Profile")
                features = ['danceability', 'energy', 'valence', 'acousticness', 
                           'instrumentalness', 'liveness', 'speechiness']
                values = [artist_df[f].mean() for f in features]
                
                fig = go.Figure(data=[
                    go.Scatterpolar(
                        r=values,
                        theta=[f.capitalize() for f in features],
                        fill='toself',
                        line_color='#1DB954'
                    )
                ])
                fig.update_layout(
                    polar=dict(
                        radialaxis=dict(
                            visible=True,
                            range=[0, 1]
                        )
                    ),
                    showlegend=False,
                    height=400,
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='white')
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # Artist's top tracks
            st.markdown("#### Top Tracks by Popularity")
            top_tracks = artist_df.nlargest(10, 'popularity')[
                ['track_name', 'album_name', 'track_genre', 'popularity', 'duration_min']
            ].reset_index(drop=True)
            top_tracks.index = top_tracks.index + 1
            
            st.dataframe(
                top_tracks.rename(columns={
                    'track_name': 'Track',
                    'album_name': 'Album',
                    'track_genre': 'Genre',
                    'popularity': 'Popularity',
                    'duration_min': 'Duration (min)'
                }),
                use_container_width=True
            )
    else:
        st.warning("No artists found matching your search.")

st.markdown("---")

# Artist popularity distribution
st.markdown("## ⭐ Artist Popularity Analysis")

# Calculate average popularity per artist
artist_popularity = df.groupby('artists').agg({
    'popularity': 'mean',
    'track_id': 'count'
}).rename(columns={'track_id': 'track_count'})

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Average Popularity Distribution")
    fig = px.histogram(
        artist_popularity,
        x='popularity',
        nbins=50,
        labels={'popularity': 'Average Popularity'},
        color_discrete_sequence=['#1DB954']
    )
    fig.update_layout(
        height=400,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("### Track Count vs Avg Popularity")
    # Sample for performance
    sample_artists = artist_popularity.sample(min(1000, len(artist_popularity)))
    
    fig = px.scatter(
        sample_artists,
        x='track_count',
        y='popularity',
        labels={'track_count': 'Number of Tracks', 'popularity': 'Avg Popularity'},
        opacity=0.6,
        color='popularity',
        color_continuous_scale='Viridis'
    )
    fig.update_layout(
        height=400,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Genre diversity by artist
st.markdown("## 🎭 Artist Genre Diversity")

artist_genre_diversity = df.groupby('artists')['track_genre'].nunique().sort_values(ascending=False)
multi_genre_artists = artist_genre_diversity[artist_genre_diversity > 1]

col1, col2 = st.columns(2)

with col1:
    st.metric("Multi-Genre Artists", f"{len(multi_genre_artists):,}")
    st.metric("Single-Genre Artists", f"{len(artist_genre_diversity[artist_genre_diversity == 1]):,}")

with col2:
    st.metric("Most Diverse Artist", artist_genre_diversity.index[0])
    st.metric("Their Genre Count", int(artist_genre_diversity.iloc[0]))

# Top diverse artists
st.markdown("### Most Genre-Diverse Artists")
top_diverse = artist_genre_diversity.head(20)

fig = px.bar(
    x=top_diverse.values,
    y=top_diverse.index,
    orientation='h',
    labels={'x': 'Number of Genres', 'y': 'Artist'},
    color=top_diverse.values,
    color_continuous_scale='Plasma'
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

# Key insights
st.markdown("## 💡 Key Insights")

col1, col2, col3 = st.columns(3)

with col1:
    legendary_artists = ['The Beatles', 'Elvis Presley', 'Stevie Wonder']
    legendary_in_data = [a for a in legendary_artists if a in df['artists'].values]
    st.success(f"**{len(legendary_in_data)}** legendary artists in top rankings")

with col2:
    avg_artist_pop = artist_popularity['popularity'].mean()
    st.info(f"**Average artist popularity: {avg_artist_pop:.1f}**")

with col3:
    prolific_artists = len(artist_popularity[artist_popularity['track_count'] >= 100])
    st.warning(f"**{prolific_artists}** artists with 100+ tracks")
