# Split panes: keys, mouse, dividers, zoom, selecting text and closing.
import sys,os,time; from xlib import Desk
k=Desk(81,sys.argv[2]); k.start(sys.argv[1],"--boot","off"); ok=k.ok
cols=lambda: int(k.ask("stty size").split()[1]); rows=lambda: int(k.ask("stty size").split()[0])
one=k.ask("echo $$"); c1=cols(); r1=rows(); ok(f"typing works ({c1}x{r1})",one is not None)
k.text("cd /usr/share"); k.key("Return"); time.sleep(.3)
k.cs("r"); ok("Ctrl+Shift+R starts a second shell",k.until(lambda: len(k.shells())==2)); k.ready()
two=k.ask("echo $$"); ok("the new pane has the keyboard",two not in (None,one)); ok("it starts in the same folder",k.ask("pwd")=="/usr/share")
c2=cols(); ok(f"it is about half as wide ({c2} of {c1})",abs(c2-c1/2)<4)
k.cs("d"); k.until(lambda: len(k.shells())==3); k.ready(); three=k.ask("echo $$"); r3=rows()
ok(f"Ctrl+Shift+D splits downwards ({r3} of {r1} rows)",three not in (one,two) and abs(r3-r1/2)<4)
k.key("Up","Alt_L"); ok("Alt+Up goes to the pane above",k.ask("echo $$")==two)
k.key("Left","Alt_L"); ok("Alt+Left goes to the left pane",k.ask("echo $$")==one)
k.click(1000,700); ok("a click picks the pane under it",k.ask("echo $$")==three)
k.shot("splits")
k.drag(672,400,872,400); k.click(300,300); c=cols(); ok(f"dragging the divider resizes both ({c2} to {c})",c>c2+20)
k.click(1050,300); ok("and the other side gets narrower",cols()<c2-20)
k.cs("z"); time.sleep(.4); ok("Ctrl+Shift+Z shows one pane at full size",cols()==c1 and rows()==r1); k.cs("z"); time.sleep(.4); ok("and again brings the others back",cols()<c2)
k.click(300,300); k.text("clear; echo SELECTME-123"); k.key("Return"); time.sleep(.4)
# The first line of the pane holds the word: double-click it, copy, paste into a file.
k.click(280,72); time.sleep(.02); k.btn(1); k.btn(0); time.sleep(.2); k.shot("selected")
k.cs("c"); time.sleep(.2); k.text("cat > "+k.out+"/pasted"); k.key("Return"); time.sleep(.4); k.cs("v"); k.key("Return"); time.sleep(.3); k.key("d","Control_L")
paste=lambda: open(k.out+"/pasted").read().strip() if os.path.exists(k.out+"/pasted") else None
k.until(paste,6); got=paste()
ok(f"double-click selects what is under the pointer ({got!r})",got in ("SELECTME-123","SELECTME","123"))
k.cs("w"); ok("Ctrl+Shift+W closes one pane",k.until(lambda: len(k.shells())==2)); time.sleep(.3); ok("a neighbour takes over",k.ask("echo $$") in (two,three))
k.text("false"); k.key("Return"); time.sleep(.2); k.text("exit"); k.key("Return"); ok("exit closes a pane, even after a failed command",k.until(lambda: len(k.shells())==1)); time.sleep(.3)
ok("the last pane has the whole space again",cols()==c1 and rows()==r1)
k.text("exit"); k.key("Return"); ok("exit in the last pane closes EXON",k.until(lambda: k.ex.poll()==0)); k.end()
