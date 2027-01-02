#!/usr/bin/env python3
import json,shutil,sys
from pathlib import Path
if len(sys.argv)!=3: raise SystemExit("usage: apply-build191.py PROJECT WORKSPACE")
project,workspace=Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve()
def patch(path,old,new,label):
 p=project/path;s=p.read_text(encoding="utf-8")
 if new in s:return
 if old not in s:raise SystemExit("Missing Build190 anchor: "+label)
 p.write_text(s.replace(old,new,1),encoding="utf-8")
patch("native-assets/adhan/AdhanService.java.tpl",'''            mp.setOnCompletionListener(m -> finish(true));
            mp.setOnErrorListener((m, w, e) -> { finish(false); return true; });
            mp.prepare();
            // Apply the current state after preparation and before the first audio frame.
            mp.setVolume(volumeLowered ? 0.35f : 1.0f, volumeLowered ? 0.35f : 1.0f);
            mp.start();''','''            final MediaPlayer player = mp;
            player.setOnPreparedListener(prepared -> {
                if (mp != prepared) { try { prepared.release(); } catch (Throwable ignored) { } return; }
                try {
                    prepared.setVolume(volumeLowered ? 0.35f : 1.0f, volumeLowered ? 0.35f : 1.0f);
                    prepared.start();
                } catch (Throwable t) { if (mp == prepared) finish(false); }
            });
            player.setOnCompletionListener(completed -> { if (mp == completed) finish(true); });
            player.setOnErrorListener((failed, what, extra) -> { if (mp == failed) finish(false); return true; });
            // prepareAsync keeps the service main thread responsive during audio setup.
            player.prepareAsync();''',"async MediaPlayer")
patch("native-assets/adhan/AdhanService.java.tpl",'''    private void finish(boolean completed) {
        releasePlayback();
        try { stopForeground(true); } catch (Throwable ignored) { }''','''    private void stopForegroundCompat() {
        try { if (Build.VERSION.SDK_INT >= 24) stopForeground(STOP_FOREGROUND_REMOVE); else stopForeground(true); }
        catch (Throwable ignored) { }
    }
    private void finish(boolean completed) {
        releasePlayback();
        stopForegroundCompat();''',"foreground removal")
patch("native-assets/adhan/AdhanService.java.tpl",'''        releasePlayback();
        try { stopForeground(true); } catch (Throwable ignored) { }
        if (activeService == this) activeService = null;''','''        releasePlayback();
        stopForegroundCompat();
        if (activeService == this) activeService = null;''',"onDestroy cleanup")
patch("native-assets/adhan/PrayerAlarmScheduler.java.tpl",'''    private static final int BASE = 52000;
    private static final int MAX = 100;
    static final String ACTION = "__PKG__.PRAYER_ALARM";''','''    private static final int BASE = 52000;
    private static final int MAX = 100;
    private static final String STATE_PREFS = "RafiqPrayerAlarmScheduler";
    private static final String KEY_SCHEDULED_COUNT = "scheduled_count";
    static final String ACTION = "__PKG__.PRAYER_ALARM";''',"scheduler prefs")
patch("native-assets/adhan/PrayerAlarmScheduler.java.tpl",'''                int id = BASE + n;
                n++;
                Intent in = new Intent(c, AdhanAlarmReceiver.class).setAction(ACTION);''','''                int id = BASE + n;
                Intent in = new Intent(c, AdhanAlarmReceiver.class).setAction(ACTION);''',"alarm counter")
patch("native-assets/adhan/PrayerAlarmScheduler.java.tpl",'''                } else {
                    am.setExact(AlarmManager.RTC_WAKEUP, at, pi);
                }
            }
        } catch (Throwable ignored) { }
    }''','''                } else {
                    am.setExact(AlarmManager.RTC_WAKEUP, at, pi);
                }
                n++;
                c.getSharedPreferences(STATE_PREFS, Context.MODE_PRIVATE).edit().putInt(KEY_SCHEDULED_COUNT, n).apply();
            }
        } catch (Throwable ignored) { }
    }''',"persist count")
