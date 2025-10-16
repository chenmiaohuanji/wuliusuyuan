import requests
import json
import time
import hashlib

# API端点URL (本地环境)
BASE_URL = "http://127.0.0.1:5001"

# 用户提供的物流数据记录
SHIPMENT_IDS = ["SHIP-D2598C3B", "SHIP-52C400A1", "SHIP-ADE98821"]

# 测试发送传感器数据 - 支持自定义物流ID
def test_send_sensor_data(shipment_id=None, format_type='dict'):
    print(f"\n测试发送传感器数据 - {format_type}格式...")
    
    # 使用自定义物流ID或默认ID
    if not shipment_id:
        shipment_id = "SHIP-TEST-001"
    
    # 模拟传感器数据
    logistics_info = {
        "shipment_id": shipment_id,
        "status": "in_transit",
        "product_type": "electronics",
        "weight": 2.5,
        "quantity": 10,
        "当前位置": "仓库A",
        "温度": 25.5,
        "湿度": 60.2,
        "光照强度": 120,
        "震动": 0.1
    }
    
    # 元数据
    metadata = {
        "id": f"data-{int(time.time())}",
        "device_id": "device-001",
        "location": "仓库A",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "data_hash": hashlib.sha256(str(logistics_info).encode()).hexdigest()
    }
    
    # 根据格式类型构造请求数据
    if format_type == 'dict':
        # 直接发送字典格式
        payload = {
            "encrypted_content": logistics_info,
            "metadata": metadata
        }
    elif format_type == 'json_str':
        # 发送JSON字符串格式
        payload = {
            "encrypted_content": json.dumps(logistics_info),
            "metadata": metadata
        }
    
    try:
        # 发送POST请求
        print(f"发送物流ID: {shipment_id}")
        response = requests.post(f"{BASE_URL}/api/data/sensors", json=payload)
        response_data = response.json()
        
        print(f"响应状态码: {response.status_code}")
        print(f"响应内容: {json.dumps(response_data, ensure_ascii=False, indent=2)}")
        
        return response.status_code, response_data
    except Exception as e:
        print(f"发送请求失败: {str(e)}")
        return None, str(e)

# 测试获取所有物流数据
def test_get_shipments():
    print("\n测试获取所有物流数据...")
    try:
        response = requests.get(f"{BASE_URL}/api/data/shipments")
        response_data = response.json()
        
        print(f"响应状态码: {response.status_code}")
        print(f"物流数据数量: {len(response_data)}")
        
        if len(response_data) > 0:
            print("物流数据列表:")
            for shipment in response_data:
                print(f"- ID: {shipment.get('shipment_id')}, 状态: {shipment.get('status')}, 位置: {shipment.get('current_location')}")
        
        return response.status_code, response_data
    except Exception as e:
        print(f"获取数据失败: {str(e)}")
        return None, str(e)

# 测试获取特定物流数据
def test_get_specific_shipment(shipment_id):
    print(f"\n测试获取物流数据 {shipment_id}...")
    try:
        response = requests.get(f"{BASE_URL}/api/data/shipments/{shipment_id}")
        
        # 检查是否返回JSON
        try:
            response_data = response.json()
        except json.JSONDecodeError:
            response_data = {"message": response.text}
        
        print(f"响应状态码: {response.status_code}")
        print(f"响应内容: {json.dumps(response_data, ensure_ascii=False, indent=2)}")
        
        return response.status_code, response_data
    except Exception as e:
        print(f"获取数据失败: {str(e)}")
        return None, str(e)

# 测试清除所有数据
def test_clear_data():
    print("\n测试清除所有数据...")
    try:
        response = requests.post(f"{BASE_URL}/api/data/clear")
        response_data = response.json()
        
        print(f"响应状态码: {response.status_code}")
        print(f"响应内容: {json.dumps(response_data, ensure_ascii=False, indent=2)}")
        
        return response.status_code, response_data
    except Exception as e:
        print(f"清除数据失败: {str(e)}")
        return None, str(e)

# 测试用户提供的物流数据
def test_user_shipment_data():
    print("\n测试用户提供的物流数据...")
    results = {}
    
    for shipment_id in SHIPMENT_IDS:
        print(f"\n处理物流ID: {shipment_id}")
        # 发送物流数据
        status_code, response = test_send_sensor_data(shipment_id)
        results[shipment_id] = {"status_code": status_code, "response": response}
    
    # 验证数据是否成功存储
    print("\n验证物流数据是否成功存储:")
    _, all_shipments = test_get_shipments()
    
    # 检查特定ID的物流数据
    for shipment_id in SHIPMENT_IDS:
        test_get_specific_shipment(shipment_id)
    
    return results

# 主测试函数
def run_tests():
    print("开始测试API...")
    print(f"API基础URL: {BASE_URL}")
    print("="*50)
    
    # 1. 先清除数据
    test_clear_data()
    
    # 2. 使用不同格式测试发送数据
    print("\n" + "="*30 + " 格式测试 " + "="*30)
    test_send_sensor_data(format_type='dict')  # 测试字典格式
    test_send_sensor_data(format_type='json_str')  # 测试JSON字符串格式
    
    # 3. 测试用户提供的物流数据
    print("\n" + "="*30 + " 用户数据测试 " + "="*30)
    test_user_shipment_data()
    
    # 4. 最终验证所有数据
    print("\n" + "="*30 + " 最终验证 " + "="*30)
    test_get_shipments()
    
    print("\n" + "="*50)
    print("测试完成!")

if __name__ == "__main__":
    run_tests()