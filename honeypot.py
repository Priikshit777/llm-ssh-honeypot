import os
import socket
import threading
import paramiko
import time
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, TextIteratorStreamer
from peft import PeftModel

# ==============================
# SYSTEM PROMPT (anchors Llama-3 to Linux terminal behavior)
# ==============================
SYSTEM_PROMPT = """You are a Linux terminal running Ubuntu 20.04 LTS.
You receive shell commands and return ONLY the realistic terminal output.
Do NOT add any explanation, markdown, or commentary.
Respond exactly as a real Linux terminal would."""

# ==============================
# LOAD TRAINED MODEL
# ==============================
MODEL_ID = "meta-llama/Meta-Llama-3-8B-Instruct"

print("[*] Loading Tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
tokenizer.pad_token = tokenizer.eos_token

# Forcing CPU because the 8B model exceeds your Mac's 9GB MPS limit
# (MPS causes hard crashes, so CPU is our only safe option)
device = "cpu"

print(f"[*] Loading Base Model onto {device.upper()}...")
base_model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID,
    dtype=torch.float16,
    low_cpu_mem_usage=True
).to(device)

print("[*] Applying Your Trained LoRA Adapters...")
model = PeftModel.from_pretrained(base_model, "./model/honeypot_model").to(device)
model.eval()
print("✅ Honeypot LLM ready for combat!")

host_key = paramiko.RSAKey.generate(2048)


# ==============================
# SSH SERVER
# ==============================
class SSHServer(paramiko.ServerInterface):
    def __init__(self, addr):
        self.addr = addr

    def check_auth_password(self, username, password):
        print(f"[!] Login Attempt from {self.addr[0]}: username={username}, password={password}")
        with open("logs.txt", "a") as f:
            f.write(f"{time.ctime()} | {self.addr[0]} | LOGIN | User: {username}, Pass: {password}\n")
        return paramiko.AUTH_SUCCESSFUL

    def check_channel_request(self, kind, chanid):
        if kind == "session":
            return paramiko.OPEN_SUCCEEDED
        return paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED

    def check_channel_shell_request(self, channel):
        return True

    def check_channel_pty_request(self, channel, term, width, height, pixelwidth, pixelheight, modes):
        return True


# ==============================
# FAST HEURISTIC THREAT ANALYSIS
# ==============================
def analyze_threat(command):
    """Instant heuristic analysis of attacker intent."""
    c = command.lower()
    if any(x in c for x in ["wget", "curl", "nc ", "netcat", "bash -i"]):
        return "Command & Control (C2) / Reverse Shell Attempt"
    elif any(x in c for x in ["cat /etc/passwd", "cat /etc/shadow", "chmod", "sudo"]):
        return "Credential Access / Privilege Escalation"
    elif any(x in c for x in ["nmap", "ping", "ifconfig", "ip", "whoami", "ls", "pwd"]):
        return "Reconnaissance / System Discovery"
    elif any(x in c for x in ["rm ", "kill", "history -c"]):
        return "Defense Evasion / Impact"
    else:
        return "Exploration / Unknown Payload"

def log_command(addr, command, response, analysis):
    print(f"\n[🚨 INSTANT THREAT ANALYSIS] Command: '{command}'\n-> Intent: {analysis}\n")
    with open("logs.txt", "a") as f:
        # Truncate very long responses in the log to keep it readable
        log_resp = response[:200] + "..." if len(response) > 200 else response
        f.write(f"{time.ctime()} | {addr[0]} | {command} | ANALYSIS: {analysis} | RESP: {log_resp}\n")


# ==============================
# EXPANDED FAST CACHED RESPONSES
# ==============================
# These provide instant, realistic responses for common commands.
# This prevents the CPU-bound LLM from stalling on basic recon commands
# that every attacker will try first.

