# Popping panels and terminals out into windows, and putting them back.
import sys,os,time; from xlib import Desk
k=Desk(82,sys.argv[2]); k.start(sys.argv[1],"--boot","off"); ok=k.ok; main=k.windows()[0]
others=lambda: [w for w in k.windows() if w!=main]
one=k.ask("echo $$"); c1=int(k.ask("stty size").split()[1]); k.cs("r"); k.until(lambda: len(k.shells())==2); k.ready(); two=k.ask("echo $$")
k.text("MARK=kept"); k.key("Return"); k.cs("o"); ok("Ctrl+Shift+O opens a window",k.until(lambda: len(others())==1,5)); time.sleep(.5)
w=others()[0]; k.move(w,1400,40); k.focus(w); ok("it is the same shell, still running",k.ask("echo $$ $MARK")==two+" kept")
t=[]
for _ in range(5):
    a=time.time(); k.ask("true"); t.append(time.time()-a)
k.focus(main); ok("the pane left behind is full size",k.ask("echo $$")==one and int(k.ask("stty size").split()[1])==c1)
b=[]
for _ in range(5):
    a=time.time(); k.ask("true"); b.append(time.time()-a)
print(f"     typing a command: {min(t)*1000:.0f} ms popped out, {min(b)*1000:.0f} ms in the main window")
k.click(232,46); ok("a panel's button opens it in a window",k.until(lambda: len(others())==2,5)); time.sleep(.4)
s=[x for x in others() if x!=w][0]; k.until(lambda: k.name(s)=="SYSTEM - EXON",2); ok(f"the window is named after it ({k.name(s)})",k.name(s)=="SYSTEM - EXON"); k.move(s,1400,560)
k.focus(main); k.click(1344,46); k.until(lambda: len(others())==3,5); time.sleep(.4); n=[x for x in others() if x not in (w,s)][0]; k.move(n,1800,560); time.sleep(1.3); k.shot("popped")
k.click(1400+340-12-6,560+12+9); ok("its button puts it back",k.until(lambda: s not in k.windows()))
k.focus(n); k.cs("w"); ok("so does Ctrl+Shift+W",k.until(lambda: n not in k.windows()))
k.focus(w); k.cs("o"); ok("Ctrl+Shift+O puts the terminal back",k.until(lambda: not others())); time.sleep(.3); k.focus(main)
ok("still the same shell",k.ask("echo $$ $MARK")==two+" kept"); ok("beside the other one",int(k.ask("stty size").split()[1])<c1*.6)
k.cs("o"); k.until(lambda: len(others())==1,5); w=others()[0]; time.sleep(.4); k.move(w,1400,40); k.focus(w); k.text("exit"); k.key("Return"); ok("exit in a popped-out terminal closes its window",k.until(lambda: not others()) and len(k.shells())==1)
k.focus(main); k.cs("o"); ok("popping out the only terminal leaves a new one",k.until(lambda: len(others())==1 and len(k.shells())==2)); time.sleep(.4)
k.focus(main); k.ready(); k.text("exit"); k.key("Return"); ok("closing that one brings the popped-out one home",k.until(lambda: not others() and len(k.shells())==1)); time.sleep(.3); k.focus(main); ok("and it is the original",k.ask("echo $$")==one)
k.text("exit"); k.key("Return"); ok("the last exit closes EXON",k.until(lambda: k.ex.poll()==0)); k.end()
