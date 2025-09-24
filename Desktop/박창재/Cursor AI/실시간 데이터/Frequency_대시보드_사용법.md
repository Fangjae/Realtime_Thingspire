# 📊 Frequency 실시간 대시보드 사용법

## 🚀 개요
InfluxDB에서 frequency 필드의 실시간 데이터를 모니터링하고 Excel로 내보낼 수 있는 웹 대시보드입니다.

## 📁 파일 구성
- `frequency_data_extractor.py` - 단순 데이터 추출 및 Excel 저장 스크립트
- `frequency_realtime_dashboard.py` - 실시간 웹 대시보드 서버
- `templates/frequency_dashboard.html` - 웹 대시보드 HTML 템플릿
- `requirements_frequency.txt` - 필요한 Python 패키지 목록

## 🛠️ 설치 및 설정

### 1. 필요한 패키지 설치
```bash
pip install -r requirements_frequency.txt
```

### 2. InfluxDB 연결 정보 확인
`frequency_data_extractor.py`와 `frequency_realtime_dashboard.py` 파일에서 다음 정보를 확인하세요:
```python
url = "http://10.0.1.102:8086"
token = "jvyw9jfE078RCmOQQ_RjYjdTDQtJTIaaixqa2PlBGyr5KVIDUse-WodXBO2X8Zy3M6B0FxUgmFDlL4zRcflO1g=="
org = "e0ad1782e05d800c"
bucket = "accura_thingspire"
measurement = "accura_measurements"
```

## 🎯 사용 방법

### 방법 1: 단순 데이터 추출 (Excel 저장)
```bash
python frequency_data_extractor.py
```
- 1주일치 frequency 데이터를 1분 단위로 가져와서 Excel 파일로 저장
- 파일명: `frequency_data_1week_YYYY-MM-DD_HHMMSS.xlsx`

### 방법 2: 실시간 웹 대시보드
```bash
python frequency_realtime_dashboard.py
```
- 웹 브라우저에서 `http://localhost:5000` 접속
- 실시간 데이터 모니터링 및 Excel 내보내기 기능 제공

## 📊 대시보드 기능

### 주요 기능
1. **실시간 모니터링**
   - 현재 frequency 값 실시간 표시
   - 최근 1시간 데이터 차트
   - 30초마다 자동 업데이트

2. **통계 정보**
   - 평균, 최소, 최대 frequency
   - 데이터 포인트 개수
   - 표준편차

3. **주간 데이터 차트**
   - 1주일치 frequency 데이터 시각화
   - 1분 단위 데이터

4. **Excel 내보내기**
   - 1주일치 데이터를 Excel 파일로 저장
   - 웹에서 원클릭 다운로드

### 대시보드 컨트롤
- 🔄 **새로고침**: 수동으로 데이터 업데이트
- 📊 **Excel 내보내기**: 주간 데이터를 Excel로 저장
- ⏸️ **자동새로고침**: 30초 자동 업데이트 토글

## 📈 데이터 형식

### Excel 파일 구조
| 컬럼명 | 설명 | 예시 |
|--------|------|------|
| time | 시간 (1분 단위) | 2024-01-15 14:30:00 |
| frequency | 주파수 값 (Hz) | 60.123 |

### API 엔드포인트
- `GET /api/latest` - 최신 frequency 데이터
- `GET /api/weekly` - 주간 frequency 데이터
- `POST /api/export` - Excel 파일 생성
- `GET /api/stats` - 통계 정보

## 🔧 문제 해결

### 일반적인 문제들

1. **InfluxDB 연결 실패**
   - 네트워크 연결 확인
   - URL, 토큰, org, bucket 정보 확인
   - InfluxDB 서버 상태 확인

2. **데이터가 없음**
   - measurement 이름 확인
   - field 이름이 "frequency"인지 확인
   - 데이터 시간 범위 확인

3. **웹 대시보드 접속 불가**
   - 포트 5000이 사용 중인지 확인
   - 방화벽 설정 확인
   - `http://localhost:5000` 대신 `http://127.0.0.1:5000` 시도

### 로그 확인
- 터미널에서 실행 시 오류 메시지 확인
- InfluxDB 쿼리 로그 확인

## 📝 커스터마이징

### 데이터 범위 변경
- `frequency_data_extractor.py`에서 `range(start: -7d)` 수정
- `frequency_realtime_dashboard.py`에서 `range(start: -1h)` 수정

### 업데이트 주기 변경
- `frequency_realtime_dashboard.py`에서 `time.sleep(30)` 수정

### 차트 스타일 변경
- `templates/frequency_dashboard.html`에서 Chart.js 옵션 수정

## 🆘 지원
문제가 발생하면 다음을 확인하세요:
1. Python 버전 (3.7 이상 권장)
2. 필요한 패키지가 모두 설치되었는지
3. InfluxDB 연결 정보가 정확한지
4. 네트워크 연결 상태

---
**📅 생성일**: 2024년 1월
**👨‍💻 개발자**: AI Assistant
**🔗 InfluxDB**: Thingspire Accura 시스템
