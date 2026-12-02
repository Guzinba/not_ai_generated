const dev4Payload=__DEV4_PAYLOAD__;
(async()=>{
 const results=[], errors=[];
 window.addEventListener('error',e=>errors.push(e.message));
 const delay=ms=>new Promise(r=>setTimeout(r,ms));
 async function upload(id,data,name){
   const input=document.getElementById(id), transfer=new DataTransfer();
   transfer.items.add(new File([JSON.stringify(data)],name,{type:'application/json'}));
   const original=FileReader.prototype.readAsText;
   const loaded=new Promise((resolve,reject)=>{
     FileReader.prototype.readAsText=function(...args){this.addEventListener('load',resolve,{once:true});this.addEventListener('error',reject,{once:true});return original.apply(this,args);};
   });
   input.files=transfer.files;input.dispatchEvent(new Event('change',{bubbles:true}));
   FileReader.prototype.readAsText=original;
   await loaded;
 }
 try{
 for(const item of dev4Payload){
   await upload('in-case',item.case,item.case.id+'.case.json');
   await upload('in-sol',item.solution,item.name);
   if(!simResult.ok)throw Error(item.name+': '+simResult.error);
   const m=simResult.metrics, e=item.expected;
   if(!m.complete||m.unmet_target!==0)throw Error(item.name+': incomplete');
   if(m.reroute_count!==e.reroute_count)throw Error(item.name+': reroute count differs');
   if(Math.abs(m.makespan_minutes-e.makespan_minutes)>1e-8)throw Error(item.name+': makespan differs');
   if(Math.abs(m.distance_km-e.distance_km)>0.0100001)throw Error(item.name+': distance differs by more than 0.01 km');
   const start=simTime;
   document.getElementById('btn-play').click();
   if(!isRunning)throw Error('Start did not activate playback');
   await delay(120);
   document.getElementById('btn-play').click();
   // Headless browsers may throttle animation frames; also exercise actual frame loop directly.
   const before=simTime;isRunning=true;lastTs=100;loop(1100);isRunning=false;
   if(simTime<=before)throw Error('Animation clock did not advance');
   results.push({name:item.name,complete:m.complete,makespan:m.makespan_minutes,distance:m.distance_km,
    python_distance:e.distance_km,distance_delta:m.distance_km-e.distance_km,reroutes:m.reroute_count,
    python_reroutes:e.reroute_count,display_distance:document.getElementById('m-dist').textContent,animation_advanced:true});
 }
 if(errors.length)throw Error(errors.join('; '));
 const output=document.createElement('pre');output.id='dev4-test-result';output.hidden=true;output.textContent=JSON.stringify({ok:true,results,errors});document.body.appendChild(output);
 }catch(e){const out=document.createElement('pre');out.id='dev4-test-result';out.hidden=true;out.textContent=JSON.stringify({ok:false,error:String(e),results,errors});document.body.appendChild(out);}
})();