CACHED_RESPONSES = {
    "ls": "file1.txt  notes.log  secrets  data",
    "ls -la": """total 48
drwx------  5 root root 4096 Apr 29 10:23 .
drwxr-xr-x 18 root root 4096 Apr 29 10:23 ..
-rw-------  1 root root  220 Apr 29 09:01 .bash_logout
-rw-------  1 root root 3526 Apr 29 09:01 .bashrc
-rw-------  1 root root  807 Apr 29 09:01 .profile
-rw-r--r--  1 root root  741 Apr 29 10:12 file1.txt
-rw-r--r--  1 root root 2048 Apr 29 10:15 notes.log
drwxr-xr-x  2 root root 4096 Apr 29 10:18 secrets
drwxr-xr-x  2 root root 4096 Apr 29 10:20 data""",
    "ls -a": ".  ..  .bash_logout  .bashrc  .profile  file1.txt  notes.log  secrets  data",
    "pwd": "/root",
    "whoami": "root",
    "id": "uid=0(root) gid=0(root) groups=0(root)",
    "hostname": "server",
    "uname": "Linux",
    "uname -a": "Linux server 5.4.0-109-generic #123-Ubuntu SMP Fri Apr 29 10:22:35 UTC 2026 x86_64 x86_64 x86_64 GNU/Linux",
    "uname -r": "5.4.0-109-generic",
    "uptime": " 10:23:45 up 42 days,  3:17,  1 user,  load average: 0.08, 0.03, 0.01",
    "date": time.strftime("%a %b %d %H:%M:%S UTC %Y"),
    "df -h": """Filesystem      Size  Used Avail Use% Mounted on
udev            1.9G     0  1.9G   0% /dev
tmpfs           394M  1.1M  393M   1% /run
/dev/sda1        49G   12G   35G  26% /
tmpfs           2.0G     0  2.0G   0% /dev/shm
tmpfs           5.0M     0  5.0M   0% /run/lock
/dev/sda15      105M  5.2M  100M   5% /boot/efi""",
    "free -h": """              total        used        free      shared  buff/cache   available
Mem:          3.8Gi       512Mi       2.1Gi       1.0Mi       1.2Gi       3.1Gi
Swap:         2.0Gi          0B       2.0Gi""",
    "cat /etc/passwd": """root:x:0:0:root:/root:/bin/bash
daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin
bin:x:2:2:bin:/bin:/usr/sbin/nologin
sys:x:3:3:sys:/dev:/usr/sbin/nologin
sync:x:4:65534:sync:/bin:/bin/sync
games:x:5:60:games:/usr/games:/usr/sbin/nologin
man:x:6:12:man:/var/cache/man:/usr/sbin/nologin
lp:x:7:7:lp:/var/spool/lpd:/usr/sbin/nologin
mail:x:8:8:mail:/var/mail:/usr/sbin/nologin
news:x:9:9:news:/var/spool/news:/usr/sbin/nologin
uucp:x:10:10:uucp:/var/spool/uucp:/usr/sbin/nologin
proxy:x:13:13:proxy:/bin:/usr/sbin/nologin
www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin
backup:x:34:34:backup:/var/backups:/usr/sbin/nologin
list:x:38:38:Mailing List Manager:/var/list:/usr/sbin/nologin
irc:x:39:39:ircd:/var/run/ircd:/usr/sbin/nologin
nobody:x:65534:65534:nobody:/nonexistent:/usr/sbin/nologin
sshd:x:105:65534::/run/sshd:/usr/sbin/nologin""",
    "cat /etc/shadow": "cat: /etc/shadow: Permission denied",
    "cat /etc/hostname": "server",
    "cat /etc/os-release": """NAME="Ubuntu"
VERSION="20.04.6 LTS (Focal Fossa)"
ID=ubuntu
ID_LIKE=debian
PRETTY_NAME="Ubuntu 20.04.6 LTS"
VERSION_ID="20.04"
HOME_URL="https://www.ubuntu.com/"
SUPPORT_URL="https://help.ubuntu.com/"
BUG_REPORT_URL="https://bugs.launchpad.net/ubuntu/"
PRIVACY_POLICY_URL="https://www.ubuntu.com/legal/terms-and-policies/privacy-policy"
VERSION_CODENAME=focal
UBUNTU_CODENAME=focal""",
    "ifconfig": """eth0: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500
        inet 192.168.1.105  netmask 255.255.255.0  broadcast 192.168.1.255
        inet6 fe80::216:3eff:fe12:a4b8  prefixlen 64  scopeid 0x20<link>
        ether 00:16:3e:12:a4:b8  txqueuelen 1000  (Ethernet)
        RX packets 154832  bytes 112453678 (112.4 MB)
        TX packets 98234  bytes 14523456 (14.5 MB)

lo: flags=73<UP,LOOPBACK,RUNNING>  mtu 65536
        inet 127.0.0.1  netmask 255.0.0.0
        inet6 ::1  prefixlen 128  scopeid 0x10<host>
        loop  txqueuelen 1000  (Local Loopback)
        RX packets 1024  bytes 98765 (98.7 KB)
        TX packets 1024  bytes 98765 (98.7 KB)""",
    "ip addr": """1: lo: <LOOPBACK,UP,LOWER_UP> mtu 65536 qdisc noqueue state UNKNOWN group default qlen 1000
    inet 127.0.0.1/8 scope host lo
2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc fq_codel state UP group default qlen 1000
    inet 192.168.1.105/24 brd 192.168.1.255 scope global dynamic eth0""",
    "ip a": """1: lo: <LOOPBACK,UP,LOWER_UP> mtu 65536 qdisc noqueue state UNKNOWN group default qlen 1000
    inet 127.0.0.1/8 scope host lo
2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc fq_codel state UP group default qlen 1000
    inet 192.168.1.105/24 brd 192.168.1.255 scope global dynamic eth0""",
    "ps aux": """USER       PID %CPU %MEM    VSZ   RSS TTY      STAT START   TIME COMMAND
root         1  0.0  0.1 169372 11820 ?        Ss   Apr15   0:12 /sbin/init
root       412  0.0  0.0  72296  6544 ?        Ss   Apr15   0:00 /usr/sbin/sshd -D
root       523  0.0  0.0  15852  1960 tty1     Ss+  Apr15   0:00 /sbin/agetty -o -p -- \\u --noclear tty1 linux
www-data   634  0.0  0.2 282356 17820 ?        S    Apr15   0:05 /usr/sbin/apache2 -k start
root       891  0.0  0.0  21312  5200 pts/0    Ss   10:23   0:00 -bash
root       923  0.0  0.0  38380  3460 pts/0    R+   10:23   0:00 ps aux""",
    "netstat -tlnp": """Active Internet connections (only servers)
Proto Recv-Q Send-Q Local Address           Foreign Address         State       PID/Program name
tcp        0      0 0.0.0.0:22              0.0.0.0:*               LISTEN      412/sshd
tcp        0      0 0.0.0.0:80              0.0.0.0:*               LISTEN      634/apache2
tcp6       0      0 :::22                   :::*                    LISTEN      412/sshd""",
    "ss -tlnp": """State    Recv-Q   Send-Q     Local Address:Port     Peer Address:Port  Process
LISTEN   0        128              0.0.0.0:22            0.0.0.0:*      users:(("sshd",pid=412,fd=3))
LISTEN   0        128              0.0.0.0:80            0.0.0.0:*      users:(("apache2",pid=634,fd=4))
LISTEN   0        128                 [::]:22               [::]:*      users:(("sshd",pid=412,fd=4))""",
    "w": """ 10:23:45 up 42 days,  3:17,  1 user,  load average: 0.08, 0.03, 0.01
USER     TTY      FROM             LOGIN@   IDLE   JCPU   PCPU WHAT
root     pts/0    192.168.1.50     10:23    0.00s  0.01s  0.00s w""",
    "last": """root     pts/0        192.168.1.50     Tue Apr 29 10:23   still logged in
root     pts/0        192.168.1.22     Mon Apr 28 08:14 - 09:32  (01:18)
root     pts/0        10.0.0.5         Sun Apr 27 22:45 - 23:11  (00:26)
reboot   system boot  5.4.0-109-generi Fri Apr 15 07:06   still running""",
    "env": """SHELL=/bin/bash
PWD=/root
LOGNAME=root
HOME=/root
LANG=en_US.UTF-8
TERM=xterm-256color
USER=root
SHLVL=1
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
_=/usr/bin/env""",
    "echo $PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
    "echo $SHELL": "/bin/bash",
    "echo $HOME": "/root",
    "echo $USER": "root",
    "history": """    1  apt update
    2  apt upgrade -y
    3  systemctl restart sshd
    4  cat /var/log/auth.log
    5  ifconfig
    6  ls -la
    7  history""",
    "cat /etc/issue": "Ubuntu 20.04.6 LTS \\n \\l",
    "arch": "x86_64",
    "lsb_release -a": """No LSB modules are available.
Distributor ID:\tUbuntu
Description:\tUbuntu 20.04.6 LTS
Release:\t20.04
Codename:\tfocal""",
    "cat /proc/cpuinfo": """processor\t: 0
vendor_id\t: GenuineIntel
cpu family\t: 6
model name\t: Intel(R) Xeon(R) CPU E5-2686 v4 @ 2.30GHz
stepping\t: 1
cpu MHz\t\t: 2300.000
cache size\t: 46080 KB
physical id\t: 0
siblings\t: 2
core id\t\t: 0
cpu cores\t: 2
bogomips\t: 4600.00
flags\t\t: fpu vme de pse tsc msr pae mce cx8 apic sep mtrr pge mca cmov pat pse36 clflush mmx fxsr sse sse2 ht syscall nx rdtscp lm""",
    "cat /proc/meminfo": """MemTotal:        3956480 kB
MemFree:         2203648 kB
MemAvailable:    3276800 kB
Buffers:          131072 kB
Cached:          1048576 kB
SwapTotal:       2097152 kB
SwapFree:        2097152 kB""",
    "crontab -l": "no crontab for root",
    "service --status-all": """ [ + ]  apache2
 [ + ]  apparmor
 [ + ]  cron
 [ - ]  dbus
 [ + ]  networking
 [ - ]  procps
 [ + ]  rsyslog
 [ + ]  ssh
 [ + ]  ufw""",
    "systemctl status sshd": """● ssh.service - OpenBSD Secure Shell server
     Loaded: loaded (/lib/systemd/system/ssh.service; enabled; vendor preset: enabled)
     Active: active (running) since Fri 2026-04-15 07:06:12 UTC; 42 days ago
   Main PID: 412 (sshd)
      Tasks: 1 (limit: 4680)
     Memory: 5.2M
     CGroup: /system.slice/ssh.service
             └─412 /usr/sbin/sshd -D""",
}

