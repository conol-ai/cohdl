"""Development-only alpha-preserving image preparation (existing Pillow tool)."""
from pathlib import Path
import sys
from PIL import Image
root=Path(__file__).resolve().parents[3]
image=Image.open(sys.argv[1]).convert('RGBA')
x0,y0,x1,y1=image.getbbox()
image=image.crop((x0-40,y0-30,x1+40,y1+30))
scale=min(1400/image.width,829/image.height)
image=image.resize((round(image.width*scale),round(image.height*scale)),Image.Resampling.LANCZOS)
output=Image.new('RGBA',(1400,829))
output.alpha_composite(image,((1400-image.width)//2,(829-image.height)//2))
# Discard invisible RGB; retain lossless alpha. A lossless RGB payload previously
# cost 242,586 bytes and flattening it hid the land drawing beneath this still.
output.save(root/'site/public/img/footprints/SOP8P65X490X110N.webp',
            quality=85,method=6,alpha_quality=100,exact=False)
