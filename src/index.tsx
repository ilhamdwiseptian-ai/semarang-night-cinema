import React from 'react';
import {Composition,registerRoot,staticFile,useCurrentFrame} from 'remotion';
import {DURATION_SECONDS,sampleCamera} from './world/path';
const W=1920,H=1080,FPS=30,FRAMES=DURATION_SECONDS*FPS;
const Film:React.FC=()=>{
 const frame=useCurrentFrame(),sec=frame/FPS,p=sampleCamera(sec);
 const zoom=1.05+Math.min(sec/64,.8);
 const dx=-p.x*.035,dy=p.z*.035;
 return <div style={{width:W,height:H,overflow:'hidden',background:'#050912',position:'relative',fontFamily:'Arial,sans-serif'}}>
  <img src={staticFile('city/city-preview.png')} style={{position:'absolute',width:W*1.8,height:W*1.8,left:'50%',top:'50%',objectFit:'cover',transform:'translate(-50%,-50%) scale('+zoom+') translate('+dx+'px,'+dy+'px)',filter:'brightness(.9) contrast(1.18) saturate(.75)'}}/>
  <div style={{position:'absolute',inset:0,background:'linear-gradient(180deg,rgba(1,5,12,.68),transparent 28%,transparent 68%,rgba(1,5,12,.82))'}}/>
  <div style={{position:'absolute',left:90,top:70,color:'#e8edf7',letterSpacing:8,fontSize:25,fontWeight:700}}>SEMARANG / AFTER DARK</div>
  <div style={{position:'absolute',left:90,bottom:100,color:'#fff',fontSize:62,fontWeight:800,letterSpacing:3,textShadow:'0 3px 18px #000'}}>{p.label}</div>
  <div style={{position:'absolute',right:90,bottom:105,color:'#a9b9d2',fontSize:20,letterSpacing:4}}>FIELD RECORDING  /  2027</div>
  <div style={{position:'absolute',left:90,right:90,bottom:65,height:2,background:'rgba(255,255,255,.25)'}}><div style={{height:2,width:(frame/FRAMES*100)+'%',background:'#e6a45c'}}/></div>
 </div>;
};
registerRoot(()=> <Composition id="SemarangNightCinema" component={Film} durationInFrames={FRAMES} fps={FPS} width={W} height={H}/>);
