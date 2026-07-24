from netmiko import ConnectHandler
from typing import Optional, List
from contextlib import contextmanager
from datetime import datetime
import os
import time
import re


ERROR_KEYWORDS = [
    "Error:",
    "% ",
    "error: ",
    "Invalid input",           
    "Unrecognized command",    
    "syntax error",            
    "Ambiguous command",       
    "Incomplete command",      
    "Too many parameters",
    "Parse error"              
]


def _parse_commands(command_str: str) -> List[str]:
    return [cmd for cmd in command_str.strip().split('\n') if cmd.strip()]


def _check_command_error(cmd_output: str) -> Optional[str]:
    for keyword in ERROR_KEYWORDS:
        if keyword in cmd_output:
            for line in cmd_output.strip().split('\n'):
                if keyword in line:
                    return line.strip()
    return None

# 尝试禁用分页，返回是否成功,失败时返回False,成功时返回True
def _try_disable_paging(conn: ConnectHandler) -> bool:
    paging_commands = [
        "terminal length 0",
        "screen-length 0 temporary",
        "screen-length 0",
        "screen-length disable",
        "set terminal length 0",
        "set length 0",
        "no page",
        "length 0",
        "set screen-length 0",
        "screen-length 0 permanent",
        "no screen-length",
        "page-break off",
        "disable pagination"
    ]
    
    for cmd in paging_commands:
        try:
            cmd_output = conn.send_command(cmd, read_timeout=5)
            
            if cmd_output is None:
                cmd_output = ""
            
            error_msg = _check_command_error(cmd_output)
            
            if error_msg:
                continue
            
            return True
        except Exception:
            continue
    return False


def strip_abnormal_indent(text, space_threshold=8, control_char_threshold=5):
    """
    清理异常行：
    - 如果行首连续空格数 >= space_threshold，则顶格输出内容。
    - 如果行首控制字符（非打印字符）数量 >= control_char_threshold，也顶格输出内容。
    - 删除纯空白行。
    - 其他行原样保留。
    """
    lines = text.splitlines()
    result = []
    # 匹配控制字符（ASCII 0x00-0x1F 除 \t 外，以及 0x7F DEL）
    control_char_re = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]')
    
    for line in lines:
        stripped = line.strip()
        if stripped == "":
            continue
        
        # 统计前导空格数
        leading_spaces = len(line) - len(line.lstrip(' '))
        
        # 统计行首连续控制字符的数量
        leading_controls = 0
        for ch in line:
            if control_char_re.match(ch):
                leading_controls += 1
            else:
                break
        
        # 判断是否异常
        if leading_spaces >= space_threshold or leading_controls >= control_char_threshold:
            # 进一步清理：如果内容中仍夹杂控制字符，顺便移除
            clean_content = control_char_re.sub('', stripped)
            result.append(clean_content)
        else:
            result.append(line)
    return '\n'.join(result)

# 自动处理分页
def _auto_handle_paging(conn,cmd) -> str:
    prompt = conn.find_prompt()
    conn.write_channel(cmd + "\n")
    time.sleep(5)  # 等待命令执行
   
    output = ""
    channel_output = conn.read_channel() 
    # 移除配置命令之前的登录信息
    start_record = False
    lines = channel_output.splitlines()
    for line in lines:
        if cmd in line:
            start_record = True
        if start_record:
            output += line + "\n"
        else:
            continue

    more_pattern = re.compile(r"-+\s*More\s*-+")
    more_match = more_pattern.search(output)
    
    # 处理分页
    while more_match:
        # 发送空格翻页
        conn.write_channel(" ")
        time.sleep(1)
        # 读取新的输出
        channel_output = conn.read_channel()
        output += channel_output
        # 检查是否还有更多分页
        more_match = more_pattern.search(channel_output)
    
    # 清理数据
    # 移除所有分页标记
    output = more_pattern.sub("", output)
    output = output.replace(prompt, "")
    output = output.replace(cmd, "")
    output = strip_abnormal_indent(output)
    return output

def _enter_config_mode(conn, commands: List[str]):
    for cmd in commands:
        conn.send_command_timing(cmd, read_timeout=60, delay_factor=2)


def _execute_commands(conn, commands: List[str]) -> str:
    output_lines = []
    for command in commands:
        cmd_output = conn.send_command_timing(command, read_timeout=60, delay_factor=2)
        
        error_msg = _check_command_error(cmd_output)
        if error_msg:
            raise Exception(f"执行命令 '{command}' 失败: {error_msg}")

        output_lines.append(f"执行命令: {command}\n{cmd_output}")

    return "\n".join(output_lines) + "\n"


def _save_config(conn, commands: List[str]):
    for cmd in commands:
        
        conn.send_command_timing(cmd, read_timeout=60, delay_factor=2)

@contextmanager
def _connect_device(device: dict, device_type: str, protocol: str = "ssh"):
    ip = device.get("ip")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "log")
    os.makedirs(log_dir, exist_ok=True)
    
    session_log_file = os.path.join(log_dir, f"session_{ip}_{timestamp}.log")
    
    netmiko_device_type = device_type
    if protocol == "telnet":
        if device_type == "hillstone_stoneos":
            netmiko_device_type = "generic_telnet"
        else:
            netmiko_device_type = f"{device_type}_telnet"
    
    net_connect = ConnectHandler(
        device_type=netmiko_device_type,
        host=ip,
        username=device.get("username"),
        password=device.get("password"),
        session_log=session_log_file,
        conn_timeout=60
    )

    net_connect.ansi_escape_codes = True

    try:
        yield net_connect
    finally:
        net_connect.disconnect()


def backup_device_config(device: dict, manufacturer: object) -> tuple[Optional[str], Optional[str]]:
    device_type = manufacturer.device_type
    protocol = device.get("protocol", "ssh")
    
    try:
        backup_commands = _parse_commands(manufacturer.backup_command)
        output = []
        with _connect_device(device, device_type, protocol) as conn:
            for cmd in backup_commands:
                if device_type == "generic":
                    if _try_disable_paging(conn):
                        cmd_output = conn.send_command(cmd, read_timeout=30, delay_factor=2)
                        output.append(cmd_output)
                    else:
                        cmd_output = _auto_handle_paging(conn, cmd)
                        output.append(cmd_output) 
                else:
                    # 第一级：使用 netmiko 默认分页处理
                    cmd_output = conn.send_command(cmd, read_timeout=30, delay_factor=2)
                    
                    # 检查命令输出是否包含分页提示
                    if "More" in cmd_output:
                        # 第二级：尝试禁用分页后重新执行
                        if _try_disable_paging(conn):
                            cmd_output = conn.send_command(cmd, read_timeout=30, delay_factor=2)
                        else:
                            cmd_output = _auto_handle_paging(conn, cmd)
                    
                    output.append(cmd_output)
        
        return "\n".join(output) + "\n", None
    
    except Exception as e:
        return None, f"备份设备配置失败: {str(e)}"


def deploy_config(device: dict, commands: List[str], manufacturer: object) -> tuple[Optional[str], Optional[str]]:
    device_type = manufacturer.device_type
    protocol = device.get("protocol", "ssh")
    
    try:
        enter_config_commands = _parse_commands(manufacturer.enter_config_command)
        save_config_commands = _parse_commands(manufacturer.save_config_command)

        with _connect_device(device, device_type, protocol) as conn:
            _enter_config_mode(conn, enter_config_commands)
            output = _execute_commands(conn, commands)
            _save_config(conn, save_config_commands)

        return output, None
    
    except Exception as e:
        return None, f"下发配置失败: {str(e)}"

