# The research modules against a small made-up network: a DNS server, a website, and a second machine.
# Run it through research.sh, which gives it a private network:
#
#   ./research.sh python3 research.py ../../build/exon FOLDER [scans|rest]
#
# The scans need nmap and are left out when it is missing.
import sys,os,time,shutil,json,signal,stat,pty,select,subprocess as S
B=os.path.abspath(sys.argv[1]); O=sys.argv[2]; part=sys.argv[3] if len(sys.argv)>3 else "all"; P=F=0
def ok(name,good,detail=""):
    global P,F
    P+=bool(good); F+=not good; print(("PASS " if good else "FAIL ")+name+("" if good else "\n     "+str(detail)[:1500]),flush=True)
def w(path,text,mode=0o644): open(path,"w").write(text); os.chmod(path,mode)
H=O+"/home"; os.makedirs(H); os.makedirs(O+"/bin"); os.makedirs(O+"/www/sub")
E={**os.environ,"HOME":H,"XDG_CONFIG_HOME":H+"/config","XDG_DATA_HOME":H+"/data","XDG_STATE_HOME":H+"/state","PATH":O+"/bin:"+os.environ["PATH"],"NO_COLOR":"1","NMAP_UNPRIVILEGED":"1"}
# Stands in for sudo: it notes how it was asked and drops its own options.
w(O+"/bin/sudo",'#!/bin/bash\necho "$@" >> '+O+'/sudo-calls\n[ -e '+O+'/deny ] && exit 1\nwhile [ "$1" != "--" ]; do shift; done; shift\nexec "$@"\n',0o755)
# tcpdump can't change to its own user in here, where only one user exists.
w(O+"/bin/tcpdump",'#!/bin/sh\nexec '+shutil.which("tcpdump")+' -Z root "$@"\n',0o755)
# The usual case: this user may not capture without sudo. `dumpcap` is tried on its own further down.
dumpcap=shutil.which("dumpcap"); w(O+"/bin/dumpcap","#!/bin/sh\nexit 1\n",0o755)
w(O+"/hosts","127.0.0.1 localhost\n10.77.0.1 www.lab.example shop.lab.example\n10.77.0.2 far.lab.example\n10.77.0.2 innocent.example\n10.77.0.3 pay.lab.example\n10.77.0.2 twin.lab.example\n10.88.0.1 outside.example\n"); w(O+"/resolv","nameserver 127.0.0.1\noptions timeout:1 attempts:1\n"); w(O+"/nss","hosts: files\n")
for a,b in (("hosts","/etc/hosts"),("resolv",os.path.realpath("/etc/resolv.conf")),("nss",os.path.realpath("/etc/nsswitch.conf"))): S.run(["mount","--bind",f"{O}/{a}",b],check=True)
S.run(["openssl","req","-x509","-newkey","ec","-pkeyopt","ec_paramgen_curve:prime256v1","-nodes","-keyout",O+"/key.pem","-out",O+"/cert.pem","-days","9","-subj","/CN=www.lab.example","-addext","subjectAltName=DNS:www.lab.example"],check=True,capture_output=True)
w(O+"/server.py",r'''
import sys,ssl,socket,struct,threading
from http.server import *
class W(BaseHTTPRequestHandler):
    server_version="SimpleHTTP/0.6" if sys.argv[2]=="far" else "Demo/1.2"; sys_version="Python/3.14.7" if sys.argv[2]=="far" else ""
    timeout=9
    def log_message(s,*a): open(sys.argv[1]+"/seen","a").write(str(getattr(s,"headers",{}).get("Host"))+str(getattr(s,"path",""))+"\n")
    def do_GET(s):
        to={"/go":"/","/away":"http://innocent.example:8080/","/up":"https://www.lab.example:8443/","/loop":"/loop","/inside":"http://localhost:8080/only-local"}.get(s.path)
        s.send_response(302 if to else 200); s.send_header("Content-Type","text/html")
        if to: s.send_header("Location",to)
        s.send_header("Set-Cookie","sid=TOPSECRET; Path=/"); s.send_header("X-Evil","a\x1b]0;owned\x07b"); s.send_header("Content-Length","2"); s.end_headers(); s.wfile.write(b"hi")
def web(port,tls=False,host="0.0.0.0"):
    h=ThreadingHTTPServer((host,port),W)
    if tls: c=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); c.load_cert_chain(sys.argv[1]+"/cert.pem",sys.argv[1]+"/key.pem"); h.socket=c.wrap_socket(h.socket,server_side=True)
    threading.Thread(target=h.serve_forever,daemon=True).start()
def name(n): return b"".join(bytes([len(p)])+p.encode() for p in n.strip(".").split(".") if p)+b"\0"
Z={("lab.example",1):[b"\x0a\x4d\0\x01"],("lab.example",15):[struct.pack(">H",10)+name("mail.lab.example")],("lab.example",6):[name("ns.lab.example")+name("root.lab.example")+struct.pack(">5I",1,2,3,4,5)],("lab.example",2):[name("ns.lab.example")],("lab.example",16):[b"\x05\x1b[31m"],("old.lab.example",5):[name("gone.host.example")]}
def dns():
    u=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); u.bind(("127.0.0.1",53))
    while 1:
        d,a=u.recvfrom(4096); i=12; q=[]
        while d[i]: q.append(d[i+1:i+1+d[i]].decode()); i+=d[i]+1
        n=".".join(q).lower(); t=struct.unpack(">H",d[i+1:i+3])[0]; ans=[(t,r) for r in Z.get((n,t),[])] or [(5,r) for r in Z.get((n,5),[])]
        known=n=="lab.example"; code=0 if known else 3
        u.sendto(d[:2]+struct.pack(">HHHHH",0x8180|code,1,len(ans),0,0)+d[12:i+5]+b"".join(name(n)+struct.pack(">HHIH",k,1,60,len(r))+r for k,r in ans),a)
if sys.argv[2]=="far": web(8080); web(6379)
else: web(8080); web(8443,True); threading.Thread(target=dns,daemon=True).start()
threading.Event().wait()
''')
kids=[S.Popen([sys.executable,"-I",O+"/server.py",O,"near"],stderr=S.DEVNULL),S.Popen(["nsenter","-t",os.environ["FAR"],"-n",sys.executable,"-I",O+"/server.py",O,"far"],stderr=S.DEVNULL)]; time.sleep(.8)
def x(*a,inp=None,env=E):
    r=S.run([B,*a],env=env,capture_output=True,text=True,input=inp,timeout=60); r.all=r.stdout+r.stderr; return r