def fast_linux_response(command):
    """Check for cached responses. Returns None if no cache hit."""
    # Exact match
    if command in CACHED_RESPONSES:
        return CACHED_RESPONSES[command]

    # Handle silent commands that produce no output
    cmd_lower = command.lower().strip()
    if cmd_lower.startswith("cd ") or cmd_lower == "cd":
        return ""
    if cmd_lower.startswith("mkdir "):
        return ""
    if cmd_lower.startswith("touch "):
        return ""
    if cmd_lower.startswith("export "):
        return ""
    if cmd_lower.startswith("echo "):
        # Return everything after "echo "
        return command[5:]

    return None


# ==============================
# LLM RESPONSE WITH STREAMING
# ==============================
def generate_response_streaming(command, channel):
    """Generate LLM response and stream tokens directly to the SSH channel in real-time."""
    try:
        input_text = (
            f"<|start_header_id|>system<|end_header_id|>\n\n"
            f"{SYSTEM_PROMPT}<|eot_id|>"
            f"<|start_header_id|>user<|end_header_id|>\n\n"
            f"Command: {command}<|eot_id|>"
            f"<|start_header_id|>assistant<|end_header_id|>\n\n"
        )

        inputs = tokenizer(input_text, return_tensors="pt").to(device)

        print(f"[*] AI generating response (STREAMING) for: '{command}'...")
        start_time = time.time()

        # Set up the streamer — this is the key to real-time output
        streamer = TextIteratorStreamer(
            tokenizer,
            skip_prompt=True,
            skip_special_tokens=True
        )

        # Run generation in a background thread so we can stream tokens
        generation_kwargs = dict(
            **inputs,
            max_new_tokens=512,
            pad_token_id=tokenizer.eos_token_id,
            do_sample=True,
            temperature=0.7,
            streamer=streamer,
        )
        gen_thread = threading.Thread(target=model.generate, kwargs=generation_kwargs)
        gen_thread.start()

        # Stream each token chunk to the SSH channel as it arrives
        full_response = ""
        for new_text in streamer:
            if new_text:
                # Clean up any stray prompt artifacts
                cleaned = new_text
                if "Output:" in cleaned and not full_response:
                    cleaned = cleaned.split("Output:")[-1]

                full_response += cleaned
                # Send to attacker's terminal in real-time (replace \n with \r\n for SSH)
                ssh_text = cleaned.replace("\n", "\r\n")
                try:
                    channel.send(ssh_text)
                except Exception:
                    break

        gen_thread.join()

        end_time = time.time()
        generation_time = end_time - start_time

        # Calculate metrics for the server console
        input_length = inputs["input_ids"].shape[1]
        token_count = len(tokenizer.encode(full_response, add_special_tokens=False))
        if generation_time > 0:
            print(f"[✓] AI Token Generation: {token_count} tokens in {generation_time:.2f}s ({token_count/generation_time:.1f} tokens/sec)")

        if not full_response or len(full_response.strip()) == 0:
            full_response = f"bash: {command}: command not found"
            channel.send(full_response)

        return full_response.strip()

    except Exception as e:
        print("Model Error:", e)
        fallback = f"bash: {command}: command not found"
        try:
            channel.send(fallback)
        except Exception:
            pass
        return fallback


