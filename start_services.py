import subprocess
import time
import sys
import os


def start_services(start_sensor_stream=False):
    try:
        print("正在启动Flask后端API...")
        api_process = subprocess.Popen(
            [sys.executable, "app.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            encoding='utf-8'
        )

        print("正在启动Dash前端仪表盘...")
        dashboard_process = subprocess.Popen(
            [sys.executable, "dashboard.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            encoding='utf-8'
        )

        sensor_stream_process = None
        if start_sensor_stream:
            print("正在启动模拟传感器数据流服务...")
            sensor_stream_process = subprocess.Popen(
                [sys.executable, "simulated_sensor_stream.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                encoding='utf-8'
            )
        else:
            print("模拟传感器数据流服务未启动（可通过参数--with-sensors启动）")

        # 打印一些输出信息以便调试
        time.sleep(3)  # 等待服务启动

        print("\n服务已启动，请访问以下地址：")
        print("- 后端API: http://localhost:5001")
        print("- 前端仪表盘: http://localhost:8051")
        if start_sensor_stream:
            print("\n模拟传感器数据流服务正在运行，定期生成和上传数据...")
        print("\n按Ctrl+C停止所有服务...")

        # 持续监控进程状态
        while True:
            time.sleep(1)
            # 检查进程是否还在运行
            if api_process.poll() is not None:
                print("\n后端API服务已停止，错误信息：")
                try:
                    print(api_process.stderr.read())
                except Exception as e:
                    print(f"读取错误信息时发生异常: {e}")
                dashboard_process.terminate()
                if sensor_stream_process:
                    sensor_stream_process.terminate()
                break
            if dashboard_process.poll() is not None:
                print("\n前端仪表盘服务已停止，错误信息：")
                try:
                    print(dashboard_process.stderr.read())
                except Exception as e:
                    print(f"读取错误信息时发生异常: {e}")
                api_process.terminate()
                if sensor_stream_process:
                    sensor_stream_process.terminate()
                break
            if sensor_stream_process and sensor_stream_process.poll() is not None:
                print("\n模拟传感器数据流服务已停止，错误信息：")
                try:
                    print(sensor_stream_process.stderr.read())
                except Exception as e:
                    print(f"读取错误信息时发生异常: {e}")
                # 数据流服务停止不影响其他服务
    except KeyboardInterrupt:
        print("\n正在停止所有服务...")
        api_process.terminate()
        dashboard_process.terminate()
        if sensor_stream_process:
            sensor_stream_process.terminate()
        print("所有服务已停止")
    except Exception as e:
        print(f"启动服务时发生错误: {e}")
        if 'api_process' in locals():
            api_process.terminate()
        if 'dashboard_process' in locals():
            dashboard_process.terminate()
        if 'sensor_stream_process' in locals() and sensor_stream_process:
            sensor_stream_process.terminate()


if __name__ == "__main__":
    # 解析命令行参数
    start_sensor_stream = False
    if len(sys.argv) > 1 and sys.argv[1] == "--with-sensors":
        start_sensor_stream = True
    
    start_services(start_sensor_stream)