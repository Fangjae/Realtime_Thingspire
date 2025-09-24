from flask import Flask, render_template, jsonify, request
import pandas as pd
from influxdb_client import InfluxDBClient
from datetime import datetime, timedelta
import json
import threading
import time

# ----------------------------
# InfluxDB 접속 정보
# ----------------------------
url = "http://10.0.1.102:8086"
token = "jvyw9jfE078RCmOQQ_RjYjdTDQtJTIaaixqa2PlBGyr5KVIDUse-WodXBO2X8Zy3M6B0FxUgmFDlL4zRcflO1g=="
org = "e0ad1782e05d800c"
bucket = "accura_thingspire"
measurement = "accura_measurements"

app = Flask(__name__)

# 전역 변수로 최신 데이터 저장
latest_data = {
    'frequency': 0,
    'timestamp': datetime.now(),
    'data_points': []
}

def get_latest_multi_field_data():
    """
    InfluxDB에서 최신 여러 필드 데이터를 가져오는 함수 (3시간)
    """
    client = None
    try:
        client = InfluxDBClient(url=url, token=token, org=org)
        
        # 연결 테스트
        health = client.health()
        if health.status != "pass":
            print(f"⚠️ InfluxDB 서버 상태: {health.status}")
        
        # 최근 3시간 데이터 조회 (1분 단위) - 여러 필드
        fields = [
            "frequency", 
            "voltage_a", "voltage_b", "voltage_c", "voltage_avg_ln",
            "voltage_ab", "voltage_bc", "voltage_ca",
            "pf_a", "pf_b", "pf_c", "pf_total",
            "active_power_a", "active_power_b", "active_power_c", "active_power_total",
            "current_a", "current_b", "current_c", "current_avg",
            "thd_a", "thd_b", "thd_c"
        ]
        field_filter = " or ".join([f'r._field == "{field}"' for field in fields])
        
        query = f'''
        from(bucket: "{bucket}")
          |> range(start: -3h)
          |> filter(fn: (r) => r._measurement == "{measurement}")
          |> filter(fn: (r) => {field_filter})
          |> aggregateWindow(every: 1m, fn: mean, createEmpty: false)
          |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")
          |> sort(columns: ["_time"], desc: false)
        '''
        
        tables = client.query_api().query(query)
        
        data_points = []
        latest_values = {}
        latest_time = datetime.now()
        record_count = 0
        
        for table in tables:
            for record in table.records:
                record_count += 1
                timestamp = record.get_time()
                
                if timestamp:
                    # timezone 제거하고 한국 시간으로 변환
                    timestamp = pd.to_datetime(timestamp).tz_localize(None)
                    
                    # 각 필드 값 추출
                    point_data = {
                        'time': timestamp.strftime('%Y-%m-%d %H:%M:%S')
                    }
                    
                    for field in fields:
                        value = record.values.get(field)
                        if value is not None:
                            point_data[field] = float(value)
                            latest_values[field] = float(value)
                        else:
                            point_data[field] = None
                    
                    data_points.append(point_data)
                    
                    # 최신 데이터 업데이트
                    if timestamp > latest_time:
                        latest_time = timestamp
        
        print(f"📊 최근 3시간 데이터: {record_count}개 레코드 중 {len(data_points)}개 유효")
        
        # 최대 180개 데이터 포인트만 유지 (3시간 * 1분)
        if len(data_points) > 180:
            data_points = data_points[-180:]
        
        if not data_points:
            print("⚠️ 최근 3시간 내 데이터가 없습니다.")
            return None
        
        return {
            'latest_values': latest_values,
            'timestamp': latest_time,
            'data_points': data_points
        }
        
    except Exception as e:
        print(f"❌ 데이터 조회 중 오류: {str(e)}")
        import traceback
        traceback.print_exc()
        return None
    finally:
        if client:
            client.close()

def get_weekly_multi_field_data():
    """
    InfluxDB에서 1주일치 여러 필드 데이터를 가져오는 함수
    """
    try:
        client = InfluxDBClient(url=url, token=token, org=org)
        
        # 1주일 데이터 조회 (1분 단위) - 여러 필드
        fields = [
            "frequency", 
            "voltage_a", "voltage_b", "voltage_c", "voltage_avg_ln",
            "voltage_ab", "voltage_bc", "voltage_ca",
            "pf_a", "pf_b", "pf_c", "pf_total",
            "active_power_a", "active_power_b", "active_power_c", "active_power_total",
            "current_a", "current_b", "current_c", "current_avg",
            "thd_a", "thd_b", "thd_c"
        ]
        field_filter = " or ".join([f'r._field == "{field}"' for field in fields])
        
        query = f'''
        from(bucket: "{bucket}")
          |> range(start: -7d)
          |> filter(fn: (r) => r._measurement == "{measurement}")
          |> filter(fn: (r) => {field_filter})
          |> aggregateWindow(every: 1m, fn: mean, createEmpty: false)
          |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")
          |> sort(columns: ["_time"], desc: false)
        '''
        
        tables = client.query_api().query(query)
        
        data_points = []
        
        for table in tables:
            for record in table.records:
                timestamp = record.get_time()
                
                if timestamp:
                    # timezone 제거하고 한국 시간으로 변환
                    timestamp = pd.to_datetime(timestamp).tz_localize(None)
                    
                    # 각 필드 값 추출
                    point_data = {
                        'time': timestamp.strftime('%Y-%m-%d %H:%M:%S')
                    }
                    
                    for field in fields:
                        value = record.values.get(field)
                        if value is not None:
                            point_data[field] = float(value)
                        else:
                            point_data[field] = None
                    
                    data_points.append(point_data)
        
        return data_points
        
    except Exception as e:
        print(f"❌ 주간 데이터 조회 중 오류: {str(e)}")
        return []
    finally:
        if 'client' in locals():
            client.close()

