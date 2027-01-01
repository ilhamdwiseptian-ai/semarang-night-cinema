#!/usr/bin/env python3
"""Create Indonesian narration and a subtle original ambient score for the 64s film."""
import asyncio, math, pathlib, struct, subprocess, wave
import edge_tts
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'public'/'audio'; OUT.mkdir(parents=True,exist_ok=True)
RATE=44100; DURATION=64
LINES=[
 (1.2,"Semarang. Malam menyimpan lebih banyak cerita daripada yang terlihat."),
 (7.0,"Di bawah cahaya Tugu Muda, pencarian dimulai."),
 (14.0,"Kita menyusuri Kota Lama. Setiap sudut menyimpan jejak waktu."),
 (26.0,"Di dekat stasiun, langkah dan perjalanan terus bertemu."),
 (37.0,"Sinyal semakin lemah. Seluruh kota terasa menahan napas."),
 (45.0,"Di antara cahaya yang tersisa, satu jejak akhirnya ditemukan."),
 (57.0,"Ternyata, dia hanya sedang menikmati kopi di angkringan.")
]
async def voice():
 for i,(_,text) in enumerate(LINES):
  target=OUT/f'line-{i}.mp3'
  await edge_tts.Communicate(text,"id-ID-ArdiNeural",rate="-5%",volume="+0%").save(str(target))
def music():
 path=OUT/'ambient.wav'
 with wave.open(str(path),'wb') as w:
  w.setnchannels(2);w.setsampwidth(2);w.setframerate(RATE)
  chunk=bytearray()
  for n in range(RATE*DURATION):
   t=n/RATE
   fade=min(1,t/3,(DURATION-t)/4)
   # Original quiet cinematic drone with soft harmonic pulses.
   pulse=(0.5+0.5*math.sin(2*math.pi*.075*t))
   v=fade*(0.035*math.sin(2*math.pi*55*t)+0.018*math.sin(2*math.pi*82.4*t)+0.012*math.sin(2*math.pi*(110+2*pulse)*t))
   v+=fade*0.004*math.sin(2*math.pi*880*t)*math.sin(2*math.pi*.19*t)
   sample=max(-1,min(1,v))
   s=int(sample*32767);chunk.extend(struct.pack('<hh',s,s))
   if len(chunk)>65536:w.writeframesraw(chunk);chunk.clear()
  if chunk:w.writeframesraw(chunk)
 return path
async def main():
 await voice()
 music_path=music()
 inputs=['-i',str(music_path)]
 for i in range(len(LINES)):inputs+=['-i',str(OUT/f'line-{i}.mp3')]
 filters=['[0:a]volume=0.28,afade=t=in:st=0:d=3,afade=t=out:st=59:d=5[music]']
 labels=[]
 for i,(start,_) in enumerate(LINES):
  delay=int(start*1000);filters.append(f'[{i+1}:a]adelay={delay}|{delay},volume=1.35[v{i}]');labels.append(f'[v{i}]')
 filters.append('[music]'+''.join(labels)+'amix=inputs=8:duration=longest:normalize=0,alimiter=limit=0.95[aout]')
 target=OUT/'semarang-soundtrack.mp3'
 cmd=['ffmpeg','-y',*inputs,'-filter_complex',';'.join(filters),'-map','[aout]','-t','64','-c:a','libmp3lame','-b:a','192k',str(target)]
 subprocess.run(cmd,check=True)
 print('Created Indonesian narration + original ambient score:',target)
if __name__=='__main__':asyncio.run(main())
