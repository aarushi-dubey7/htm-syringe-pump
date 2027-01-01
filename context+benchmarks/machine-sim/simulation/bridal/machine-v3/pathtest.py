import sys,a2,check,numpy as np
check.ALL['A']=lambda:a2.A2(False)
check.run('A',1,sys.argv[1])
