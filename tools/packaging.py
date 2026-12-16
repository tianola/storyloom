"""Packaging stage: title/thumbnail promise + 3 thumbnail variants from a hero frame.
Pillow only, deterministic. Words complement the title (<=3), one focal idea,
dark base + one signature colour from the episode palette."""
import argparse,json
from pathlib import Path
def make_thumbnails(hero,out_dir,variants,palette=None):
    from PIL import Image,ImageDraw,ImageFont,ImageEnhance
    palette=palette or {}; accent=palette.get("danger","#b3261e"); ink=palette.get("ink","#14181f")
    out_dir=Path(out_dir); out_dir.mkdir(parents=True,exist_ok=True); made=[]
    root=Path(__file__).resolve().parents[1]
    font_path=root/"tools/fonts/InterDisplay-Bold.ttf"
    for i,v in enumerate(variants,1):
        img=Image.open(hero).convert("RGB")
        img=img.resize((1280,720))
        img=ImageEnhance.Brightness(img).enhance(0.72 if i!=2 else 0.9)
        img=ImageEnhance.Contrast(img).enhance(1.12)
        d=ImageDraw.Draw(img,"RGBA")
        # signature bar + dark lower band for legibility at phone size
        d.rectangle([0,720-190,1280,720],fill=(10,12,16,215))
        d.rectangle([0,720-200,1280,720-190],fill=accent)
        words=" ".join(v.get("words") or [])
        size=118
        while size>40:
            font=ImageFont.truetype(str(font_path),size) if font_path.exists() else ImageFont.load_default()
            if d.textlength(words,font=font)<=1180: break
            size-=8
        d.text((50,720-165),words,font=font,fill="#f4efe6",stroke_width=3,stroke_fill="#000000")
        p=out_dir/f"thumbnail-{i}.jpg"; img.save(p,quality=92); made.append(str(p))
    return made
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--episode",required=True); ap.add_argument("--hero",required=True)
    a=ap.parse_args(); ep=Path(a.episode)
    pack=json.loads((ep/"script/packaging-en.json").read_text(encoding="utf-8"))
    pal={k:v.get("hex") for k,v in (pack.get("palette") or {}).items()}
    made=make_thumbnails(a.hero,ep/"packaging",pack["thumbnails"],pal)
    print(json.dumps({"thumbnails":made},indent=2))
if __name__=="__main__": main()