seen=lambda: open(O+"/seen").read() if os.path.exists(O+"/seen") else ""
runs=lambda: [json.loads(l) for l in open(C+"/runs.jsonl")] if os.path.exists(C+"/runs.jsonl") else []
C=H+"/data/exon/cases/lab"; nmap=shutil.which("nmap")

r=x("http","http://www.lab.example:8080/"); ok("without a case nothing is touched",r.returncode==2 and "no case is open" in r.stderr and seen()=="",r.all)
r=x("http","http://localhost:8080/"); ok("this computer is always allowed",r.returncode==0 and "200" in r.stdout and not os.path.exists(H+"/data"),r.all)
r=x("case","new","lab","--allow","*.lab.example","--allow","lab.example","--allow","10.77.0.0/24","--exclud","x"); ok("a misspelled option starts nothing",r.returncode==2 and not os.path.exists(C),r.all)
r=x("case","new","lab","--until","30d"); ok("a case without targets is refused",r.returncode==2 and not os.path.exists(C),r.all)
r=x("case","new","lab","--allow","*.lab.example","--allow","lab.example","--exclude","pay.lab.example","--until","30d"); ok("a case is started",r.returncode==0 and "30 days left" in r.stdout and "not recorded" in r.stdout,r.all)
ok("only you can look into it",stat.S_IMODE(os.stat(H+"/data/exon/cases").st_mode)==0o700)
r=x("case","check","www.lab.example"); ok("an allowed name passes",r.returncode==0,r.all)
r=x("case","check","pay.lab.example"); ok("an excluded one doesn't",r.returncode==2 and "excluded" in r.stderr,r.all)
r=x("http","innocent.example:8080"); ok("a name outside the case is refused and that is written down",r.returncode==2 and "innocent.example" not in seen() and runs()[-1]["event"]=="refused",r.all)

