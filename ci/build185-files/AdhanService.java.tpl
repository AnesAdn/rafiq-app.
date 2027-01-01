package __PKG__;

import android.app.Notification;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.media.AudioAttributes;
import android.media.AudioFocusRequest;
import android.media.AudioManager;
import android.media.MediaPlayer;
import android.net.Uri;
import android.os.Build;
import android.os.IBinder;
import android.os.PowerManager;

/** Plays the adhan in full from a foreground service, with stop and live volume actions. */
public class AdhanService extends Service {
    private static final int NID = 4801;
    private MediaPlayer mp;
    private PowerManager.WakeLock wl;
    private AudioManager am;
    private AudioFocusRequest afr;
    private String prayerName = "الصلاة";

    @Override
    public IBinder onBind(Intent i) { return null; }

    @Override
    public int onStartCommand(Intent in, int flags, int startId) {
        if (in != null && "STOP".equals(in.getAction())) {
            finish(false);
            return START_NOT_STICKY;
        }
        if (in != null && ("LOWER_VOLUME".equals(in.getAction()) || "NORMAL_VOLUME".equals(in.getAction()))) {
            boolean lowered = "LOWER_VOLUME".equals(in.getAction());
            try { if (mp != null && mp.isPlaying()) mp.setVolume(lowered ? 0.35f : 1.0f, lowered ? 0.35f : 1.0f); } catch (Throwable ignored) { }
            updatePlaybackNotification(lowered);
            return START_NOT_STICKY;
        }
        String prayer = in == null ? null : in.getStringExtra("prayer");
        String voice = in == null ? null : in.getStringExtra("voice");
        if (prayer == null) prayer = "الصلاة";
        prayerName = prayer;
        if (voice == null) voice = "4";
        try {
            PrayerAlarmScheduler.createChannels(this);
            Notification n = buildPlaybackNotification(false);
            try {
                if (Build.VERSION.SDK_INT >= 29) startForeground(NID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK);
                else startForeground(NID, n);
            } catch (Throwable t) {
                try { ((android.app.NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE)).notify(NID, n); }
                catch (Throwable ignored) { }
            }
            PowerManager pm = (PowerManager) getSystemService(Context.POWER_SERVICE);
            if (pm != null) {
                wl = pm.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "rafiq:adhan");
                wl.acquire(6 * 60 * 1000L);
            }
            int res = PrayerAlarmScheduler.resSound(prayer, voice);
            if (res == 0) { finish(false); return START_NOT_STICKY; }
            requestFocus();
            if (mp != null) { try { mp.release(); } catch (Throwable ignored) { } }
            mp = new MediaPlayer();
            mp.setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build());
            mp.setDataSource(this, Uri.parse("android.resource://" + getPackageName() + "/" + res));
            mp.setOnCompletionListener(m -> finish(true));
            mp.setOnErrorListener((m, w, e) -> { finish(false); return true; });
            mp.prepare();
            mp.start();
        } catch (Throwable t) {
            finish(false);
        }
        return START_NOT_STICKY;
    }

    private Notification buildPlaybackNotification(boolean lowered) {
        Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(this, "native_adhan_play3") : new Notification.Builder(this);
        Intent stop = new Intent(this, AdhanService.class).setAction("STOP");
        PendingIntent sp = PendingIntent.getService(this, 61, stop, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        Intent volume = new Intent(this, AdhanService.class).setAction(lowered ? "NORMAL_VOLUME" : "LOWER_VOLUME");
        PendingIntent vp = PendingIntent.getService(this, 64, volume, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        b.setSmallIcon(getResources().getIdentifier("ic_stat_notify", "drawable", getPackageName()))
         .setContentTitle("🕌 حان الآن موعد أذان " + prayerName)
         .setContentText(lowered ? "تم خفض الصوت · حيَّ على الصلاة" : "حيَّ على الصلاة · حيَّ على الفلاح")
         .setStyle(new Notification.BigTextStyle().bigText("حيَّ على الصلاة · حيَّ على الفلاح\nاترك ما بيدك وأقبل على ربّك — الصلاة نور."))
         .setColor(0xFF0B6B4D).setShowWhen(true).setWhen(System.currentTimeMillis())
         .setCategory(Notification.CATEGORY_ALARM).setVisibility(Notification.VISIBILITY_PUBLIC).setOngoing(true).setOnlyAlertOnce(true).setPriority(Notification.PRIORITY_HIGH)
         .addAction(android.R.drawable.ic_menu_close_clear_cancel, "إيقاف الأذان", sp)
         .addAction(android.R.drawable.ic_media_rew, lowered ? "استعادة الصوت" : "خفض الصوت", vp);
        Intent li = getPackageManager().getLaunchIntentForPackage(getPackageName());
        if (li != null) b.setContentIntent(PendingIntent.getActivity(this, 62, li, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
        return b.build();
    }

    private void updatePlaybackNotification(boolean lowered) {
        try {
            android.app.NotificationManager nm = (android.app.NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
            if (nm != null) nm.notify(NID, buildPlaybackNotification(lowered));
        } catch (Throwable ignored) { }
    }

    private void requestFocus() {
        try {
            am = (AudioManager) getSystemService(Context.AUDIO_SERVICE);
            if (am == null) return;
            if (Build.VERSION.SDK_INT >= 26) {
                AudioAttributes aa = new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build();
                afr = new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT).setAudioAttributes(aa).build();
                am.requestAudioFocus(afr);
            } else {
                am.requestAudioFocus(null, AudioManager.STREAM_ALARM, AudioManager.AUDIOFOCUS_GAIN_TRANSIENT);
            }
        } catch (Throwable ignored) { }
    }

    private void abandonFocus() {
        try {
            if (am == null) return;
            if (Build.VERSION.SDK_INT >= 26) { if (afr != null) am.abandonAudioFocusRequest(afr); }
            else am.abandonAudioFocus(null);
        } catch (Throwable ignored) { }
        afr = null;
    }

    private void finish(boolean completed) {
        try { if (mp != null) { mp.release(); mp = null; } } catch (Throwable ignored) { }
        abandonFocus();
        try { if (wl != null && wl.isHeld()) wl.release(); } catch (Throwable ignored) { }
        try { stopForeground(true); } catch (Throwable ignored) { }
        if (completed) {
            try {
                android.app.NotificationManager nm = (android.app.NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
                if (nm != null) {
                    if (Build.VERSION.SDK_INT >= 26 && nm.getNotificationChannel("native_adhan_done") == null) {
                        android.app.NotificationChannel ch = new android.app.NotificationChannel("native_adhan_done", "دعاء بعد الأذان", android.app.NotificationManager.IMPORTANCE_LOW);
                        ch.setSound(null, null);
                        nm.createNotificationChannel(ch);
                    }
                    Notification.Builder d = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(this, "native_adhan_done") : new Notification.Builder(this);
                    d.setSmallIcon(getResources().getIdentifier("ic_stat_notify", "drawable", getPackageName()))
                     .setContentTitle("🤲 دعاء بعد الأذان")
                     .setContentText("اللهم ربَّ هذه الدعوة التامة والصلاة القائمة، آتِ محمدًا الوسيلة والفضيلة")
                     .setStyle(new Notification.BigTextStyle().bigText("اللهم ربَّ هذه الدعوة التامة والصلاة القائمة، آتِ محمدًا الوسيلة والفضيلة، وابعثه مقامًا محمودًا الذي وعدته.\nوالدعاء بين الأذان والإقامة لا يُرَدّ."))
                     .setColor(0xFF0B6B4D).setAutoCancel(true);
                    if (Build.VERSION.SDK_INT >= 26) d.setTimeoutAfter(20 * 60 * 1000L);
                    Intent li = getPackageManager().getLaunchIntentForPackage(getPackageName());
                    if (li != null) d.setContentIntent(PendingIntent.getActivity(this, 63, li, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
                    nm.notify(NID + 1, d.build());
                }
            } catch (Throwable ignored) { }
        }
        stopSelf();
    }

    @Override
    public void onDestroy() {
        try { if (mp != null) mp.release(); } catch (Throwable ignored) { }
        try { if (wl != null && wl.isHeld()) wl.release(); } catch (Throwable ignored) { }
        super.onDestroy();
    }
}
