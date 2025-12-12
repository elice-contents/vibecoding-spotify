import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from scipy import stats

st.set_page_config(page_title="Audio Features", page_icon="🎼", layout="wide")

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv('dataset.csv', index_col=0)
    df['duration_min'] = df['duration_ms'] / 60000
    return df

df = load_data()

# Header
st.markdown("# 🎼 Audio Features Analysis")
st.markdown("Explore the musical characteristics and their relationships")
st.markdown("---")

# Feature definitions
with st.expander("📖 Audio Feature Definitions"):
    st.markdown("""
    - **Danceability**: How suitable a track is for dancing (0.0 to 1.0)
    - **Energy**: Intensity and activity level (0.0 to 1.0)
    - **Valence**: Musical positiveness/happiness (0.0 to 1.0)
    - **Acousticness**: Confidence the track is acoustic (0.0 to 1.0)
    - **Instrumentalness**: Predicts if track has no vocals (0.0 to 1.0)
    - **Liveness**: Presence of audience in recording (0.0 to 1.0)
    - **Speechiness**: Presence of spoken words (0.0 to 1.0)
    - **Loudness**: Overall loudness in decibels (dB)
    - **Tempo**: Estimated tempo in beats per minute (BPM)
    """)

st.markdown("---")

# Feature statistics
features = ['danceability', 'energy', 'valence', 'acousticness', 
           'instrumentalness', 'liveness', 'speechiness']

st.markdown("## 📊 Feature Statistics")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Avg Danceability", f"{df['danceability'].mean():.3f}")
    st.metric("Avg Energy", f"{df['energy'].mean():.3f}")

with col2:
    st.metric("Avg Valence", f"{df['valence'].mean():.3f}")
    st.metric("Avg Acousticness", f"{df['acousticness'].mean():.3f}")

with col3:
    st.metric("Avg Instrumentalness", f"{df['instrumentalness'].mean():.3f}")
    st.metric("Avg Liveness", f"{df['liveness'].mean():.3f}")

with col4:
    st.metric("Avg Speechiness", f"{df['speechiness'].mean():.3f}")
    st.metric("Avg Tempo", f"{df['tempo'].mean():.1f} BPM")

st.markdown("---")

# Feature distributions
st.markdown("## 📈 Feature Distributions")

# Select feature to visualize
selected_feature = st.selectbox(
    "Select a feature to explore",
    features,
    format_func=lambda x: x.capitalize()
)

col1, col2 = st.columns(2)

with col1:
    st.markdown(f"### {selected_feature.capitalize()} Distribution")
    fig = px.histogram(
        df,
        x=selected_feature,
        nbins=50,
        labels={selected_feature: selected_feature.capitalize()},
        color_discrete_sequence=['#1DB954']
    )
    fig.add_vline(
        x=df[selected_feature].mean(),
        line_dash="dash",
        line_color="red",
        annotation_text=f"Mean: {df[selected_feature].mean():.3f}"
    )
    fig.update_layout(
        height=400,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown(f"### {selected_feature.capitalize()} Statistics")
    stats_df = pd.DataFrame({
        'Statistic': ['Mean', 'Median', 'Std Dev', 'Min', 'Max', 'Q1', 'Q3'],
        'Value': [
            f"{df[selected_feature].mean():.3f}",
            f"{df[selected_feature].median():.3f}",
            f"{df[selected_feature].std():.3f}",
            f"{df[selected_feature].min():.3f}",
            f"{df[selected_feature].max():.3f}",
            f"{df[selected_feature].quantile(0.25):.3f}",
            f"{df[selected_feature].quantile(0.75):.3f}"
        ]
    })
    st.dataframe(stats_df, use_container_width=True, hide_index=True)
    
    # Box plot
    fig = px.box(
        df,
        y=selected_feature,
        labels={selected_feature: selected_feature.capitalize()},
        color_discrete_sequence=['#1DB954']
    )
    fig.update_layout(
        height=250,
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# All features distribution
st.markdown("## 🎵 All Features Overview")

# Violin plots for all features
fig = go.Figure()

for feature in features:
    fig.add_trace(go.Violin(
        y=df[feature],
        name=feature.capitalize(),
        box_visible=True,
        meanline_visible=True
    ))

fig.update_layout(
    yaxis_title="Value",
    height=500,
    showlegend=True,
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)',
    font=dict(color='white')
)

st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Correlation analysis
st.markdown("## 🔗 Feature Correlations")

# Calculate correlation matrix
correlation_features = features + ['loudness', 'tempo', 'popularity']
corr_matrix = df[correlation_features].corr()

fig = px.imshow(
    corr_matrix,
    labels=dict(color="Correlation"),
    x=[f.capitalize() for f in correlation_features],
    y=[f.capitalize() for f in correlation_features],
    color_continuous_scale='RdBu_r',
    zmin=-1,
    zmax=1,
    text_auto='.2f'
)
fig.update_layout(
    height=600,
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)',
    font=dict(color='white')
)
st.plotly_chart(fig, use_container_width=True)

