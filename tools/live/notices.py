# Notices with real keys and clicks. The desktop's notifications and the speakers are stand-ins that keep a list.
import sys,os,time,subprocess as S; from xlib import Desk,X
B=sys.argv[1]; k=Desk(91,sys.argv[2]); ok=k.ok; o=k.out; H=o+"/home"; os.makedirs(H); os.makedirs(o+"/bin"); os.makedirs(o+"/run",mode=0o700); os.makedirs(o+"/config/exon")
def script(n,t): open(o+"/bin/"+n,"w").write("#!/bin/sh\n"+t); os.chmod(o+"/bin/"+n,0o755)
script("notify-send",f'printf "%s\\n" "$$|$*" | tr "\\n" "~" >> {o}/sent; echo >> {o}/sent; exec sleep 300\n'); script("pw-play",f'cksum < "$1" >> {o}/played\n'); script("gsettings",f'cat {o}/banners 2>/dev/null || echo true\n')
os.symlink(os.path.dirname(os.path.abspath(B))+"/exon",o+"/bin/exon"); k.env.update(HOME=H,XDG_RUNTIME_DIR=o+"/run",PATH=o+"/bin:"+k.env["PATH"]); SET=o+"/config/exon/settings.toml"; open(SET,"w").write("[notices]\ncommands = 1\n")
lines=lambda f: open(o+"/"+f).read().splitlines() if os.path.exists(o+"/"+f) else []
alive=lambda l: os.path.exists("/proc/"+l.split("|")[0]) and "sleep" in open("/proc/"+l.split("|")[0]+"/cmdline").read()
# Where a card is: the middle, the cross, and its left edge, which is lit in the theme's color.
W=1360; mid=lambda i=0:(W-264-12-172,101+75*i); seen=lambda i=0: sum(k.pixel(W-264-12-344+1,101+75*i))>250
# Looked at again and again, because the edge moves in a glitch.
lit=lambda i=0,t=.6: k.until(lambda: seen(i),t); gone=lambda t=6: k.until(lambda: not lit(),t); shows=lambda i=0: lit(i,4)
def run(c,w=.3): k.text(c); k.key("Return"); time.sleep(w)
away=lambda: (X.XSetInputFocus(k.d,k.root,1,0),X.XSync(k.d,0),time.sleep(.4)); back=lambda: (k.focus(k.windows()[0]),time.sleep(.3))
k.start(B,"--boot","off"); first=k.ask("echo $$"); ok("nothing is shown at first",not lit())
run('exon notify "Claude Code" "Waiting for your answer"',.16); k.shot("glitch"); time.sleep(.5); k.shot("whole"); ok("a program's notice shows",shows()); ok("with a sound",lambda: len(lines("played"))==1); ok("and not on the desktop",lines("sent")==[])
k.click(W-264-12-10,78); ok("the cross closes it",gone(3))
run(r"printf '\a'",.1); k.shot("bell"); time.sleep(.5); ok("a bell in the pane you look at only shakes its border",not lit() and len(lines("played"))==1)
run(r"sleep 1.3; printf '\a'; sleep 2.2; false",.1); k.cs("t"); k.until(lambda: len(k.shells())==2); second=k.ask("echo $$"); ok("a bell in another tab shows a notice",shows()); k.shot("bell-away")
time.sleep(2.6); k.shot("failed"); ok("and so does the end of a long command",lit(1) or shows()); ok("each with its own sound",lambda: len(set(lines("played")))>=2)
k.click(*mid()); time.sleep(.5); ok("a click goes to that terminal",k.ask("echo $$")==first); ok("and the notices about it leave",gone(3))
run("sleep 1.4",.1); k.key("Page_Down","Control_L"); time.sleep(1.2); ok("a command that went well too",shows()); k.shot("done"); k.cs("n"); time.sleep(.5); ok("Ctrl+Shift+N goes there",k.ask("echo $$")==first)
run("sleep .4",.1); k.key("Page_Down","Control_L"); time.sleep(.9); ok("a short command is not worth a notice",not lit()); k.key("Page_Up","Control_L"); time.sleep(.2)
n=len(lines("played")); run("sleep 1; exon notify 'Build <b>' 'a & b'",.1); away(); k.until(lambda: lines("sent"),6); time.sleep(.3); s=lines("sent"); ok("while you are elsewhere it goes to the desktop",len(s)==1 and "Build <b>" in s[0] and "a &amp; b" in s[0] and "--hint=string:desktop-entry:exon" in s[0] and alive(s[0])); time.sleep(6.5); ok("and stays in EXON until you are back",shows()); k.shot("waiting")
back(); ok("then the one on the desktop goes",k.until(lambda: not alive(s[0]),3)); time.sleep(6); ok("and the one in EXON after a while",gone())
open(o+"/banners","w").write("false\n"); n=len(lines("played")); run("exon notify quiet",.6); ok("no sound while the desktop is set to be quiet",shows() and len(lines("played"))==n); os.remove(o+"/banners"); time.sleep(1)
run(r"for i in $(seq 3000); do printf '\a\e]9;n%d\a' $i; done",.8); k.shot("flood"); ok("a flood of them does no harm",k.ask("echo $$")==first and not lit(4)); n=len(lines("sent")); run(r"sleep 1; for i in $(seq 3000); do printf '\e]9;m%d\a' $i; done",.1); away(); time.sleep(5); ok(f"nor on the desktop ({len(lines('sent'))-n} sent)",1<=len(lines("sent"))-n<=3); m=lines("sent"); back(); ok("where only the last one was left",k.until(lambda: not any(alive(l) for l in m),3))
time.sleep(7); run(r"printf '\e]99;i=1:d=0;Kitty\e\\\e]99;i=1:p=body;in two parts\e\\'",.7); ok("kitty's way works",shows()); k.shot("kitty")
open(SET,"w").write("[notices]\nstyle = \"off\"\ndesktop = false\n"); time.sleep(8); n=len(lines("played")),len(lines("sent")); run("sleep 1; exon notify hidden",.1); away(); time.sleep(1.5); ok("all of it can be turned off",not lit() and n==(len(lines("played")),len(lines("sent")))); k.end()
