'use strict';
const fs=require('fs');
const path=require('path');
const vm=require('vm');
const root=path.resolve(__dirname,'..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const fail=m=>{throw new Error('Build141 lazy loader test: '+m)};
function element(id){return{id,disabled:false,hidden:true,textContent:'',title:'',innerHTML:'',attrs:{},events:{},setAttribute(k,v){this.attrs[k]=String(v)},getAttribute(k){return this.attrs[k]||null},addEventListener(k,fn){this.events[k]=fn}}}
function setup(riwayah,saved){
 const els={'b141-tajweed-toggle':element('toggle'),'b141-tajweed-legend':element('legend'),'b141-tajweed-panel':element('panel'),'rd':element('rd')};
 els.rd.classList={contains:name=>name==='b134-reader-active'};
 const doc={readyState:'complete',head:{appendChild(script){ctx.injected=script}},getElementById:id=>els[id]||null,createElement:tag=>({tagName:tag,async:false,src:'',onload:null,onerror:null}),addEventListener(){}};
 const ctx={document:doc,RIW:riwayah,st:{value:saved,get(){return this.value},set(k,v){this.value=v}},__rafiqReaderRenderCurrentCalls:0,__rafiqReaderRenderCurrent(){this.__rafiqReaderRenderCurrentCalls++}};
 ctx.window=ctx;vm.runInNewContext(read('www/build141-tajweed.js'),ctx);return{ctx,els,api:ctx.RafiqTajweed};
}
function fakeData(riwayah){return{version:1,riwayah,categories:{ikhfa:{label:'إخفاء',description:'توضيح'}},rules:{ikhfaa:{name:'إخفاء حقيقي',description:'مع الغنة',category:'ikhfa'}},coverage:{percent:99.1},ayahs:{'1:1':[[0,3,'ikhfaa']]}}}
{
 const{ctx,api,els}=setup('warsh',false);
 if(api.ready||api.isEnabled())fail('startup must leave Tajweed unloaded and off');
 if(ctx.injected)fail('annotation file was fetched at startup');
 if(els['b141-tajweed-toggle'].disabled)fail('user cannot request the data');
 api.setEnabled(true);
 if(!ctx.injected||ctx.injected.src!=='tajweed-warsh.js')fail('wrong or missing Warsh data request');
 ctx.RAFIQ_TAJWEED_DATA=fakeData('warsh');ctx.injected.onload();
 if(!api.ready||!api.isEnabled())fail('Warsh data failed to load');
 const marked=api.decorate(1,1,'نص تجريبي');
 if(!marked.includes('b141-tj-ikhfa')||!marked.includes('data-rules="ikhfaa"'))fail('rule span did not render after load');
 if(ctx.__rafiqReaderRenderCurrentCalls<1)fail('active page was not refreshed after load');
 api.setEnabled(false);
 if(api.isEnabled()||els['b141-tajweed-toggle'].attrs['aria-pressed']!=='false')fail('toggle off did not remove the paint state');
}
{
 const{ctx,api}=setup('hafs',true);
 if(ctx.injected)fail('saved opt-in preloaded at app startup');
 api.onReaderOpen();
 if(!ctx.injected||ctx.injected.src!=='tajweed-hafs.js')fail('saved setting did not load the matching riwayah on open');
 ctx.RAFIQ_TAJWEED_DATA=fakeData('hafs');ctx.injected.onload();
 if(!api.ready||!api.isEnabled())fail('saved preference was not restored after load');
}
{
 const{ctx,api,els}=setup('hafs',false);
 api.showLegend();
 if(!ctx.injected||ctx.injected.src!=='tajweed-hafs.js')fail('legend did not request local data');
 ctx.RAFIQ_TAJWEED_DATA=fakeData('hafs');ctx.injected.onload();
 if(api.isEnabled())fail('legend opened with colouring enabled');
 if(els['b141-tajweed-panel'].hidden)fail('legend did not show');
}
console.log('Build141 lazy Tajweed loader tests passed: no startup preload, correct riwayah, saved opt-in and on-demand legend.');
