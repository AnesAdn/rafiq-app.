#!/usr/bin/env python3
import json,shutil,sys
from pathlib import Path
root=Path(sys.argv[1]).resolve(); assets=Path(sys.argv[2]).resolve()
for dst,src in {'www/build185.css':'build185.css','www/build185.js':'build185.js','scripts/test-build185-reader-adhan.js':'test-build185-reader-adhan.js','native-assets/adhan/AdhanService.java.tpl':'AdhanService.java.tpl'}.items():
    target=root/dst;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(assets/src,target)
idx=root/'www/index.html';html=idx.read_text(encoding='utf-8')
assert 'href="build184.css"' in html and 'src="build184.js"' in html
if 'href="build185.css"' not in html: html=html.replace('href="build184.css"','href="build184.css">\n<link rel="stylesheet" href="build185.css"',1)
if 'src="build185.js"' not in html: html=html.replace('<script src="build184.js"></script>','<script src="build184.js"></script>\n<script src="build185.js"></script>',1)
old='var byP=[],jp={},cur=1,mark=-1,isOpen=false,bms='
new='var byP=[],jp={},cur=1,mark=-1,isOpen=false,focusRequest=0,bms='
assert old in html,'reader state declaration missing'
html=html.replace(old,new,1)
old='p=Math.max(1,Math.min(604,p||1));cur=p;st.set("rd_last",p);'
new='p=Math.floor(Number(p)||1);p=Math.max(1,Math.min(604,p));cur=p;st.set("rd_last",p);'
assert old in html,'reader page clamp missing'
html=html.replace(old,new,1)
old=''' window.__rafiqFocusQuranAyah=function(surah,ayah){try{var target=A.findIndex(function(row){return +row[0]===+surah&&+row[1]===+ayah});if(target<0)return false;var targetPage=+A[target][2]||1;if(!rd.classList.contains("b134-reader-active"))openRd(targetPage);else if(cur!==targetPage)render(targetPage);var mark=function(){var old=rp.querySelectorAll(".ay.b144-playing");Array.prototype.forEach.call(old,function(el){el.classList.remove("b144-playing");el.removeAttribute("aria-current")});var verse=rp.querySelector('.ay[data-i="'+target+'"]');if(!verse)return false;verse.classList.add("b144-playing");verse.setAttribute("aria-current","location");try{verse.scrollIntoView({block:"center",behavior:"auto"})}catch(e){}return true};if(!mark())setTimeout(mark,40);return true}catch(e){return false}};'''
new=''' window.__rafiqFocusQuranAyah=function(surah,ayah){try{var target=A.findIndex(function(row){return +row[0]===+surah&&+row[1]===+ayah});if(target<0)return false;var request=++focusRequest,targetPage=+A[target][2]||1;if(!rd.classList.contains("b134-reader-active"))openRd(targetPage);else if(cur!==targetPage)render(targetPage);var attempts=0;function mark(){if(request!==focusRequest||!rd.classList.contains("b134-reader-active"))return false;var verse=rp.querySelector('.ay[data-i="'+target+'"]');if(!verse){if(attempts++<4)setTimeout(mark,45);return false}var old=rp.querySelectorAll(".ay.b144-playing");Array.prototype.forEach.call(old,function(el){el.classList.remove("b144-playing");el.removeAttribute("aria-current")});verse.classList.add("b144-playing");verse.setAttribute("aria-current","location");try{verse.scrollIntoView({block:"center",behavior:"auto"})}catch(e){}return true}if(!mark())setTimeout(mark,45);return true}catch(e){return false}};'''
assert old in html,'canonical verse focus function missing'
html=html.replace(old,new,1)
old='function hideRd(){try{window.dispatchEvent(new Event("rafiqmushafclosed"))}'
new='function hideRd(){focusRequest++;try{window.dispatchEvent(new Event("rafiqmushafclosed"))}'
assert old in html,'reader close function missing'
html=html.replace(old,new,1)
idx.write_text(html,encoding='utf-8')
previous_test=root/'scripts/test-build184-premium-card.js';prev=previous_test.read_text(encoding='utf-8')
strict="if(p.release?.androidVersionCode!==184||p.release?.androidVersionName!=='v1')fail('release must be v1 / 184');"
forward="if(Number(p.release?.androidVersionCode||0)<184||p.release?.androidVersionName!=='v1')fail('release must be v1 / 184 or later');"
assert strict in prev,'Build184 exact version assertion missing'
previous_test.write_text(prev.replace(strict,forward,1),encoding='utf-8')
service=(root/'native-assets/adhan/AdhanService.java.tpl').read_text(encoding='utf-8')
for token in ['"LOWER_VOLUME"','"NORMAL_VOLUME"','setVolume(lowered ? 0.35f : 1.0f','"إيقاف الأذان"','lowered ? "استعادة الصوت" : "خفض الصوت"']:
    assert token in service,'native adhan volume/stop action missing: '+token
pkg=root/'package.json';data=json.loads(pkg.read_text(encoding='utf-8'));data['release']['androidVersionCode']=185;data['release']['androidVersionName']='v1'
cmd='node scripts/test-build185-reader-adhan.js'
if cmd not in data['scripts']['verify']:data['scripts']['verify']+=' && '+cmd
pkg.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Build185 source changes applied.')