if part!="scans":
    r=x("dns","lab.example"); ok("DNS records are explained","MX" in r.stdout and "No SPF" in r.stdout and "No DMARC" in r.stdout and r.returncode==0,r.all); ok("escape codes in a record do nothing","\x1b" not in r.stdout and "[31m" in r.stdout)
    r=x("dns","old.lab.example"); ok("a name that points nowhere is a warning","gone.host.example, which does not exist" in r.stdout,r.all)
    r=x("http","http://www.lab.example:8080/up"); ok("redirects inside the case are followed, up to a bad certificate",r.stdout.count("302")==1 and "200" in r.stdout and "won't trust the certificate" in r.stdout and "Demo/1.2" in r.stdout and "runs out" in r.stdout,r.all)
    ok("cookie values and escape codes never show","TOPSECRET" not in r.stdout and "\x1b" not in r.stdout and "sid=(hidden)" in r.stdout); ok("nor are they kept",S.run(["grep","-rq","TOPSECRET",C]).returncode==1)
    r=x("http","http://www.lab.example:8080/away"); ok("a redirect out of the case is not followed","not followed: innocent.example" in r.stdout and "innocent.example" not in seen(),r.all)
    r=x("http","http://www.lab.example:8080/inside"); ok("nor is one to this computer","which is this computer" in r.stdout and "only-local" not in seen(),r.all)
    r=x("http","http://www.lab.example:8080/loop"); ok("a redirect loop ends","gave up after 10" in r.stdout,r.all)
    r=x("http","http://www.lab.example:1/"); ok("no answer is an error",r.returncode==1 and runs()[-1]["event"]=="failed" and ("connect" in r.stdout.lower()),r.all)
    w(H+"/.curlrc","output = "+O+"/leak\n"); x("http","http://www.lab.example:8080/"); ok("your .curlrc doesn't interfere",not os.path.exists(O+"/leak"))

r=x("case","allow","10.77.0.0/24"); ok("a case can be widened","10.77.0.0/24" in r.stdout,r.all)
r=x("case","allow","10.0.0.0/8"); ok("but not to a whole country",r.returncode==2 and "too wide" in r.stderr and "10.0.0.0/8" not in open(C+"/case.toml").read(),r.all)
if part=="rest": pass
elif nmap:
    r=x("ports","10.77.0.2","--ports","1-9000"); ok("open ports are found with what is behind them","8080/tcp" in r.stdout and "6379/tcp" in r.stdout and "SimpleHTTPServer" in r.stdout and r.returncode==0,r.all); n=runs()[-1]["run"]; ok("Redis' port is a warning","Redis is within reach" in r.stdout)
    ok("nmap's own output is kept",os.path.exists(f"{C}/results/{n:04}-ports.xml"))
    kids[1].kill(); time.sleep(.2); kids[1]=S.Popen(["nsenter","-t",os.environ["FAR"],"-n",sys.executable,"-I","-m","http.server","9000","--directory",O+"/www"],stdout=S.DEVNULL,stderr=S.DEVNULL); time.sleep(.6)
    r=x("ports","10.77.0.2","--ports","1-9000","--fast"); ok("the next scan says what changed","+ 10.77.0.2 9000/tcp" in r.stdout and "- 10.77.0.2 6379/tcp" in r.stdout,r.all)
    r=x("discover","10.77.0.0/24"); ok("devices are found","2 devices" in runs()[-1]["result"] and "10.77.0.2" in r.stdout,r.all)
    t=open(C+"/case.toml").read(); x("case","exclude","twin.lab.example"); r=x("ports","10.77.0.2"); ok("a machine that also has an excluded name is refused",r.returncode==2 and "is also twin.lab.example" in r.stderr and runs()[-1]["event"]=="refused",r.all); w(C+"/case.toml",t)
    x("case","exclude","10.77.0.2"); r=x("discover","10.77.0.0/24"); ok("an excluded device is left out","10.77.0.2" not in r.stdout and "10.77.0.1" in r.stdout,r.all)
    r=x("ports","far.lab.example"); ok("and its name is refused too",r.returncode==2 and "10.77.0.2, which case lab excludes" in r.stderr,r.all)
    r=x("ports","10.77.0.1","--ports","80 -oN x"); ok("ports can't smuggle in options",r.returncode==2,r.all)
    q=S.Popen([B,"ports","10.77.0.0/24","--ports","1-65535"],env=E,stdout=S.PIPE,stderr=S.PIPE,text=True,start_new_session=True); time.sleep(1.2); os.killpg(q.pid,signal.SIGINT); out=q.communicate(timeout=20); ok("Ctrl+C stops a scan and it is written down",q.returncode==130 and "stopped early" in runs()[-1]["result"],(out,q.returncode,runs()[-1]))
