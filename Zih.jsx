import React from 'react';
import {Composition, AbsoluteFill, useCurrentFrame, registerRoot} from 'remotion';

function Title() {
  const frame = useCurrentFrame();
  const progress = 1 - Math.pow(1 - Math.min(frame / 30, 1), 3);
  return <AbsoluteFill style={{background:'#101823',color:'#fafafa',justifyContent:'center',paddingLeft:94,fontFamily:'sans-serif'}}>
    <div style={{height:9,width:progress*220,background:'#ff975b'}}/>
    <div style={{opacity:progress,transform:'translateY('+ (1-progress)*50 +'px)',fontSize:148,fontWeight:800}}>Zih Studio</div>
    <div style={{opacity:progress**4,fontSize:52,letterSpacing:6}}>智能影视剪辑工作流</div>
  </AbsoluteFill>;
}
registerRoot(()=> <Composition id="Zih" durationInFrames={90} width={1080} height={1920} fps={30} component={Title}/>);
