# The assistant in the window, with a stand-in for Claude Code: nothing is sent anywhere.
import sys,os,time,json,subprocess as S; from xlib import Desk
B=sys.argv[1]; k=Desk(88,sys.argv[2]); ok=k.ok; o=k.out; os.makedirs(o+"/bin"); os.makedirs(o+"/home"); os.makedirs(o+"/run",mode=0o700); k.env.update(HOME=o+"/home",XDG_RUNTIME_DIR=o+"/run")
def script(n,t): open(o+"/bin/"+n,"w").write(t); os.chmod(o+"/bin/"+n,0o755)
script("claude",f'''#!/usr/bin/python3 -I
import sys,json
say=lambda d: print(json.dumps(d),flush=True)
for l in sys.stdin:
    open("{o}/asked","a").write(l)
    say({{"type":"stream_event","event":{{"type":"content_block_delta","delta":{{"type":"text_delta","text":"The folder **nowhere** does not exist. Make it first:\\n\\n```sh\\nmkdir nowhere\\n```\\n\\nThen look again:\\n\\n```sh\\nls nowhere\\n```\\n"}}}}}}); say({{"type":"result","subtype":"success","is_error":False,"result":""}})
'''); k.env["PATH"]=o+"/bin:"+k.env["PATH"]
asked=lambda: [json.loads(l)["message"]["content"] for l in open(o+"/asked")] if os.path.exists(o+"/asked") else []
left=lambda: os.listdir(o+"/run/exon") if os.path.isdir(o+"/run/exon") else []
k.start(B,"--boot","off"); k.text("ls nowhere"); k.key("Return"); time.sleep(.4)
k.cs("e"); ok("Ctrl+Shift+E opens the assistant beside the terminal",k.until(lambda: len(k.shells())==2)); time.sleep(.7); k.shot("explain"); ok("nothing is sent yet, and the text it holds is already gone",asked()==[] and left()==[])
k.key("Return"); time.sleep(.4); k.shot("approve"); ok("not even after the question",asked()==[]); k.key("Return"); ok("only after a yes",k.until(lambda: len(asked())==1)); q=asked()[0] if asked() else ""; ok("with the command, its output and its status","command: ls nowhere" in q and "No such file" in q and "exit status: 2" in q and "What went wrong" in q)
time.sleep(.6); k.shot("answer"); k.cs("e"); time.sleep(.3); ok("asking again goes to the same conversation",len(k.shells())==2)
k.text("1"); k.key("Return"); ok("picking a command closes the conversation",k.until(lambda: len(k.shells())==1)); time.sleep(.4); k.shot("prompt"); ok("the command waits at the prompt and has not run",not any(os.path.isdir(d+"/nowhere") for d in (o,o+"/home"))); ok("no file is left behind",left()==[])
k.key("Return"); ok("Enter runs it",k.until(lambda: any(os.path.isdir(d+"/nowhere") for d in (o,o+"/home")))); k.ready()
k.cs("a"); ok("Ctrl+Shift+A asks anything",k.until(lambda: len(k.shells())==2)); time.sleep(.5); k.text("hello"); k.key("Return"); ok("without sending the screen",k.until(lambda: len(asked())==2) and asked()[-1]=="hello"); time.sleep(.3); k.key("Return"); ok("Enter leaves",k.until(lambda: len(k.shells())==1)); time.sleep(.3); ok("and the first terminal has the keyboard again",k.ready())
k.cs("a"); k.until(lambda: len(k.shells())==2); time.sleep(.4); k.key("c","Control_L"); ok("Ctrl+C leaves too",k.until(lambda: len(k.shells())==1)); time.sleep(.3); k.ready()
k.cs("a"); k.until(lambda: len(k.shells())==2); time.sleep(.3); k.cs("w"); ok("so does closing the pane",k.until(lambda: len(k.shells())==1)); time.sleep(.3); ok("EXON is fine after all that",k.ready() and left()==[])
def palette(t): k.cs("p"); time.sleep(.2); k.text(t); time.sleep(.3); k.key("Return"); time.sleep(.5)
os.makedirs(o+"/proj",exist_ok=True); k.text(f"cd {o}/proj"); k.key("Return"); time.sleep(.3); palette("new workspace"); k.key("Return"); k.until(lambda: len(k.shells())==2); k.ready(); k.cs("e"); k.until(lambda: len(k.shells())==3); palette("close it and end"); ok("and after a workspace is closed in the middle of a question",k.until(lambda: len(k.shells())==1) and k.ready() and left()==[]); k.end()
