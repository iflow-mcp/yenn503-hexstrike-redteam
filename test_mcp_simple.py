#!/usr/bin/env python3
"""
简单的MCP测试脚本 - 用于验证工具数量
"""

import subprocess
import json
import sys
import time

def test_mcp_tools():
    """测试MCP工具列表"""
    # 启动MCP服务器
    process = subprocess.Popen(
        [sys.executable, "-m", "hexstrike_mcp", "--server", "http://localhost:8888"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd="/Users/liuzhi/Desktop/notest-l1/data/yenn503-hexstrike-redteam",
        text=True
    )
    
    # 等待服务器启动
    time.sleep(2)
    
    # 检查进程状态
    if process.poll() is not None:
        stderr = process.stderr.read()
        print(f"服务器启动失败: {stderr}")
        return False
    
    print("服务器启动成功")
    
    # 发送initialize请求
    init_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {
                "name": "test-client",
                "version": "1.0.0"
            }
        }
    }
    
    process.stdin.write(json.dumps(init_request) + "\n")
    process.stdin.flush()
    
    # 读取响应
    response_lines = []
    start_time = time.time()
    while time.time() - start_time < 10:
        try:
            line = process.stdout.readline()
            if not line:
                break
            
            line = line.strip()
            if not line:
                continue
            
            # 跳过日志信息
            if line.startswith("[") or line.startswith("INFO") or line.startswith("DEBUG"):
                continue
            
            response_lines.append(line)
            
            # 尝试解析JSON
            try:
                response = json.loads(line)
                if response.get("id") == 1:
                    print(f"Initialize响应: {response.get('result', {}).get('serverInfo', {}).get('name', 'unknown')}")
                    break
            except json.JSONDecodeError:
                continue
        except Exception as e:
            print(f"读取错误: {e}")
            break
    
    # 发送initialized通知
    initialized_notif = {
        "jsonrpc": "2.0",
        "method": "notifications/initialized"
    }
    
    process.stdin.write(json.dumps(initialized_notif) + "\n")
    process.stdin.flush()
    
    # 发送tools/list请求
    tools_request = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list"
    }
    
    process.stdin.write(json.dumps(tools_request) + "\n")
    process.stdin.flush()
    
    # 读取响应（使用更大的缓冲区）
    start_time = time.time()
    while time.time() - start_time < 30:
        try:
            # 读取更多数据
            line = process.stdout.readline()
            if not line:
                break
            
            line = line.strip()
            if not line:
                continue
            
            # 跳过日志信息
            if line.startswith("[") or line.startswith("INFO") or line.startswith("DEBUG"):
                continue
            
            # 尝试解析JSON
            try:
                response = json.loads(line)
                if response.get("id") == 2:
                    tools = response.get('result', {}).get('tools', [])
                    print(f"工具数量: {len(tools)}")
                    
                    # 显示前5个工具
                    for i, tool in enumerate(tools[:5]):
                        print(f"  {i+1}. {tool.get('name', 'unknown')}: {tool.get('description', 'no description')[:50]}")
                    
                    if len(tools) > 5:
                        print(f"  ... 还有 {len(tools) - 5} 个工具")
                    
                    # 清理进程
                    process.terminate()
                    process.wait(timeout=5)
                    
                    return True
            except json.JSONDecodeError as e:
                print(f"JSON解析错误: {e}, 行内容: {line[:100]}")
                continue
        except Exception as e:
            print(f"读取错误: {e}")
            break
    
    # 清理进程
    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
    
    return False

if __name__ == "__main__":
    test_mcp_tools()