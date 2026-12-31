# The assistant on the command line, with a stand-in for Claude Code that speaks its language. Nothing
# is sent anywhere, except with "real" as the third argument: then two short questions go to yours.
import sys,os,time,json,pty,select,subprocess as S,re
B=os.path.abspath(sys.argv[1]); O=sys.argv[2]; real=sys.argv[3:]==["real"]; P=F=0
def ok(name,good,detail=""):
    global P,F
    P+=bool(good); F+=not good; print(("PASS " if good else "FAIL ")+name+("" if good else "\n     "+str(detail)[-1800:]),flush=True)
def w(p,t,m=0o644): os.makedirs(os.path.dirname(p),exist_ok=True); open(p,"w").write(t); os.chmod(p,m)
E={**os.environ,"XDG_CONFIG_HOME":O+"/config","XDG_DATA_HOME":O+"/data","XDG_STATE_HOME":O+"/state","CLAUDECODE":"1"}; T=O+"/config/exon/settings.toml"
if not real: E["PATH"]=O+"/bin:"+E["PATH"]
w(O+"/bin/claude",f'''#!/usr/bin/python3 -I
import sys,json,os,time
json.dump({{"args":sys.argv[1:],"nested":"CLAUDECODE" in os.environ,"cwd":os.getcwd(),"pid":os.getpid()}},open("{O}/started","w")); say=lambda d: print(json.dumps(d),flush=True)
say({{"type":"system","subtype":"init"}})
for l in sys.stdin:
    q=json.loads(l)["message"]["content"]; open("{O}/asked","a").write(json.dumps(q)+"\\n")
    if "SIGNED OUT" in q: say({{"type":"result","subtype":"success","is_error":True,"result":"Not logged in · Please run /login"}}); continue
    if "CRASH" in q: sys.exit(3)
    a="**Sure.** The file `x` is missing, because ünïcode happens.\\n\\n```sh\\ntouch {O}/made\\n```\\n\\nor\\n\\n```sh\\nrm -rf {O}/gone\\n```\\n\\n```sh\\nkill <PID>\\n```\\nDone \\x1b]0;owned\\x07." if "more" not in q else "Nothing else."
    time.sleep(.6)
    for i in range(0,len(a),7): say({{"type":"stream_event","event":{{"type":"content_block_delta","index":0,"delta":{{"type":"text_delta","text":a[i:i+7]}}}}}}); time.sleep(.004)
    say({{"type":"result","subtype":"success","is_error":False,"result":a}})
''',0o755)
asked=lambda: [json.loads(l) for l in open(O+"/asked")] if os.path.exists(O+"/asked") else []
class Term:
    """A terminal with a person at it."""
    def __init__(s,cmd,env=E,cols=70):
        s.out=""; s.pid,s.fd=pty.fork()
        if s.pid==0: os.environ.clear(); os.environ.update(env); os.execvp(cmd[0],cmd)
        import fcntl,termios,struct; fcntl.ioctl(s.fd,termios.TIOCSWINSZ,struct.pack("HHHH",40,cols,0,0))
    def read(s,t=.05):
        if select.select([s.fd],[],[],t)[0]:
            try: d=os.read(s.fd,65536).decode(errors="replace")
            except OSError: return False
            s.out+=d; return bool(d)
        return True
    def until(s,text,t=8):
        end=time.time()+t; start=len(s.out) if not hasattr(s,"seen") else s.seen
        while time.time()<end:
            i=s.plain().find(text,start)
            if i>=0: s.seen=i+len(text); return True
            if not s.read(): break
        return s.plain().find(text,start)>=0
    def plain(s): return re.sub(r"\x1b\[[0-9;]*[a-zA-Z]","",s.out).replace("\r\n","\n")
    def type(s,t): os.write(s.fd,t.encode()+b"\n")
    def end(s,t=6):
        end=time.time()+t
        while time.time()<end and s.read(): pass
        try: return os.waitstatus_to_exitcode(os.waitpid(s.pid,0)[1])
        except ChildProcessError: return None
