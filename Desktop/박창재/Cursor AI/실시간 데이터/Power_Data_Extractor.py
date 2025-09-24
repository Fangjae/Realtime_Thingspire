import pandas as pd
from influxdb_client import InfluxDBClient
from datetime import datetime, timedelta
import os

# ----------------------------
# InfluxDB 접속 정보
# ----------------------------
url = "http://10.0.1.102:8086"
token = "jvyw9jfE078RCmOQQ_RjYjdTDQtJTIaaixqa2PlBGyr5KVIDUse-WodXBO2X8Zy3M6B0FxUgmFDlL4zRcflO1g=="
org = "e0ad1782e05d800c"
bucket = "accura_thingspire"
measurement = "accura_measurements"

def get_frequency_data():
    """
    InfluxDB에서 frequency 필드의 1주일치 데이터를 1분 단위로 가져오는 함수
    """
    client = None
    try:
        print("🔍 InfluxDB 연결 정보 확인:")
        print(f"   - URL: {url}")
        print(f"   - Bucket: {bucket}")
        print(f"   - Measurement: {measurement}")
        print(f"   - Org: {org}")
        
        # InfluxDB 클라이언트 생성
        print("📡 InfluxDB 클라이언트 생성 중...")
        client = InfluxDBClient(url=url, token=token, org=org)
        
        # 연결 테스트
        print("🔗 서버 연결 테스트...")
        health = client.health()
        print(f"✅ 서버 상태: {health.status}")
        
        # frequency 필드만 조회하는 쿼리 (1주일치, 1분 단위)
        query = f'''
        from(bucket: "{bucket}")
          |> range(start: -7d)
          |> filter(fn: (r) => r._measurement == "{measurement}")
          |> filter(fn: (r) => r._field == "frequency")
          |> aggregateWindow(every: 1m, fn: mean, createEmpty: false)
          |> yield(name: "frequency_data")
        '''
        
        print("📊 frequency 데이터 쿼리 실행 중...")
        print(f"쿼리: {query}")
        
        tables = client.query_api().query(query)
        
        # 데이터를 DataFrame으로 변환
        rows = []
        table_count = 0
        record_count = 0
        
        for table in tables:
            table_count += 1
            print(f"📋 테이블 {table_count} 처리 중...")
            
            for record in table.records:
                record_count += 1
                if record.get_value() is not None:  # None 값 제외
                    rows.append({
                        'time': record.get_time(),
                        'frequency': record.get_value()
                    })
        
        print(f"📈 총 {record_count}개 레코드 중 {len(rows)}개 유효 데이터 발견")
        
        if not rows:
            print("⚠️  조회된 유효한 데이터가 없습니다.")
            print("🔍 가능한 원인:")
            print("   - frequency 필드가 존재하지 않음")
            print("   - 최근 7일 내 데이터가 없음")
            print("   - measurement 이름이 틀림")
            return None
            
        df = pd.DataFrame(rows)
        
        # 시간 컬럼 처리 (timezone 제거)
        df['time'] = pd.to_datetime(df['time']).dt.tz_localize(None)
        
        # 시간순으로 정렬
        df = df.sort_values('time').reset_index(drop=True)
        
        print(f"✅ 총 {len(df)}개의 데이터 포인트를 가져왔습니다.")
        print(f"📅 데이터 기간: {df['time'].min()} ~ {df['time'].max()}")
        print(f"📊 Frequency 범위: {df['frequency'].min():.3f} ~ {df['frequency'].max():.3f} Hz")
        
        return df
        
    except Exception as e:
        print(f"❌ 데이터 조회 중 오류 발생: {str(e)}")
        print("🔍 상세 오류 정보:")
        import traceback
        traceback.print_exc()
        
        print("\n🛠️  문제 해결 방법:")
        print("1. InfluxDB 서버가 실행 중인지 확인")
        print("2. 네트워크 연결 상태 확인")
        print("3. URL, 토큰, org, bucket 정보 확인")
        print("4. measurement와 field 이름 확인")
        print("5. test_influx_connection.py 실행하여 상세 진단")
        
        return None
    finally:
        if client:
            client.close()
            print("🔌 InfluxDB 연결 종료")

def save_to_excel(df, filename=None):
    """
    DataFrame을 Excel 파일로 저장하는 함수
    """
    if df is None or df.empty:
        print("❌ 저장할 데이터가 없습니다.")
        return False
    
    try:
        # 저장 폴더 지정
        folder = r"C:\Users\thingspire\Desktop\박창재\Cursor AI\실시간 데이터"
        os.makedirs(folder, exist_ok=True)  # 폴더 없으면 생성
        
        # 파일명 생성 (지정되지 않은 경우)
        if filename is None:
            today = datetime.now().strftime("%Y-%m-%d_%H%M%S")
            filename = f"frequency_data_1week_{today}.xlsx"
        
        # Excel 파일로 저장
        df.to_excel(filename, index=False, sheet_name='Frequency_Data')
        
        print(f"✅ Excel 파일 저장 완료: {filename}")
        print(f"📊 저장된 데이터: {len(df)}행")
        print(f"📈 Frequency 범위: {df['frequency'].min():.3f} ~ {df['frequency'].max():.3f} Hz")
        
        return True
        
    except Exception as e:
        print(f"❌ Excel 저장 중 오류 발생: {str(e)}")
        return False

def main():
    """
    메인 실행 함수
    """
    print("🚀 Frequency 데이터 추출기 시작")
    print("=" * 50)
    
    # 데이터 가져오기
    df = get_frequency_data()
    
    if df is not None:
        # Excel로 저장
        save_to_excel(df)
        
        # 데이터 요약 정보 출력
        print("\n📋 데이터 요약:")
        print(f"   - 총 데이터 포인트: {len(df)}개")
        print(f"   - 평균 Frequency: {df['frequency'].mean():.3f} Hz")
        print(f"   - 최소 Frequency: {df['frequency'].min():.3f} Hz")
        print(f"   - 최대 Frequency: {df['frequency'].max():.3f} Hz")
        print(f"   - 표준편차: {df['frequency'].std():.3f} Hz")
        
        # 최근 10개 데이터 미리보기
        print("\n🔍 최근 10개 데이터 미리보기:")
        print(df.tail(10).to_string(index=False))
        
    else:
        print("❌ 데이터 추출에 실패했습니다.")
    
    print("\n" + "=" * 50)
    print("🏁 작업 완료")

if __name__ == "__main__":
    main()
