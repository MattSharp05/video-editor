"""mont.py OUT W COLS files...: a quick montage"""
import sys
from PIL import Image
o,w,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); f=sys.argv[4:]
I=[Image.open(x).convert('RGB') for x in f]; h=round(w*I[0].height/I[0].width)
s=Image.new('RGB',(c*w,((len(f)+c-1)//c)*h))
for i,x in enumerate(I): s.paste(x.resize((w,h),Image.LANCZOS),(i%c*w,i//c*h))
s.save(o,quality=90)