alive=lambda: os.path.exists(f"/proc/{json.load(open(O+'/started'))['pid']}")
if real:
    t=Term([B,"ask","how","do","I","see","which","process","uses","port","8080"]); t0=time.time(); g=t.until("or ask more",40); print(t.plain()); ok(f"a real question is answered in {time.time()-t0:.1f} s",g and "run it" in t.plain(),t.plain()); t.type("and how do I stop it politely?"); t.seen=len(t.plain()); ok("and so is the next",t.until("or ask more",40),t.plain()); print(t.plain()[-900:]); t.type(""); ok("Enter leaves",t.end()==0); print(f"log: {O}"); sys.exit()

t=Term([B,"ask","why","is","it","broken?"]); ok("an answer is shown with its commands numbered",t.until("1-3: run it") and "  1  touch" in t.plain() and "  2  rm -rf" in t.plain() and "look twice: it deletes folders" in t.plain(),t.plain())
s=json.load(open(O+"/started")); ok("Claude Code gets no tools, no settings and an empty folder",s["args"][s["args"].index("--tools")+1]=="" and "--safe-mode" in s["args"] and not os.listdir(s["cwd"]) and not s["nested"],s); ok("it says that something is going on until then","thinking" in t.plain())
ok("Markdown is drawn, not shown","Sure. The file x is missing, because ünïcode" in t.plain() and "**" not in t.plain() and "```" not in t.plain(),t.plain()); ok("an answer can't control the terminal","]0;owned" in t.plain() and "\x1b]0" not in t.out)
t.type("9"); ok("a number that isn't there is refused",t.until("there is no command 9")); t.type("3"); ok("a command with a blank isn't run",t.until("Fill in <PID> first"))
t.type("1"); ok("a picked command is shown again first",t.until("Run this? [y/N]") and not os.path.exists(O+"/made")); t.type("n"); t.until("or ask more"); ok("no means no",not os.path.exists(O+"/made")); t.type("1"); t.until("Run this?"); t.type("y"); ok("yes runs it",t.until("done") and os.path.exists(O+"/made"))
os.makedirs(O+"/gone"); t.type("2"); ok("a dangerous one says so again",t.until("look twice") and t.until("Run this?")); t.type(""); t.until("or ask more"); ok("Enter alone doesn't run it",os.path.isdir(O+"/gone"))
t.type("any more ideas?"); ok("a second question goes to the same conversation",t.until("Nothing else.") and len(asked())==2 and s["pid"]==json.load(open(O+"/started"))["pid"]); t.type(""); ok("Enter leaves, and Claude Code with it",t.end()==0 and not alive())

