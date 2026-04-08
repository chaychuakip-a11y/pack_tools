import struct
import sys

def record_reader(pak_file):
    with open(pak_file, 'rb') as f:
        content = f.read()
    
    # 查找所有 Record 的起始标志 0x69
    offset = 0
    while offset < len(content):
        # 寻找标志位 69 00 00 00
        start = content.find(b'\x69\x00\x00\x00', offset)
        if start == -1: break
        
        # 提取 Key (假设 Key 在标志位后 8 字节处)
        key_pos = start + 8
        key = content[key_pos:key_pos+32].split(b'\x00')[0]
        
        # 在该 Record 范围内寻找 Tail (如 mlf_sy, WAV)
        # 这里演示寻找两个特征性的 Tail
        for tail_name in [b'mlf_sy', b'WAV']:
            tail_pos = content.find(tail_name, start, start + 512) # 限制搜索范围
            if tail_pos != -1:
                # 假设长度字段在 Tail 名称后 16 字节处 (基于 hexdump 观察)
                len_pos = tail_pos + 16
                if len_pos + 4 <= len(content):
                    data_len = struct.unpack('<I', content[len_pos:len_pos+4])[0]
                    data_pos = len_pos + 4
                    data = content[data_pos:data_pos + data_len]
                    
                    yield key, tail_name, data
        
        offset = start + 4

def output_to_stream(key, tail, data):
    """
    格式化为 selecttail 期望的二进制流格式
    """
    sys.stdout.buffer.write(struct.pack('<I', len(key)))
    sys.stdout.buffer.write(key)
    sys.stdout.buffer.write(struct.pack('<I', len(tail)))
    sys.stdout.buffer.write(tail)
    sys.stdout.buffer.write(struct.pack('<I', len(data)))
    sys.stdout.buffer.write(data)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python reader.py out.pak")
        sys.exit(1)
        
    for k, t, d in record_reader(sys.argv[1]):
        output_to_stream(k, t, d)
    sys.stdout.buffer.flush()