patch("native-assets/adhan/PrayerAlarmScheduler.java.tpl",'''    public static void cancel(Context context) {
        try {
            AlarmManager am = (AlarmManager) context.getSystemService(Context.ALARM_SERVICE);
            if (am == null) return;
            for (int i = 0; i < MAX; i++) {
                Intent in = new Intent(context, AdhanAlarmReceiver.class).setAction(ACTION);
                PendingIntent pi = PendingIntent.getBroadcast(context, BASE + i, in, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
                am.cancel(pi);
                pi.cancel();
            }
        } catch (Throwable ignored) { }
    }''','''    public static void cancel(Context context) {
        try {
            Context c = context.getApplicationContext();
            AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
            if (am == null) return;
            android.content.SharedPreferences prefs = c.getSharedPreferences(STATE_PREFS, Context.MODE_PRIVATE);
            int count = prefs.getInt(KEY_SCHEDULED_COUNT, -1);
            if (count < 0 || count > MAX) count = MAX;
            for (int i = 0; i < count; i++) {
                Intent in = new Intent(c, AdhanAlarmReceiver.class).setAction(ACTION);
                PendingIntent pi = PendingIntent.getBroadcast(c, BASE + i, in, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
                am.cancel(pi); pi.cancel();
            }
            prefs.edit().putInt(KEY_SCHEDULED_COUNT, 0).apply();
        } catch (Throwable ignored) { }
    }''',"bounded cancellation")
patch("www/index.html",''' if(!ADOK)try{var xh=new XMLHttpRequest();xh.open("HEAD","adhan/ad1.mp3",false);xh.send();ADOK=xh.status===200}catch(e){}''',"","sync HEAD removal")
patch("www/index.html",''' var last=sig();schedule();
 function again(){var s=sig();if(s!==last){last=s;schedule()}}
 setInterval(again,20000);''',''' var last=sig();schedule();
 function again(){var s=sig();if(s!==last){last=s;schedule()}}
 // Browser preview asset detection is asynchronous; never block the WebView main thread.
 if(!ADOK&&typeof fetch==="function"){
  fetch("adhan/ad1.mp3",{method:"HEAD",cache:"no-store"}).then(function(response){
   ADOK=!!response.ok;if(sn)sn.value=ADOK?S.sn:"0";
   if(adn)adn.textContent=ADOK?"":"ملفات الأذان غير موجودة (www/adhan)";
   if(adt)adt.disabled=!ADOK;again();
  }).catch(function(){ADOK=false;if(sn)sn.value="0";if(adt)adt.disabled=true;if(adn)adn.textContent="ملفات الأذان غير موجودة (www/adhan)";});
 }
 setInterval(again,20000);''',"async HEAD")
