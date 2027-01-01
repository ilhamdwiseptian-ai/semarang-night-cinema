import React from 'react';
import {Audio,Composition,registerRoot,staticFile,useCurrentFrame,interpolate,Easing} from 'remotion';
import {DURATION_SECONDS,sampleCamera} from './world/path';
const W=1920,H=1080,FPS=30,FRAMES=DURATION_SECONDS*FPS;
const Film:React.FC=()=>{
 const frame=useCurrentFrame(),sec=frame/FPS,p=sampleCamera(sec);
 const zoom=interpolate(sec,[0,8,18,30,42,54,64],[1.08,1.22,1.38,1.26,1.44,1.25,1.62],{extrapolateRight:'clamp',easing:Easing.inOut(Easing.cubic)});
 const dx=-p.x*.075+Math.sin(sec*.18)*22,dy=p.z*.075+Math.cos(sec*.15)*18;
 const fade=interpolate(frame,[0,24,FRAMES-30,FRAMES-1],[0,1,1,0],{extrapolateRight:'clamp'});
 return <div style={{width:W,height:H,overflow:'hidden',background:'#030711',position:'relative',fontFamily:'Arial,sans-serif'}}>
  <Audio src={staticFile('audio/semarang-soundtrack.mp3')} volume={0.9}/>
  <img src={staticFile('city/city-preview.png')} style={{position:'absolute',width:W*1.55,height:H*1.55,left:'50%',top:'50%',objectFit:'cover',transform:'translate(-50%,-50%) scale('+zoom+') translate('+dx+'px,'+dy+'px)',filter:'brightness(1.08) contrast(1.16) saturate(.9)'}}/>
  <div style={{position:'absolute',inset:0,background:'linear-gradient(180deg,rgba(1,5,12,.78),transparent 24%,transparent 68%,rgba(1,5,12,.9))'}}/>
  <div style={{position:'absolute',left:90,top:66,color:'#e8edf7',letterSpacing:9,fontSize:24,fontWeight:700}}>SEMARANG / AFTER DARK</div>
  <div style={{position:'absolute',left:90,top:112,color:'#91a8c5',letterSpacing:4,fontSize:14}}>A CITY IN MOTION  •  2027</div>
  <div style={{position:'absolute',left:90,bottom:122,color:'#fff',fontSize:66,fontWeight:800,letterSpacing:3,textShadow:'0 3px 22px #000'}}>{p.label}</div>
  <div style={{position:'absolute',right:90,bottom:126,color:'#d4b78e',fontSize:19,letterSpacing:4}}>FIELD RECORDING / 01</div>
  <div style={{position:'absolute',left:90,right:90,bottom:76,height:2,background:'rgba(255,255,255,.25)'}}><div style={{height:2,width:(frame/FRAMES*100)+'%',background:'#e6a45c'}}/></div>
  <div style={{position:'absolute',inset:0,background:'#030711',opacity:1-fade,pointerEvents:'none'}}/>
 </div>;
};
registerRoot(()=> <Composition id="SemarangNightCinema" component={Film} durationInFrames={FRAMES} fps={FPS} width={W} height={H}/>);
