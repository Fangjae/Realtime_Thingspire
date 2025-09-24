import pandas as pd
from influxdb_client import InfluxDBClient
from datetime import datetime, timedelta
import traceback

# ----------------------------
# InfluxDB 접속 정보
# ----------------------------
url = "http://10.0.1.102:8086"
token = "jvyw9jfE078RCmOQQ_RjYjdTDQtJTIaaixqa2PlBGyr5KVIDUse-WodXBO2X8Zy3M6B0FxUgmFDlL4zRcflO1g=="
org = "e0ad1782e05d800c"
bucket = "accura_thingspire"
measurement = "accura_measurements"

def test_connection():
    """
    InfluxDB 연결 테스트
    """
    print("🔍 InfluxDB 연결 테스트 시작")
    print("=" * 50)
    
    try:
        # 1. 클라이언트 생성 테스트
        print("1️⃣ InfluxDB 클라이언트 생성 중...")
        client = InfluxDBClient(url=url, token=token, org=org)
        print("✅ 클라이언트 생성 성공")
        
        # 2. 연결 테스트
        print("2️⃣ InfluxDB 서버 연결 테스트...")
        health = client.health()
        print(f"✅ 서버 상태: {health.status}")
        print(f"   - 서버 버전: {health.version}")
        print(f"   - 서버 시간: {health.time}")
        
        # 3. 버킷 존재 확인
        print("3️⃣ 버킷 존재 확인...")
        buckets_api = client.buckets_api()
        buckets = buckets_api.find_buckets()
        
        bucket_exists = False
        for b in buckets.buckets:
            if b.name == bucket:
                bucket_exists = True
                print(f"✅ 버킷 '{bucket}' 발견")
                print(f"   - 버킷 ID: {b.id}")
                print(f"   - 생성일: {b.created_at}")
                break
        
        if not bucket_exists:
            print(f"❌ 버킷 '{bucket}'을 찾을 수 없습니다.")
            print("📋 사용 가능한 버킷들:")
            for b in buckets.buckets:
                print(f"   - {b.name}")
            return False
        
        # 4. 측정값 존재 확인
        print("4️⃣ 측정값 존재 확인...")
        query = f'''
        import "influxdata/influxdb/schema"
        schema.measurements(bucket: "{bucket}")
        '''
        
        tables = client.query_api().query(query)
        measurements = []
        for table in tables:
            for record in table.records:
                measurements.append(record.get_value())
        
        if measurement in measurements:
            print(f"✅ 측정값 '{measurement}' 발견")
        else:
            print(f"❌ 측정값 '{measurement}'을 찾을 수 없습니다.")
            print("📋 사용 가능한 측정값들:")
            for m in measurements:
                print(f"   - {m}")
            return False
        
        # 5. 필드 존재 확인
        print("5️⃣ 필드 존재 확인...")
        query = f'''
        import "influxdata/influxdb/schema"
        schema.fieldKeys(bucket: "{bucket}", predicate: (r) => r._measurement == "{measurement}")
        '''
        
        tables = client.query_api().query(query)
        fields = []
        for table in tables:
            for record in table.records:
                fields.append(record.get_value())
        
        if "frequency" in fields:
            print(f"✅ 필드 'frequency' 발견")
        else:
            print(f"❌ 필드 'frequency'를 찾을 수 없습니다.")
            print("📋 사용 가능한 필드들:")
            for f in fields:
                print(f"   - {f}")
            return False
        
        # 6. 최근 데이터 확인
        print("6️⃣ 최근 데이터 확인...")
        query = f'''
        from(bucket: "{bucket}")
          |> range(start: -1d)
          |> filter(fn: (r) => r._measurement == "{measurement}")
          |> filter(fn: (r) => r._field == "frequency")
          |> limit(n: 5)
        '''
        
        tables = client.query_api().query(query)
        data_count = 0
        for table in tables:
            for record in table.records:
                data_count += 1
                print(f"   - 시간: {record.get_time()}, 값: {record.get_value()}")
        
        if data_count > 0:
            print(f"✅ 최근 1일 내 {data_count}개의 frequency 데이터 발견")
        else:
            print("❌ 최근 1일 내 frequency 데이터가 없습니다.")
            
            # 7일 데이터 확인
            print("7️⃣ 최근 7일 데이터 확인...")
            query = f'''
            from(bucket: "{bucket}")
              |> range(start: -7d)
              |> filter(fn: (r) => r._measurement == "{measurement}")
              |> filter(fn: (r) => r._field == "frequency")
              |> limit(n: 5)
            '''
            
            tables = client.query_api().query(query)
            data_count = 0
            for table in tables:
                for record in table.records:
                    data_count += 1
                    print(f"   - 시간: {record.get_time()}, 값: {record.get_value()}")
            
            if data_count > 0:
                print(f"✅ 최근 7일 내 {data_count}개의 frequency 데이터 발견")
            else:
                print("❌ 최근 7일 내 frequency 데이터가 없습니다.")
                return False
        
        print("\n" + "=" * 50)
        print("🎉 모든 테스트 통과! InfluxDB 연결이 정상입니다.")
        return True
        
    except Exception as e:
        print(f"\n❌ 오류 발생: {str(e)}")
        print("\n🔍 상세 오류 정보:")
        traceback.print_exc()
        return False
    finally:
        if 'client' in locals():
            client.close()

def test_simple_query():
    """
    간단한 쿼리 테스트
    """
    print("\n🧪 간단한 쿼리 테스트")
    print("=" * 30)
    
    try:
        client = InfluxDBClient(url=url, token=token, org=org)
        
        # 가장 간단한 쿼리
        query = f'''
        from(bucket: "{bucket}")
          |> range(start: -1h)
          |> filter(fn: (r) => r._measurement == "{measurement}")
          |> limit(n: 1)
        '''
        
        print("📡 쿼리 실행 중...")
        tables = client.query_api().query(query)
        
        record_count = 0
        for table in tables:
            for record in table.records:
                record_count += 1
                print(f"✅ 레코드 {record_count}:")
                print(f"   - 측정값: {record.get_measurement()}")
                print(f"   - 필드: {record.get_field()}")
                print(f"   - 값: {record.get_value()}")
                print(f"   - 시간: {record.get_time()}")
                print(f"   - 태그: {record.values}")
        
        if record_count == 0:
            print("❌ 쿼리 결과가 없습니다.")
        else:
            print(f"✅ 총 {record_count}개의 레코드를 찾았습니다.")
            
    except Exception as e:
        print(f"❌ 쿼리 테스트 실패: {str(e)}")
        traceback.print_exc()
    finally:
        if 'client' in locals():
            client.close()

if __name__ == "__main__":
    print("🚀 InfluxDB 연결 및 데이터 진단 도구")
    print("=" * 60)
    
    # 연결 테스트
    if test_connection():
        # 간단한 쿼리 테스트
        test_simple_query()
    else:
        print("\n❌ 연결 테스트 실패. 설정을 확인해주세요.")
    
    print("\n" + "=" * 60)
    print("🏁 진단 완료")