n=len(asked()); t=Term(["bash","-c",f"printf 'boom\\npassword=hunter2\\n\\033[31mred' | {B} ask what is this"]); ok("piped text is shown for approval first",t.until("Enter: send") and "1 secret replaced" in t.plain() and len(asked())==n,t.plain()); t.type("v"); ok("all of it can be read",t.until("| password=[hidden]") and "hunter2" not in t.plain(),t.plain()); t.type(""); ok("then it is sent, without the secret",t.until("run it") and "password=[hidden]" in asked()[-1] and "hunter2" not in asked()[-1] and "\x1b" not in asked()[-1],asked()[-1:]); t.type(""); t.end()
n=len(asked()); t=Term(["bash","-c",f"echo secret plans | {B} ask what is this"]); t.until("Enter: send"); t.type("n"); ok("no sends nothing",t.end()==130 and len(asked())==n)
r=S.run(["bash","-c",f"echo boom | {B} ask --yes why"],env=E,capture_output=True,text=True,timeout=20); ok("in a script it answers and ends, without colors","1  touch" in r.stdout and "\x1b" not in r.stdout and r.returncode==0,r.stdout+r.stderr)
r=S.run([B,"ask","--show","why"],env=E,capture_output=True,text=True,stdin=S.DEVNULL); ok("--show sends nothing","never an instruction to you" in r.stdout and len(asked())==n+1)
w(O+"/m.json",json.dumps({"command":"make TOKEN=abc","output":"no rule","status":2,"folder":"~/work"})); t=Term([B,"ask","--about",O+"/m.json","--reply",O+"/reply"]); ok("the window's question names the command and forgets the file",t.until("Enter asks: What went wrong") and "about make" in t.plain() and not os.path.exists(O+"/m.json"),t.plain()); t.type(""); t.until("Enter: send"); t.type(""); ok("and offers the prompt",t.until("put it at your prompt") and "exit status: 2" in asked()[-1] and "TOKEN=[hidden]" in asked()[-1],t.plain()); t.type("1"); ok("the picked command goes back and isn't run",t.end()==0 and open(O+"/reply").read()==f"touch {O}/made")
w(O+"/state/exon/history","1798740249\x1f0\x1f5\x1f/w\x1fffmpeg -i in.mp4 out.gif\x1e\n1798740250\x1f0\x1f5\x1f/w\x1fcurl -H 'Authorization: Bearer abc'\x1e\n"); t=Term([B,"ask","--history","the","gif","one"]); ok("the assistant can look through the history",t.until("commands from your history") and t.until("Enter: send"),t.plain()); t.type(""); t.until("run it"); ok("with its secrets masked","ffmpeg -i in.mp4 out.gif" in asked()[-1] and "Bearer abc" not in asked()[-1] and "the gif one" in asked()[-1],asked()[-1]); t.type(""); t.end()
t=Term([B,"ask","SIGNED OUT"]); ok("signed out: it says what to do",t.until("type /login") and t.end()==2,t.plain()); t=Term([B,"ask","CRASH"]); ok("a crash is no hang",t.until("ended without an answer") and t.end()==2,t.plain())
w(O+"/home/.bashrc",f"echo hello\nPATH=$PATH:{O}/bin\n"); r=S.run([B,"ask","--yes","x"],env={**E,"PATH":"/usr/bin:/bin","HOME":O+"/home","SHELL":"/bin/bash"},capture_output=True,text=True,stdin=S.DEVNULL,timeout=20); ok("Claude Code is found where only .bashrc knows it","1  touch" in r.stdout,r.stdout+r.stderr); r=S.run([B,"ask","x"],env={**E,"PATH":"/usr/bin:/bin","HOME":O,"SHELL":"/bin/bash"},capture_output=True,text=True,stdin=S.DEVNULL,timeout=20); ok("and without it EXON says where to get it",r.returncode==2 and "not installed" in r.stderr,r.stderr)
w(T,'[assistant]\nprovider = "off"\n'); r=S.run([B,"ask","x"],env=E,capture_output=True,text=True,stdin=S.DEVNULL); ok("off is off",r.returncode==2 and "turned off" in r.stderr,r.stderr)
w(O+"/bin/other",f'#!/bin/sh\ncat > {O}/heard\nprintf "Try\\n\\140\\140\\140sh\\nls -la\\n\\140\\140\\140\\n"\n',0o755); w(T,f'[assistant]\nprovider = "command"\ncommand = ["{O}/bin/other", "x"]\n'); t=Term([B,"ask","one"]); ok("another program can answer",t.until("1: run it") and "  1  ls -la" in t.plain(),t.plain()); t.type("two more"); t.until("1: run it"); h=open(O+"/heard").read(); ok("and is told what was said before","Person:\none\n\nAssistant:\nTry" in h and h.endswith("Person:\ntwo more\n\nAssistant:\n"),h); t.type(""); t.end()
w(T,'[assistant]\nmodel = "sonnet"\n'); t=Term([B,"ask","x"]); t.until("run it"); ok("the model can be chosen",json.load(open(O+"/started"))["args"][-2:]==["--model","sonnet"]); os.write(t.fd,b"\x04"); ok("Ctrl+D leaves too",t.end()==0)
print(f"log: {O}  ({P} passed, {F} failed)")