def data_update_thread():
    """
    백그라운드에서 데이터를 주기적으로 업데이트하는 스레드
    """
    global latest_data
    
    while True:
        try:
            new_data = get_latest_multi_field_data()
            if new_data:
                latest_data = new_data
                latest_values = new_data.get('latest_values', {})
                print(f"📊 데이터 업데이트: {latest_values.get('frequency', 0):.3f} Hz at {new_data['timestamp']}")
        except Exception as e:
            print(f"❌ 데이터 업데이트 중 오류: {str(e)}")
        
        # 30초마다 업데이트
        time.sleep(30)

@app.route('/')
def index():
    """
    메인 대시보드 페이지
    """
    return render_template('frequency_dashboard.html')

@app.route('/api/latest')
def api_latest():
    """
    최신 frequency 데이터 API
    """
    return jsonify(latest_data)

@app.route('/api/weekly')
def api_weekly():
    """
    주간 여러 필드 데이터 API
    """
    weekly_data = get_weekly_multi_field_data()
    return jsonify(weekly_data)

@app.route('/api/export', methods=['POST'])
def api_export():
    """
    주간 여러 필드 데이터를 Excel로 내보내기 API
    """
    try:
        weekly_data = get_weekly_multi_field_data()
        
        if not weekly_data:
            return jsonify({'success': False, 'message': '데이터가 없습니다.'})
        
        # DataFrame 생성
        df = pd.DataFrame(weekly_data)
        df['time'] = pd.to_datetime(df['time'])
        
        # Excel 파일로 저장
        filename = f"multi_field_data_1week_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        df.to_excel(filename, index=False, sheet_name='Multi_Field_Data')
        
        return jsonify({
            'success': True, 
            'message': f'Excel 파일이 생성되었습니다: {filename}',
            'filename': filename,
            'data_count': len(weekly_data)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'오류 발생: {str(e)}'})

@app.route('/api/stats')
def api_stats():
    """
    통계 정보 API
    """
    try:
        weekly_data = get_weekly_multi_field_data()
        
        if not weekly_data:
            return jsonify({'success': False, 'message': '데이터가 없습니다.'})
        
        df = pd.DataFrame(weekly_data)
        fields = [
            "frequency", 
            "voltage_a", "voltage_b", "voltage_c", "voltage_avg_ln",
            "voltage_ab", "voltage_bc", "voltage_ca",
            "pf_a", "pf_b", "pf_c", "pf_total",
            "active_power_a", "active_power_b", "active_power_c", "active_power_total",
            "current_a", "current_b", "current_c", "current_avg",
            "thd_a", "thd_b", "thd_c"
        ]
        
        stats = {
            'success': True,
            'count': len(df),
            'latest_time': latest_data['timestamp'].strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # 각 필드별 통계 계산
        for field in fields:
            if field in df.columns:
                field_data = df[field].dropna()
                if len(field_data) > 0:
                    stats[field] = {
                        'mean': float(field_data.mean()),
                        'min': float(field_data.min()),
                        'max': float(field_data.max()),
                        'std': float(field_data.std()),
                        'latest': float(latest_data.get('latest_values', {}).get(field, 0))
                    }
                else:
                    stats[field] = {
                        'mean': 0, 'min': 0, 'max': 0, 'std': 0, 'latest': 0
                    }
            else:
                stats[field] = {
                    'mean': 0, 'min': 0, 'max': 0, 'std': 0, 'latest': 0
                }
        
        return jsonify(stats)
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'오류 발생: {str(e)}'})

if __name__ == '__main__':
    # 백그라운드 데이터 업데이트 스레드 시작
    update_thread = threading.Thread(target=data_update_thread, daemon=True)
    update_thread.start()
    
    print("🚀 Frequency 실시간 대시보드 시작")
    print("📡 InfluxDB 연결 정보:")
    print(f"   - URL: {url}")
    print(f"   - Bucket: {bucket}")
    print(f"   - Measurement: {measurement}")
    print("🌐 웹 대시보드: http://localhost:5000")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
