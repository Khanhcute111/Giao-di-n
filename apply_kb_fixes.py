from pathlib import Path
import re, sys
root = Path(sys.argv[1])
base = root / 'app/src/main/java/com/example/kinhbao'

def sub_file(name, pattern, replacement, label, flags=0):
    p = base / name
    s = p.read_text(encoding='utf-8')
    out, n = re.subn(pattern, lambda m: replacement, s, count=1, flags=flags)
    if n != 1:
        raise SystemExit(f'Cannot patch {label}: expected 1 match, got {n} in {name}')
    p.write_text(out, encoding='utf-8')
    print('Patched', label)

sub_file('Ui.java', r'''    static boolean darkText\(Context c\) \{.*?\n    \}\n''', '''    static boolean darkText(Context c) {
        int s = style(c);
        if (s == 2) return false;
        if (s == 0 || s == 1) return true;
        int color = customColor(c);
        double lum = (0.299 * android.graphics.Color.red(color)
                + 0.587 * android.graphics.Color.green(color)
                + 0.114 * android.graphics.Color.blue(color)) / 255.0;
        return lum > 0.58;
    }

    /** Màu nền đặc cũng lấy từ theme, không dùng màu cố định riêng cho layout. */
    static int solidBannerColor(Context c) {
        int s = style(c);
        int color = s == 2 ? 0xFF20232B
                : (s == 3 ? customColor(c) : (s == 1 ? 0xFFEDF1F7 : 0xFFF8F9FF));
        int alpha = Math.max(0, Math.min(100, prefs(c).getInt("opacity", 78)));
        return android.graphics.Color.argb(Math.round(255f * alpha / 100f),
                android.graphics.Color.red(color), android.graphics.Color.green(color),
                android.graphics.Color.blue(color));
    }
''', 'theme color resolver', re.S)

sub_file('BannerView.java', r'''        if \(layout == 2\) \{.*?\n        \} else \{\n            box\.setBackground\(glass\);\n        \}''', '''        if (layout == 2) {
            android.graphics.drawable.GradientDrawable solid =
                    Ui.round(c, Ui.solidBannerColor(c), Ui.prefs(c).getInt("radius", 28));
            solid.setStroke(dp(1), Ui.darkText(c) ? 0x33818A99 : 0x44FFFFFF);
            box.setBackground(solid);
        } else {
            box.setBackground(glass);
        }''', 'solid banner theme', re.S)

sub_file('NotifyService.java', r'''    @Override\n    public void onNotificationPosted\(StatusBarNotification sbn\) \{.*?\n    \}\n\n    @Override\n    public void onNotificationRemoved''', '''    private void skipped(String reason) {
        android.content.SharedPreferences p = Ui.prefs(this);
        p.edit().putString("last_skip_reason", reason)
                .putLong("last_skip_time", System.currentTimeMillis())
                .putInt("skip_count", p.getInt("skip_count", 0) + 1).apply();
    }

    @Override
    public void onNotificationPosted(StatusBarNotification sbn) {
        if (!Ui.prefs(this).getBoolean("enabled", true)) { skipped("Kính Báo đang tắt"); return; }
        String mode = Ui.prefs(this).getString("mode", "normal");
        if ("focus".equals(mode)) { skipped("Chế độ Tập trung đang bật"); return; }

        Notification n = sbn.getNotification();
        boolean own = sbn.getPackageName().equals(getPackageName());
        if (sbn.isOngoing()) { skipped("Thông báo đang chạy liên tục"); return; }
        if ((n.flags & Notification.FLAG_GROUP_SUMMARY) != 0) { skipped("Thông báo tổng hợp của nhóm"); return; }
        if (!own && Ui.prefs(this).getStringSet("muted", new HashSet<>())
                .contains(sbn.getPackageName())) { skipped("Ứng dụng này đã bị tắt banner"); return; }

        Ranking ranking = new Ranking();
        RankingMap map = getCurrentRanking();
        if (map != null && map.getRanking(sbn.getKey(), ranking)) {
            if (ranking.getImportance() < NotificationManager.IMPORTANCE_DEFAULT
                    && !Ui.prefs(this).getBoolean("show_silent", false)) {
                skipped("Thông báo im lặng đang bị lọc (có thể bật trong Cài đặt)"); return;
            }
            if (!ranking.matchesInterruptionFilter()) { skipped("Bị chế độ Không làm phiền của Android chặn"); return; }
        }

        KeyguardManager keyguard = getSystemService(KeyguardManager.class);
        PowerManager power = getSystemService(PowerManager.class);
        if (keyguard.isKeyguardLocked() || !power.isInteractive()) {
            skipped("Màn hình đang tắt hoặc khóa để bảo vệ riêng tư"); return;
        }

        CharSequence title = n.extras.getCharSequence(Notification.EXTRA_TITLE);
        CharSequence text = n.extras.getCharSequence(Notification.EXTRA_TEXT);
        if (title == null && text == null) { skipped("Ứng dụng gửi thông báo không có nội dung hiển thị"); return; }

        HistoryStore.add(this, sbn.getPackageName(),
                title == null ? "" : title.toString(),
                text == null ? "" : text.toString(), n.when);

        String content = title + "|" + text + "|" + n.when;
        if (content.equals(seen.put(sbn.getKey(), content))) return;

        BannerOverlay.show(this, sbn);
    }

    @Override
    public void onNotificationRemoved''', 'notification filtering and diagnostics', re.S)

sub_file('MainActivity.java', r'''        slider\(box, "Thời gian hiện banner", "seconds", 3, 12, 5, " giây"\);''', '''        slider(box, "Thời gian hiện banner", "seconds", 3, 12, 5, " giây");
        box.addView(toggle("Hiện cả thông báo im lặng", "show_silent", false));
        add(box, Ui.text(this,
                "Bật mục này để Kính Báo nhận thêm các thông báo có mức ưu tiên thấp. Android vẫn có thể chặn thông báo khi bật Không làm phiền.",
                12, GREY, false), 2);

        LinearLayout diagnostic = card(page);
        add(diagnostic, Ui.text(this, "Chẩn đoán thông báo", 16, DARK, true), 4);
        String lastReason = Ui.prefs(this).getString("last_skip_reason", "Chưa có thông báo nào bị bộ lọc bỏ qua.");
        int skippedCount = Ui.prefs(this).getInt("skip_count", 0);
        add(diagnostic, Ui.text(this, "Số lần bị lọc: " + skippedCount + "\\nLý do gần nhất: " + lastReason,
                13, GREY, false), 4);
        add(diagnostic, button("Xóa bộ đếm chẩn đoán", v -> {
            Ui.prefs(this).edit().putInt("skip_count", 0)
                    .putString("last_skip_reason", "Chưa có dữ liệu mới.").apply();
            select(4, false);
        }), 6);''', 'silent notifications toggle and diagnostics')
