import sys

def extract_first_mi_record(pak_file):
    with open(pak_file, "rb") as f:
        # skip the 16-byte pak file header
        f.seek(16)
        
        # extract exactly the first mi record (utt001)
        # mi header size = 240 bytes (4 + 4 + 232)
        # tails size for utt001 = 105 bytes (from hexdump: 69 00 00 00)
        # total record size = 345 bytes
        mi_record = f.read(345)
        
        # output pure mi record to stdout
        sys.stdout.buffer.write(mi_record)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(1)
    extract_first_mi_record(sys.argv[1])
