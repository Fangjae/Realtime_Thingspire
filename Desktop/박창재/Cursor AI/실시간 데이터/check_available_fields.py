from influxdb_client import InfluxDBClient
import pandas as pd

# InfluxDB 접속 정보
url = "http://10.0.1.102:8086"
token = "jvyw9jfE078RCmOQQ_RjYjdTDQtJTIaaixqa2PlBGyr5KVIDUse-WodXBO2X8Zy3M6B0FxUgmFDlL4zRcflO1g=="
org = "e0ad1782e05d800c"
bucket = "accura_thingspire"
measurement = "accura_measurements"

def check_available_fields():
    client = None
    try:
        client = InfluxDBClient(url=url, token=token, org=org)
        
        # 연결 테스트
        health = client.health()
        if health.status != "pass":
            print(f"⚠️ InfluxDB 서버 상태: {health.status}")
            return
        
        print("🔍 InfluxDB에서 사용 가능한 모든 필드 확인 중...")
        
        # 모든 필드 조회
        query = f'''
        from(bucket: "{bucket}")
          |> range(start: -1h)
          |> filter(fn: (r) => r._measurement == "{measurement}")
          |> group(columns: ["_field"])
          |> distinct(column: "_field")
          |> sort(columns: ["_value"])
        '''
        
        result = client.query_api().query(query)
        
        all_fields = []
        for table in result:
            for record in table.records:
                all_fields.append(record.get_value())
        
        print(f"📊 총 {len(all_fields)}개의 필드 발견:")
        for field in sorted(all_fields):
            print(f"  - {field}")
        
        # 전류 관련 필드 찾기
        current_fields = [f for f in all_fields if 'current' in f.lower()]
        print(f"\n⚡ 전류 관련 필드 ({len(current_fields)}개):")
        for field in current_fields:
            print(f"  - {field}")
        
        # 역률 관련 필드 찾기
        pf_fields = [f for f in all_fields if 'pf' in f.lower() or 'power_factor' in f.lower()]
        print(f"\n🔋 역률 관련 필드 ({len(pf_fields)}개):")
        for field in pf_fields:
            print(f"  - {field}")
        
        # 전력 관련 필드 찾기
        power_fields = [f for f in all_fields if 'power' in f.lower() and 'pf' not in f.lower()]
        print(f"\n⚡ 전력 관련 필드 ({len(power_fields)}개):")
        for field in power_fields:
            print(f"  - {field}")
        
        # 전압 관련 필드 찾기
        voltage_fields = [f for f in all_fields if 'voltage' in f.lower() or 'volt' in f.lower()]
        print(f"\n🔌 전압 관련 필드 ({len(voltage_fields)}개):")
        for field in voltage_fields:
            print(f"  - {field}")
            
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
    finally:
        if client:
            client.close()

if __name__ == "__main__":
    check_available_fields()