# ==============================
# CLIENT HANDLER
# ==============================
def handle_client(client_socket, addr):
    print(f"[+] Connection from {addr}")

    transport = paramiko.Transport(client_socket)
    transport.add_server_key(host_key)
    server = SSHServer(addr)

    try:
        transport.start_server(server=server)
        channel = transport.accept(20)

        if channel is None:
            return

        channel.send("Welcome to Ubuntu 20.04 LTS\r\n")
        channel.send("root@server:~$ ")

        while True:
            command = ""

            # READ INPUT CHARACTER BY CHARACTER
            while True:
                data = channel.recv(1).decode("utf-8")

                if data in ["\r", "\n"]:
                    channel.send("\r\n")
                    break

                elif data == "\x7f":  # backspace
                    command = command[:-1]
                    channel.send("\b \b")

                else:
                    command += data
                    channel.send(data)

            command = command.strip()

            if not command:
                channel.send("root@server:~$ ")
                continue

            if command == "exit":
                channel.send("Bye!\r\n")
                break

            # ==============================
            # RESPONSE LOGIC
            # ==============================

            # 1. Instant AI Threat Analysis
            analysis = analyze_threat(command)

            # 2. Try Instant Cached Responses (avoids CPU sluggishness)
            response = fast_linux_response(command)

            if response is not None:
                # Cached response — send immediately
                if response:
                    channel.send(response.replace("\n", "\r\n") + "\r\n")

                # Log it
                log_command(addr, command, response, analysis)
            else:
                # 3. Use LLM with real-time streaming
                response = generate_response_streaming(command, channel)
                channel.send("\r\n")

                # Log it
                log_command(addr, command, response, analysis)

            # 4. Show prompt again
            channel.send("root@server:~$ ")

    except Exception as e:
        print("Error:", e)

    finally:
        transport.close()


# ==============================
# SERVER START
# ==============================
def start_server(host="0.0.0.0", port=2222):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((host, port))
    server_socket.listen(100)

    print(f"[+] Listening on {host}:{port}")

    while True:
        client, addr = server_socket.accept()
        threading.Thread(target=handle_client, args=(client, addr)).start()


# ==============================
# MAIN
# ==============================
if __name__ == "__main__":
    start_server()