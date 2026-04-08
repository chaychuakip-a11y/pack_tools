import sys
import struct

def robust_decode(file_path):
    with open(file_path, "rb") as f:
        data = f.read()

    offset = 0
    while True:
        # mlf_sy 占用 16 bytes 的固定槽位
        idx = data.find(b'mlf_sy\x00', offset)
        if idx == -1:
            break
        
        # payload length 紧跟在 16 bytes 的 tail name 之后
        len_pos = idx + 16
        if len_pos + 4 <= len(data):
            payload_len = struct.unpack('<I', data[len_pos:len_pos+4])[0]
            
            # 过滤异常长度
            if 0 < payload_len < 10000:
                payload_pos = len_pos + 4
                payload = data[payload_pos:payload_pos+payload_len]
                
                # 回溯查找 key (uttid)
                key_area = data[max(0, idx-240):idx]
                utt_idx = key_area.rfind(b'utt')
                if utt_idx != -1:
                    key = key_area[utt_idx:].split(b'\x00')[0].decode('utf-8', errors='ignore')
                else:
                    key = "unknown"
                
                print(f"[{key}] (mlf_sy):")
                # 忽略残缺的中文字节以防抛出异常
                print(payload.decode('utf-8', errors='ignore').strip())
                print("-" * 20)
        
        offset = idx + 16

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(1)
    robust_decode(sys.argv[1])
