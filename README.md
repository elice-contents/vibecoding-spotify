# 🎵 Spotify 데이터셋 분석 프로그램

Spotify 트랙 데이터를 분석하고 시각화하는 Python 프로그램입니다.

## 📊 주요 기능

1. **장르 분석** - 장르별 트랙 수 분포 시각화
2. **인기도 분석** - 트랙 인기도 통계 및 분포 분석
3. **음악적 특성 분석** - danceability, energy, valence 등 음악적 특성 상관관계 분석
4. **아티스트 분석** - 가장 많은 트랙을 보유한 아티스트 순위
5. **곡 길이 분석** - 트랙 길이 분포 및 통계
6. **장르별 특성 비교** - 장르별 음악적 특성 비교 분석

## 🚀 사용 방법

### 1. 필요한 라이브러리 설치

```bash
pip3 install pandas matplotlib seaborn numpy
```

### 2. 프로그램 실행

```bash
python3 spotify_analyzer.py
```

## 📁 생성되는 파일

프로그램을 실행하면 `analysis_results` 폴더에 다음 파일들이 생성됩니다:

### 시각화 그래프 (PNG 파일)
- `01_genre_distribution.png` - 장르별 트랙 수 분포
- `02_popularity_analysis.png` - 인기도 분포 및 박스플롯
- `03_audio_features_correlation.png` - 음악적 특성 간 상관관계 히트맵
- `04_audio_features_distribution.png` - 주요 음악적 특성 분포
- `05_top_artists.png` - 상위 20명 아티스트
- `06_duration_analysis.png` - 곡 길이 분포
- `07_genre_characteristics.png` - 장르별 특성 비교

### 요약 보고서
- `summary_report.txt` - 분석 결과 요약 텍스트 파일

## 📈 데이터셋 정보

- **총 트랙 수**: 114,000개
- **총 장르 수**: 114개
- **총 아티스트 수**: 31,437명

### 주요 컬럼
- `track_id`: 트랙 고유 ID
- `artists`: 아티스트명
- `track_name`: 트랙명
- `popularity`: 인기도 (0-100)
- `danceability`: 춤추기 적합도 (0-1)
- `energy`: 에너지 (0-1)
- `valence`: 긍정성 (0-1)
- `acousticness`: 어쿠스틱 정도 (0-1)
- `tempo`: 템포 (BPM)
- `track_genre`: 장르

## 📊 주요 분석 결과

### 인기도 통계
- 평균 인기도: 33.24
- 중간값: 35.00
- 표준편차: 22.31

### 음악적 특성 평균값
- Danceability: 0.567
- Energy: 0.641
- Valence: 0.474
- Acousticness: 0.315

### 상위 아티스트 (트랙 수 기준)
1. The Beatles - 279개
2. George Jones - 271개
3. Stevie Wonder - 236개
4. Linkin Park - 224개
5. Ella Fitzgerald - 222개

## 💡 프로그램 구조

```python
class SpotifyAnalyzer:
    - load_data()                    # 데이터 로드
    - show_basic_info()              # 기본 정보 출력
    - analyze_genres()               # 장르 분석
    - analyze_popularity()           # 인기도 분석
    - analyze_audio_features()       # 음악적 특성 분석
    - analyze_top_artists()          # 아티스트 분석
    - analyze_duration()             # 곡 길이 분석
    - analyze_genre_characteristics() # 장르별 특성 분석
    - generate_summary_report()      # 요약 보고서 생성
    - run_full_analysis()            # 전체 분석 실행
```

## 🎨 시각화 특징

- 고해상도 PNG 이미지 (300 DPI)
- 한글 폰트 지원 (Mac: AppleGothic)
- 다양한 색상 팔레트 사용
- 그리드 및 레이블 포함
- 평균값 및 통계 정보 표시

## 📝 라이선스

이 프로그램은 교육 및 분석 목적으로 자유롭게 사용할 수 있습니다.

## 🔧 문제 해결

### 한글이 깨져 보이는 경우
- Mac: `plt.rcParams['font.family'] = 'AppleGothic'`
- Windows: `plt.rcParams['font.family'] = 'Malgun Gothic'`
- Linux: `plt.rcParams['font.family'] = 'NanumGothic'`

### 메모리 부족 오류
데이터셋이 큰 경우 메모리 부족이 발생할 수 있습니다. 이 경우 분석할 데이터 샘플을 줄이거나 청크 단위로 처리하세요.

---

**Created with ❤️ for Spotify Data Analysis**