else:
    r=x("ports","10.77.0.2"); ok("without nmap it says how to get it",r.returncode==2 and "install nmap" in r.stderr,r.all); print("     nmap is missing: the scans were not tried")

if part!="scans":
    q=S.Popen([B,"packets","10.77.0.1","--seconds","3"],env=E,stdout=S.PIPE,stderr=S.PIPE,text=True); time.sleep(1.4); S.run(["nsenter","-t",os.environ["FAR"],"-n","curl","-s","-m","1","http://10.77.0.1:8080/x"],capture_output=True); S.run(["curl","-s","-m","1","http://127.0.0.1:8080/secret-elsewhere"],capture_output=True); out=q.communicate(timeout=20); n=runs()[-1]["run"]
    ok("packets of the target are explained","8080/tcp" in out[0] and "10.77.0.2" in out[0] and q.returncode==0,out); ok("and no one else's are taken","127.0.0.1" not in out[0]); c=open(O+"/sudo-calls").read(); ok("each capture is allowed on its own",c.startswith("-k ") and "host 10.77.0.1" in c,c); pcap=f"{C}/results/{n:04}-packets.pcap"; ok("the capture is kept as an ordinary file of yours",os.path.getsize(pcap)>100)
    w(O+"/deny",""); r=x("packets","10.77.0.1","--seconds","1"); ok("a capture that isn't allowed leaves nothing behind",r.returncode==1 and "did not start" in r.stdout and not os.path.exists(f"{C}/results/{runs()[-1]['run']:04}-packets.pcap"),r.all)
    if dumpcap:
        os.remove(O+"/bin/dumpcap"); q=S.Popen([B,"packets","10.77.0.1","--seconds","3"],env=E,stdout=S.PIPE,stderr=S.PIPE,text=True); time.sleep(1.6); S.run(["nsenter","-t",os.environ["FAR"],"-n","curl","-s","-m","1","http://10.77.0.1:8080/x"],capture_output=True); out=q.communicate(timeout=20)
        ok("someone who may capture is not asked for a password","8080/tcp" in out[0] and q.returncode==0 and len(open(O+"/sudo-calls").read().splitlines())==2,out)
    else: print("     dumpcap is missing: capturing without sudo was not tried")
    r=x("packets","--read",pcap); ok("a capture can be read again","8080/tcp" in r.stdout,r.all); r=x("packets","--read",O+"/hosts"); ok("something else is refused",r.returncode==2 and "not a file of captured packets" in r.stderr,r.all)

    D=O+"/files"; os.makedirs(D+"/in"); w(D+"/a","one"); w(D+"/in/b c","two"); w(D+"/-x","three"); os.symlink(D,D+"/in/up"); shutil.copy("/bin/true",D+"/invoice.pdf")
    r=x("hash",D,"--save",O+"/list"); ok("a folder is remembered",r.returncode==0 and len(open(O+"/list").read().splitlines())==4,r.all); ok("sha256sum agrees with the list",S.run(["sha256sum","-c","--quiet",O+"/list"]).returncode==0)
    r=x("hash",D,"--known",O+"/list"); ok("nothing changed yet",r.returncode==0 and "every file is as it was" in r.stdout,r.all); os.makedirs(D+"/shut"); w(D+"/shut/x","x"); w(D+"/a","ONE"); os.remove(D+"/-x"); w(D+"/new",""); r=x("hash",D,"--known",O+"/list"); ok("changes stand out",r.returncode==1 and "changed" in r.stdout and "missing" in r.stdout and "new" in r.stdout,r.all)
    r=x("hash",D+"/invoice.pdf"); ok("a program that poses as a document is a warning","it is a program" in r.stdout and r.returncode==1,r.all)
    h=S.run(["sha512sum",D+"/a"],capture_output=True,text=True).stdout.split()[0]; r=x("hash",D+"/a","--is",h.upper()); ok("a published fingerprint is compared",r.returncode==0 and "It matches" in r.stdout,r.all); r=x("hash",D+"/a","--is","0"*64); ok("a wrong one fails",r.returncode==1 and "does NOT match" in r.stdout,r.all)
    w(O+"/auth.log","".join(f"Dec 31 18:47:{i:02} host sshd[1]: Failed password for root from 203.0.113.9 port 4242 ssh2\n" for i in range(15))+"Dec 31 18:49:00 host sshd[1]: Accepted password for root from 203.0.113.9 port 1 ssh2\n"); r=x("logs",O+"/auth.log","--find","accepted"); ok("a guessed password is found in a log","may have been guessed" in r.stdout and "1 line with" in r.stdout,r.all)

    n=runs()[-1]["run"]; r=x("finding","add","--from",f"{n}.1"); ok("a remark becomes a finding",r.returncode==0 and "finding 1" in r.stdout,r.all); r=x("finding","add","Old <b>server</b>","--severity","critical","--target","10.77.0.1","--fix","Update it.","--see","CVE-2020-0001"); ok("and so does your own text","finding 2" in r.stdout,r.all)
    x("finding","fixed","1"); r=x("finding"); ok("findings are listed, the open ones first",r.stdout.splitlines()[0].strip().startswith("2") and "fixed" in r.stdout,r.all)
    r=x("report"); t=open(C+"/report.md").read(); ok("the report has findings, permission and every run",r.returncode==0 and "| Critical | 1 | 0 |" in t and "**not recorded**" in t and "&lt;b&gt;" in t and "refused" in t and t.count("\n| ")>15,r.all)
    r=x("case","search","demo/1.2"); ok("results can be searched",r.returncode==0 and "Demo/1.2" in r.stdout,r.all); r=x("case","runs"); ok("runs are listed",len(r.stdout.splitlines())>=14,r.all); r=x("case","show","2"); ok("a run can be shown again","lab.example" in r.stdout,r.all)

    x("key","add","probe","echo reached {target}","--scan","target"); r=x("run","probe","outside.example"); ok("a keyword that scans is held to the case",r.returncode==2 and "reached" not in r.stdout,r.all); r=x("run","probe","www.lab.example"); ok("and written down",r.returncode==0 and "reached www.lab.example" in r.stdout and runs()[-1]["module"]=="probe" and runs()[-1]["result"]=="done",r.all)
    r=x("key","add","bad","echo {a}","--scan","b"); ok("a scan value that isn't used is refused",r.returncode==2,r.all)
    t=open(C+"/case.toml").read(); w(C+"/case.toml",t.replace("until","untill")); r=x("http","http://www.lab.example:8080/"); ok("a broken case file stops everything",r.returncode==2 and "untill" in r.stderr,r.all); r=x("http","http://localhost:8080/"); ok("even then nothing is guessed",r.returncode==2,r.all)
    import re; w(C+"/case.toml",re.sub(r'until = ".*"','until = "2020-01-01"',t)); r=x("http","http://www.lab.example:8080/"); ok("a case that is over allows nothing",r.returncode==2 and "ended on 2020-01-01" in r.stderr,r.all); w(C+"/case.toml",t)
    r=x("case","use","../../x"); ok("a case name can't leave its folder",r.returncode==2,r.all); r=x("case","close"); r=x("case"); ok("a case can be closed","No case is open" in r.stdout,r.all)
    def typed(text):
        pid,fd=pty.fork()
        if pid==0: os.execve(B,[B,"case","new"],E)
        out=b""; lines=text.split("\n")
        for l in lines:
            t0=time.time()
            while not out.endswith(b"> ") and time.time()-t0<3:
                if select.select([fd],[],[],.1)[0]:
                    try: out+=os.read(fd,4096)
                    except OSError: break
            out+=b"|"; os.write(fd,l.encode()+b"\n")
        try:
            while 1: out+=os.read(fd,4096)
        except OSError: pass
        return os.waitstatus_to_exitcode(os.waitpid(pid,0)[1]),out.decode()
    r=typed("lab\nasked\n10.0.0.0/8\n*.lab.example, 10.77.0.1\n\n2020-01-01\n2w\nJ. Doe, by mail"); t=open(H+"/data/exon/cases/asked/case.toml").read() if r[0]==0 else ""; ok("`case new` asks for what it needs, and again after a slip","already is a case" in r[1] and "too wide" in r[1] and "that day is over" in r[1] and 'permission = "J. Doe, by mail"' in t and '"*.lab.example", "10.77.0.1"' in t,r)
[k.kill() for k in kids]; print(f"log: {O}  ({P} passed, {F} failed)")
