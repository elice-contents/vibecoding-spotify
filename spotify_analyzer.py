#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Spotify 데이터셋 분석 및 시각화 프로그램
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pathlib import Path

# 한글 폰트 설정 (Mac 환경)
plt.rcParams['font.family'] = 'AppleGothic'
plt.rcParams['axes.unicode_minus'] = False

class SpotifyAnalyzer:
    """Spotify 데이터 분석 클래스"""
    
    def __init__(self, csv_path):
        """
        초기화
        
        Args:
            csv_path: CSV 파일 경로
        """
        self.csv_path = csv_path
        self.df = None
        self.output_dir = Path(csv_path).parent / "analysis_results"
        self.output_dir.mkdir(exist_ok=True)
        
    def load_data(self):
        """데이터 로드"""
        print("📊 데이터를 로딩하는 중...")
        self.df = pd.read_csv(self.csv_path, index_col=0)
        print(f"✅ 데이터 로드 완료: {len(self.df):,}개의 트랙")
        return self
    
    def show_basic_info(self):
        """기본 정보 출력"""
        print("\n" + "="*60)
        print("📈 데이터셋 기본 정보")
        print("="*60)
        
        print(f"\n총 트랙 수: {len(self.df):,}")
        print(f"컬럼 수: {len(self.df.columns)}")
        
        print("\n[컬럼 목록]")
        for i, col in enumerate(self.df.columns, 1):
            print(f"{i:2d}. {col}")
        
        print("\n[데이터 타입]")
        print(self.df.dtypes)
        
        print("\n[결측치 정보]")
        missing = self.df.isnull().sum()
        if missing.sum() == 0:
            print("결측치 없음 ✅")
        else:
            print(missing[missing > 0])
        
        print("\n[기본 통계]")
        print(self.df.describe())
        
        return self
    
    def analyze_genres(self):
        """장르 분석"""
        print("\n" + "="*60)
        print("🎵 장르 분석")
        print("="*60)
        
        genre_counts = self.df['track_genre'].value_counts()
        print(f"\n총 장르 수: {len(genre_counts)}")
        print(f"\n상위 10개 장르:")
        print(genre_counts.head(10))
        
        # 장르별 트랙 수 시각화 (상위 20개)
        plt.figure(figsize=(14, 8))
        top_genres = genre_counts.head(20)
        
        colors = plt.cm.viridis(np.linspace(0, 1, len(top_genres)))
        bars = plt.barh(range(len(top_genres)), top_genres.values, color=colors)
        plt.yticks(range(len(top_genres)), top_genres.index)
        plt.xlabel('트랙 수', fontsize=12)
        plt.title('상위 20개 장르별 트랙 수', fontsize=14, fontweight='bold')
        plt.gca().invert_yaxis()
        
        # 값 표시
        for i, (bar, value) in enumerate(zip(bars, top_genres.values)):
            plt.text(value, i, f' {value:,}', va='center', fontsize=9)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / '01_genre_distribution.png', dpi=300, bbox_inches='tight')
        print(f"✅ 그래프 저장: {self.output_dir / '01_genre_distribution.png'}")
        plt.close()
        
        return self
    
    def analyze_popularity(self):
        """인기도 분석"""
        print("\n" + "="*60)
        print("⭐ 인기도 분석")
        print("="*60)
        
        print(f"\n평균 인기도: {self.df['popularity'].mean():.2f}")
        print(f"중간값: {self.df['popularity'].median():.2f}")
        print(f"최고 인기도: {self.df['popularity'].max()}")
        print(f"최저 인기도: {self.df['popularity'].min()}")
        
        # 인기도 분포 시각화
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        # 히스토그램
        axes[0].hist(self.df['popularity'], bins=50, color='skyblue', edgecolor='black', alpha=0.7)
        axes[0].axvline(self.df['popularity'].mean(), color='red', linestyle='--', 
                       label=f'평균: {self.df["popularity"].mean():.1f}')
        axes[0].set_xlabel('인기도', fontsize=11)
        axes[0].set_ylabel('트랙 수', fontsize=11)
        axes[0].set_title('인기도 분포', fontsize=12, fontweight='bold')
        axes[0].legend()
        axes[0].grid(alpha=0.3)
        
        # 박스플롯
        axes[1].boxplot(self.df['popularity'], vert=True, patch_artist=True,
                       boxprops=dict(facecolor='lightgreen', alpha=0.7))
        axes[1].set_ylabel('인기도', fontsize=11)
        axes[1].set_title('인기도 박스플롯', fontsize=12, fontweight='bold')
        axes[1].grid(alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / '02_popularity_analysis.png', dpi=300, bbox_inches='tight')
        print(f"✅ 그래프 저장: {self.output_dir / '02_popularity_analysis.png'}")
        plt.close()
        
        return self
    
    def analyze_audio_features(self):
        """음악적 특성 분석"""
        print("\n" + "="*60)
        print("🎼 음악적 특성 분석")
        print("="*60)
        
        # 주요 음악적 특성
        features = ['danceability', 'energy', 'loudness', 'speechiness', 
                   'acousticness', 'instrumentalness', 'liveness', 'valence', 'tempo']
        
        # 상관관계 분석
        plt.figure(figsize=(12, 10))
        correlation = self.df[features].corr()
        
        sns.heatmap(correlation, annot=True, fmt='.2f', cmap='coolwarm', 
                   center=0, square=True, linewidths=1, cbar_kws={"shrink": 0.8})
        plt.title('음악적 특성 간 상관관계', fontsize=14, fontweight='bold', pad=20)
        plt.tight_layout()
        plt.savefig(self.output_dir / '03_audio_features_correlation.png', dpi=300, bbox_inches='tight')
        print(f"✅ 그래프 저장: {self.output_dir / '03_audio_features_correlation.png'}")
        plt.close()
        
        # 주요 특성 분포
        fig, axes = plt.subplots(3, 3, figsize=(15, 12))
        axes = axes.flatten()
        
        for i, feature in enumerate(features):
            axes[i].hist(self.df[feature], bins=50, color='coral', edgecolor='black', alpha=0.7)
            axes[i].set_title(feature.capitalize(), fontsize=11, fontweight='bold')
            axes[i].set_xlabel('값', fontsize=9)
            axes[i].set_ylabel('빈도', fontsize=9)
            axes[i].grid(alpha=0.3)
            
            # 평균선 추가
            mean_val = self.df[feature].mean()
            axes[i].axvline(mean_val, color='red', linestyle='--', linewidth=2,
                          label=f'평균: {mean_val:.2f}')
            axes[i].legend(fontsize=8)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / '04_audio_features_distribution.png', dpi=300, bbox_inches='tight')
        print(f"✅ 그래프 저장: {self.output_dir / '04_audio_features_distribution.png'}")
        plt.close()
        
        return self
    
    def analyze_top_artists(self):
        """인기 아티스트 분석"""
        print("\n" + "="*60)
        print("🎤 인기 아티스트 분석")
        print("="*60)
        
        # 아티스트별 트랙 수
        artist_counts = self.df['artists'].value_counts().head(20)
        print(f"\n상위 20명 아티스트 (트랙 수 기준):")
        print(artist_counts)
        
        # 시각화
        plt.figure(figsize=(14, 8))
        colors = plt.cm.plasma(np.linspace(0, 1, len(artist_counts)))
        bars = plt.barh(range(len(artist_counts)), artist_counts.values, color=colors)
        plt.yticks(range(len(artist_counts)), artist_counts.index, fontsize=9)
        plt.xlabel('트랙 수', fontsize=12)
        plt.title('상위 20명 아티스트 (트랙 수 기준)', fontsize=14, fontweight='bold')
        plt.gca().invert_yaxis()
        
        for i, (bar, value) in enumerate(zip(bars, artist_counts.values)):
            plt.text(value, i, f' {value}', va='center', fontsize=9)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / '05_top_artists.png', dpi=300, bbox_inches='tight')
        print(f"✅ 그래프 저장: {self.output_dir / '05_top_artists.png'}")
        plt.close()
        
        return self
    
    def analyze_duration(self):
        """곡 길이 분석"""
        print("\n" + "="*60)
        print("⏱️  곡 길이 분석")
        print("="*60)
        
        # 밀리초를 분으로 변환
        duration_min = self.df['duration_ms'] / 60000
        
        print(f"\n평균 길이: {duration_min.mean():.2f}분")
        print(f"중간값: {duration_min.median():.2f}분")
        print(f"최장 곡: {duration_min.max():.2f}분")
        print(f"최단 곡: {duration_min.min():.2f}분")
        
        # 시각화
        plt.figure(figsize=(12, 6))
        plt.hist(duration_min, bins=100, color='mediumpurple', edgecolor='black', alpha=0.7)
        plt.axvline(duration_min.mean(), color='red', linestyle='--', linewidth=2,
                   label=f'평균: {duration_min.mean():.2f}분')
        plt.axvline(duration_min.median(), color='green', linestyle='--', linewidth=2,
                   label=f'중간값: {duration_min.median():.2f}분')
        plt.xlabel('길이 (분)', fontsize=12)
        plt.ylabel('트랙 수', fontsize=12)
        plt.title('곡 길이 분포', fontsize=14, fontweight='bold')
        plt.legend(fontsize=11)
        plt.grid(alpha=0.3)
        plt.xlim(0, 10)  # 10분 이하만 표시 (대부분의 곡)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / '06_duration_analysis.png', dpi=300, bbox_inches='tight')
        print(f"✅ 그래프 저장: {self.output_dir / '06_duration_analysis.png'}")
        plt.close()
        
        return self
    
    def analyze_genre_characteristics(self):
        """장르별 특성 분석"""
        print("\n" + "="*60)
        print("🎸 장르별 특성 분석")
        print("="*60)
        
        # 상위 10개 장르 선택
        top_genres = self.df['track_genre'].value_counts().head(10).index
        df_top = self.df[self.df['track_genre'].isin(top_genres)]
        
        # 장르별 평균 특성
        features = ['danceability', 'energy', 'valence', 'acousticness']
        genre_features = df_top.groupby('track_genre')[features].mean()
        
        # 시각화
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        axes = axes.flatten()
        
        for i, feature in enumerate(features):
            data = genre_features[feature].sort_values(ascending=False)
            colors = plt.cm.Set3(np.linspace(0, 1, len(data)))
            
            axes[i].barh(range(len(data)), data.values, color=colors)
            axes[i].set_yticks(range(len(data)))
            axes[i].set_yticklabels(data.index, fontsize=9)
            axes[i].set_xlabel('평균 값', fontsize=10)
            axes[i].set_title(f'{feature.capitalize()} (장르별)', fontsize=11, fontweight='bold')
            axes[i].invert_yaxis()
            axes[i].grid(alpha=0.3, axis='x')
            
            # 값 표시
            for j, value in enumerate(data.values):
                axes[i].text(value, j, f' {value:.3f}', va='center', fontsize=8)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / '07_genre_characteristics.png', dpi=300, bbox_inches='tight')
        print(f"✅ 그래프 저장: {self.output_dir / '07_genre_characteristics.png'}")
        plt.close()
        
        return self
    
    def generate_summary_report(self):
        """요약 보고서 생성"""
        print("\n" + "="*60)
        print("📝 요약 보고서 생성")
        print("="*60)
        
        report_path = self.output_dir / 'summary_report.txt'
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("="*60 + "\n")
            f.write("Spotify 데이터셋 분석 요약 보고서\n")
            f.write("="*60 + "\n\n")
            
            f.write(f"총 트랙 수: {len(self.df):,}\n")
            f.write(f"총 장르 수: {self.df['track_genre'].nunique()}\n")
            f.write(f"총 아티스트 수: {self.df['artists'].nunique()}\n\n")
            
            f.write("="*60 + "\n")
            f.write("인기도 통계\n")
            f.write("="*60 + "\n")
            f.write(f"평균: {self.df['popularity'].mean():.2f}\n")
            f.write(f"중간값: {self.df['popularity'].median():.2f}\n")
            f.write(f"표준편차: {self.df['popularity'].std():.2f}\n\n")
            
            f.write("="*60 + "\n")
            f.write("상위 10개 장르\n")
            f.write("="*60 + "\n")
            for i, (genre, count) in enumerate(self.df['track_genre'].value_counts().head(10).items(), 1):
                f.write(f"{i:2d}. {genre:20s} : {count:,}개\n")
            
            f.write("\n" + "="*60 + "\n")
            f.write("음악적 특성 평균값\n")
            f.write("="*60 + "\n")
            features = ['danceability', 'energy', 'valence', 'acousticness', 
                       'instrumentalness', 'liveness', 'speechiness']
            for feature in features:
                f.write(f"{feature:20s} : {self.df[feature].mean():.4f}\n")
        
        print(f"✅ 보고서 저장: {report_path}")
        
        return self
    
    def run_full_analysis(self):
        """전체 분석 실행"""
        print("\n" + "🎵"*30)
        print("Spotify 데이터셋 분석 시작")
        print("🎵"*30 + "\n")
        
        self.load_data()
        self.show_basic_info()
        self.analyze_genres()
        self.analyze_popularity()
        self.analyze_audio_features()
        self.analyze_top_artists()
        self.analyze_duration()
        self.analyze_genre_characteristics()
        self.generate_summary_report()
        
        print("\n" + "="*60)
        print("✅ 모든 분석 완료!")
        print(f"📁 결과 저장 위치: {self.output_dir}")
        print("="*60 + "\n")


def main():
    """메인 함수"""
    # CSV 파일 경로
    csv_path = "/Users/e21-01-00112/Desktop/spotify/dataset.csv"
    
    # 분석기 생성 및 실행
    analyzer = SpotifyAnalyzer(csv_path)
    analyzer.run_full_analysis()


if __name__ == "__main__":
    main()
