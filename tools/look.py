from sheets import *
for arg in sys.argv[1:]:
 n,*times=arg.split(':')
 items=[]
 for t in times:
  t=int(t)
  items+=list(frames(path(n),t-2,t+14,2,182,102))
 sheet(items,'look'+n,182,102,8,15)