# Strong correlations
st.markdown("### 🔍 Notable Correlations")

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### Strong Positive Correlations")
    strong_pos = []
    for i in range(len(correlation_features)):
        for j in range(i+1, len(correlation_features)):
            corr_val = corr_matrix.iloc[i, j]
            if corr_val > 0.5:
                strong_pos.append({
                    'Feature 1': correlation_features[i].capitalize(),
                    'Feature 2': correlation_features[j].capitalize(),
                    'Correlation': f"{corr_val:.3f}"
                })
    if strong_pos:
        st.dataframe(pd.DataFrame(strong_pos), use_container_width=True, hide_index=True)
    else:
        st.info("No strong positive correlations found (>0.5)")

with col2:
    st.markdown("#### Strong Negative Correlations")
    strong_neg = []
    for i in range(len(correlation_features)):
        for j in range(i+1, len(correlation_features)):
            corr_val = corr_matrix.iloc[i, j]
            if corr_val < -0.5:
                strong_neg.append({
                    'Feature 1': correlation_features[i].capitalize(),
                    'Feature 2': correlation_features[j].capitalize(),
                    'Correlation': f"{corr_val:.3f}"
                })
    if strong_neg:
        st.dataframe(pd.DataFrame(strong_neg), use_container_width=True, hide_index=True)
    else:
        st.info("No strong negative correlations found (<-0.5)")

st.markdown("---")

# Feature relationships
st.markdown("## 🔄 Feature Relationships")

col1, col2, col3 = st.columns(3)

with col1:
    feature_x = st.selectbox(
        "X-axis feature",
        features + ['loudness', 'tempo'],
        index=0,
        key='x_feature'
    )

with col2:
    feature_y = st.selectbox(
        "Y-axis feature",
        features + ['loudness', 'tempo'],
        index=1,
        key='y_feature'
    )

with col3:
    color_by = st.selectbox(
        "Color by",
        ['None', 'popularity', 'track_genre'],
        index=0
    )

# Scatter plot
sample_size = min(5000, len(df))
sample_df = df.sample(sample_size)

if color_by == 'None':
    fig = px.scatter(
        sample_df,
        x=feature_x,
        y=feature_y,
        opacity=0.5,
        labels={feature_x: feature_x.capitalize(), feature_y: feature_y.capitalize()}
    )
else:
    fig = px.scatter(
        sample_df,
        x=feature_x,
        y=feature_y,
        color=color_by,
        opacity=0.5,
        labels={
            feature_x: feature_x.capitalize(),
            feature_y: feature_y.capitalize(),
            color_by: color_by.capitalize()
        }
    )

fig.update_layout(
    height=500,
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)',
    font=dict(color='white')
)
st.plotly_chart(fig, use_container_width=True)

# Correlation coefficient
corr_coef = df[feature_x].corr(df[feature_y])
st.info(f"**Correlation coefficient between {feature_x} and {feature_y}: {corr_coef:.3f}**")

st.markdown("---")

# Feature comparison by genre
st.markdown("## 🎭 Features by Genre")

selected_genres_compare = st.multiselect(
    "Select genres to compare",
    options=sorted(df['track_genre'].unique()),
    default=list(df['track_genre'].value_counts().head(5).index)
)

if selected_genres_compare:
    genre_df = df[df['track_genre'].isin(selected_genres_compare)]
    
    # Radar chart
    fig = go.Figure()
    
    for genre in selected_genres_compare:
        genre_data = df[df['track_genre'] == genre]
        values = [genre_data[f].mean() for f in features]
        
        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=[f.capitalize() for f in features],
            fill='toself',
            name=genre.title()
        ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 1]
            )
        ),
        showlegend=True,
        height=600,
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
    energy_loudness_corr = df['energy'].corr(df['loudness'])
    st.success(f"**Energy ↔ Loudness**: Strong correlation ({energy_loudness_corr:.2f})")

with col2:
    energy_acoustic_corr = df['energy'].corr(df['acousticness'])
    st.warning(f"**Energy ↔ Acousticness**: Negative correlation ({energy_acoustic_corr:.2f})")

with col3:
    valence_dance_corr = df['valence'].corr(df['danceability'])
    st.info(f"**Valence ↔ Danceability**: Positive correlation ({valence_dance_corr:.2f})")
