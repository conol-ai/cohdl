"""Development-only image preparation; uses the already-available Pillow tool."""
from pathlib import Path
import re
import sys
from PIL import Image
root=Path(__file__).resolve().parents[2]
image=Image.open(sys.argv[1]).convert('RGBA')
x0,y0,x1,y1=image.getbbox()
image=image.crop((x0-40,y0-30,x1+40,y1+30))
# Flatten before resizing: keep transparent RGB readback noise out of WebP.
tokens=(root/'site/public/css/tokens.css').read_text()
ground=re.search(r'--bg:\s*(#[0-9a-f]+)',tokens).group(1)
background=Image.new('RGBA',image.size,ground)
background.alpha_composite(image)
image=background.convert('RGB')
scale=min(1400/image.width,829/image.height)
image=image.resize((round(image.width*scale),round(image.height*scale)),Image.Resampling.LANCZOS)
output=Image.new('RGB',(1400,829),ground)
output.paste(image,((1400-image.width)//2,(829-image.height)//2))
output.save(root/'site/public/img/footprints/SOP8P65X490X110N.webp',lossless=True)
