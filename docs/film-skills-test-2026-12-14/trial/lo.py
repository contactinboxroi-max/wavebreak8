import socket, fcntl, struct, sys, os
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
ifr = struct.pack('16sH14s', b'lo', socket.AF_INET, b'\x00\x00' + socket.inet_aton('127.0.0.1') + b'\x00' * 8)
try: fcntl.ioctl(s, 0x8916, ifr)  # SIOCSIFADDR
except Exception as e: print('addr', e, file=sys.stderr)
ifr = struct.pack('16sH14s', b'lo', socket.AF_INET, b'\x00\x00' + socket.inet_aton('255.0.0.0') + b'\x00' * 8)
try: fcntl.ioctl(s, 0x891c, ifr)  # SIOCSIFNETMASK
except Exception as e: print('mask', e, file=sys.stderr)
ifr = struct.pack('16sH', b'lo', 0x1 | 0x8 | 0x40)
try: fcntl.ioctl(s, 0x8914, ifr)  # SIOCSIFFLAGS
except Exception as e: print('flags', e, file=sys.stderr)
os.execvp(sys.argv[1], sys.argv[1:])