test=workspace/"ci/build191-files/test-build191-adhan-performance.js"
if not test.is_file():raise SystemExit("Missing Build191 test")
shutil.copy2(test,project/"scripts/test-build191-adhan-performance.js")
pp=project/"package.json";pkg=json.loads(pp.read_text(encoding="utf-8"))
if pkg.get("release",{}).get("androidVersionName")!="v1" or int(pkg["release"]["androidVersionCode"])!=190:raise SystemExit("Build191 requires verified Build190 base")
pkg["release"]["androidVersionCode"]=191
cmd="node scripts/test-build191-adhan-performance.js"
if cmd not in pkg["scripts"]["verify"]:pkg["scripts"]["verify"]+=" && "+cmd
pp.write_text(json.dumps(pkg,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
# Keep the project documentation and canonical app2 workflow in sync with the lockfile.
readme_path=project/"README.md"
readme=readme_path.read_text(encoding="utf-8")
tick=chr(96)
readme=readme.replace("- رقم البناء الداخلي: "+tick+"130"+tick+" كتحديث جديد أعلى من Build128.", "- رقم البناء الداخلي الحالي: "+tick+"191"+tick+"، واسم الإصدار الظاهر "+tick+"v1"+tick+".")
readme_lines=[line for line in readme.splitlines() if "قفل نسخ npm الانتقالية" not in line and "لم يتم إنشاء "+tick+"package-lock.json"+tick not in line]
readme="\n".join(readme_lines)+"\n"
readme=readme.replace("## قيود يجب التحقق منها قبل الإصدار العام\n", "## قيود يجب التحقق منها قبل الإصدار العام\n\n- يوجد package-lock.json؛ استخدم npm ci ثم REQUIRE_BUNDLED_FONTS=1 npm run verify.\n")
if "## Build 191 — Native adhan responsiveness" not in readme:
    readme += "\n## Build 191 — Native adhan responsiveness\n\n- Native adhan audio preparation now uses MediaPlayer.prepareAsync() with stale-player callback guards.\n- Foreground notification removal is API-aware.\n- Native prayer alarm cancellation uses a persisted scheduled count after a one-time legacy cleanup sweep.\n- Browser adhan preview detection uses asynchronous fetch rather than synchronous XHR.\n- R8 and resource shrinking remain disabled pending a separate keep-rule and device-test pass.\n"
readme_path.write_text(readme,encoding="utf-8")
workflow_path=project/".github/workflows/build.yml"
workflow=workflow_path.read_text(encoding="utf-8").replace("run: npm install --no-audit --no-fund","run: npm ci --no-audit --no-fund")
start=workflow.find("      - name: Verify source and test conversion pipelines\n")
end=workflow.find("      - name: Bundle and validate Hafs text\n",start)
if start>=0 and end>start:
    workflow=workflow[:start]+"      - name: Run complete source verification suite\n        working-directory: project\n        run: REQUIRE_BUNDLED_FONTS=1 npm run verify\n\n"+workflow[end:]
elif "Run complete source verification suite" not in workflow:
    raise SystemExit("Could not locate canonical workflow verification step")
workflow_path.write_text(workflow,encoding="utf-8")

# Keep README metadata aligned with package.json.
rp=project/"README.md"
rs=rp.read_text(encoding="utf-8")
rs=rs.replace(chr(96)+"130"+chr(96),chr(96)+"191"+chr(96))
rp.write_text(rs,encoding="utf-8")
# Make the release metadata assertion follow package.json rather than a frozen old build number.
tp=project/"scripts/test-app-experience.js"
ts=tp.read_text(encoding="utf-8")
old="if (!readme.includes('Node.js 24 LTS') || !readme.includes('"+chr(96)+"130"+chr(96)+"')) fail('README build/runtime metadata is stale');"
new="if (!readme.includes('Node.js 24 LTS') || !readme.includes(String.fromCharCode(96) + String(pkg.release.androidVersionCode) + String.fromCharCode(96))) fail('README build/runtime metadata is stale');"
if old in ts: tp.write_text(ts.replace(old,new,1),encoding="utf-8")
elif new not in ts: raise SystemExit("README version assertion anchor missing")


# Use the committed npm lockfile and run the same complete suite in the app2 workflow.
wp=project/".github/workflows/build.yml"
ws=wp.read_text(encoding="utf-8").replace("run: npm install --no-audit --no-fund","run: npm ci --no-audit --no-fund")
a=ws.find("      - name: Verify source and test conversion pipelines\\n")
b=ws.find("      - name: Bundle and validate Hafs text\\n",a)
if a>=0 and b>a:
    existing=ws[a:b]
    if "Run complete source verification suite" not in existing:
        existing += "      - name: Run complete source verification suite\n        working-directory: project\n        run: REQUIRE_BUNDLED_FONTS=1 npm run verify\n\n"
    ws=ws[:a]+existing+ws[b:]
elif "Run complete source verification suite" not in ws:
    raise SystemExit("Could not locate canonical workflow verification step")
wp.write_text(ws,encoding="utf-8")

# Keep the older Build187 lifecycle regression aligned with asynchronous preparation.
p187=project/"scripts/test-build187-progress-adhan-reader.js"
s187=p187.read_text(encoding="utf-8")
s187=s187.replace("'mp.setVolume(volumeLowered ? 0.35f : 1.0f'", "'prepared.setVolume(volumeLowered ? 0.35f : 1.0f'")
p187.write_text(s187,encoding="utf-8")

# Earlier release-contract tests must remain valid for subsequent incremental builds.
p190=project/"scripts/test-build190-reading-continuity.js"
s190=p190.read_text(encoding="utf-8")
s190=s190.replace("pkg.release?.androidVersionCode !== 190", "pkg.release?.androidVersionCode < 190")
s190=s190.replace("release identity must be v1 / 190", "release identity must be v1 / 190 or later")
p190.write_text(s190,encoding="utf-8")




# The canonical workflow runs the full npm verify script, so contract tests accept that
# instead of requiring each test command to be repeated as a separate workflow line.
p=project/"scripts/test-firebase-rules.js"
t=p.read_text(encoding="utf-8")
t=t.replace("if (!read(workflow).includes('node scripts/test-firebase-rules.js')) fail(workflow + ' does not run Firebase rules validation');",
"if (!read(workflow).includes('node scripts/test-firebase-rules.js') && !read(workflow).includes('npm run verify')) fail(workflow + ' does not run Firebase rules validation');")
p.write_text(t,encoding="utf-8")
p=project/"scripts/test-firebase-auth.js"
t=p.read_text(encoding="utf-8")
t=t.replace("if (!read(file).includes('node scripts/test-firebase-auth.js')) fail(file + ' does not execute the auth/App Check test');",
"if (!read(file).includes('node scripts/test-firebase-auth.js') && !read(file).includes('npm run verify')) fail(file + ' does not execute the auth/App Check test');")
p.write_text(t,encoding="utf-8")
p=project/"scripts/test-native-media-contract.js"
t=p.read_text(encoding="utf-8")
t=t.replace("if (!wf.includes('node scripts/test-native-media-contract.js')) fail(`${name} workflow must run native Media3 contract checks`);",
"if (!wf.includes('node scripts/test-native-media-contract.js') && !wf.includes('npm run verify')) fail(`${name} workflow must run native Media3 contract checks`);")
p.write_text(t,encoding="utf-8")

print("Build191 source patch applied.")
