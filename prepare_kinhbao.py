#!/usr/bin/env python3
"""Apply Kính Báo branding to the pinned Smart Island GPL-3.0 source."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "source")
gradle = root / "app/build.gradle.kts"
settings = root / "settings.gradle.kts"
if not gradle.is_file() or not settings.is_file():
    raise SystemExit("Smart Island source tree is incomplete")

def replace_once(path: Path, old: str, new: str):
    data = path.read_text(encoding="utf-8")
    if old not in data:
        raise SystemExit(f"Expected text not found in {path}: {old}")
    path.write_text(data.replace(old, new, 1), encoding="utf-8")

# Keep the upstream Kotlin namespace so all original source references remain intact.
replace_once(gradle, 'applicationId = "com.agupta07505.smartisland"',
             'applicationId = "com.duykhanh.kinhbao"')
replace_once(gradle, 'versionCode = 9', 'versionCode = 10')
replace_once(gradle, 'versionName = "7.6.0"', 'versionName = "7.6.0-kb1"')
replace_once(settings, 'rootProject.name = "Smart Island"', 'rootProject.name = "Kính Báo"')

# Change the visible product identity while preserving upstream attribution/license notices.
for path in (root / "app/src/main/res").glob("values*/strings.xml"):
    data = path.read_text(encoding="utf-8")
    data = re.sub(r'(<string name="app_name">).*?(</string>)',
                  r'\1Kính Báo\2', data, count=1)
    data = re.sub(r'(<string name="app_subtitle">).*?(</string>)',
                  r'\1Thông báo thông minh\2', data, count=1)
    data = re.sub(r'(<string name="accessibility_service_label">).*?(</string>)',
                  r'\1Dịch vụ Kính Báo\2', data, count=1)
    path.write_text(data, encoding="utf-8")

# Vietnamese localization: retain every upstream string key and translate the main UI.
base_strings = root / "app/src/main/res/values/strings.xml"
vi_dir = root / "app/src/main/res/values-vi"
vi_dir.mkdir(parents=True, exist_ok=True)
vi_file = vi_dir / "strings.xml"
if not base_strings.is_file():
    raise SystemExit("Upstream strings.xml is missing")
vi_data = base_strings.read_text(encoding="utf-8")
translations = {
    "app_name": "Kính Báo DK",
    "app_subtitle": "Thông báo thông minh",
    "app_description": "Kính Báo mang đến trải nghiệm thông báo nổi thông minh, điều khiển tương tác và hoạt ảnh mượt mà.",
    "accessibility_service_label": "Dịch vụ Kính Báo",
    "made_by": "Giao diện và bản build bởi Duy Khánh",
    "tab_studio": "Trang chủ",
    "tab_position": "Bố cục",
    "tab_settings": "Cài đặt",
    "tab_features": "Tính năng",
    "tab_system": "Hệ thống & Giới thiệu",
    "master_switch_title": "Kính Báo",
    "master_switch_active_desc": "Đang bật",
    "master_switch_ready_desc": "Đang tắt — chạm để bật",
    "master_switch_missing_desc": "Cần cấp quyền",
    "status_active": "Đang hoạt động",
    "status_ready": "Sẵn sàng",
    "status_setup_needed": "Cần thiết lập",
    "status_action_required": "Cần thao tác",
    "btn_grant_required_permissions": "Cấp quyền",
    "enable_smart_island": "Bật Kính Báo",
    "overlay_ready": "Dịch vụ hiển thị nổi đã sẵn sàng",
    "grant_overlay": "Cấp quyền hiển thị trên ứng dụng khác",
    "simulation_lab_title": "Dùng thử",
    "simulation_lab_desc": "Xem trước các chế độ",
    "mode_music_player": "Nhạc",
    "mode_incoming_call": "Cuộc gọi",
    "mode_notification": "Thông báo",
    "mode_battery_charge": "Pin",
    "mode_live_activity": "Trực tiếp",
    "mode_turn_navigation": "Dẫn đường",
    "mode_file_transfer": "Truyền tệp",
    "mode_hotspot_share": "Điểm phát sóng",
    "mode_bluetooth": "Bluetooth",
    "mode_flashlight": "Đèn pin",
    "mode_screen_recording": "Ghi màn hình",
    "mode_timer": "Hẹn giờ",
    "mode_stopwatch": "Bấm giờ",
    "btn_clear_all_test_notifications": "Xóa tất cả",
    "toast_cleared_test_notifications": "Đã xóa thông báo thử nghiệm",
    "quick_test_controls": "Điều khiển thử nhanh",
    "btn_notify": "Thông báo",
    "btn_call": "Gọi",
    "btn_music": "Nhạc",
    "btn_battery": "Pin",
    "btn_clear_test": "Xóa thông báo thử",
    "system_diagnostics_title": "Tình trạng hệ thống",
    "system_diagnostics_desc": "Quyền truy cập và trạng thái",
    "diag_accessibility": "Trợ năng",
    "diag_notifications": "Thông báo",
    "diag_battery_saver": "Tiết kiệm pin",
    "settings_overview_title": "Cài đặt",
    "settings_overview_desc": "Tùy chỉnh hoạt động, màu sắc, cử chỉ và quyền hệ thống",
    "category_behaviors_launcher": "Tính năng",
    "category_appearance_controls": "Giao diện",
    "category_system_core": "Hệ thống",
    "category_about_community": "Giới thiệu",
    "configure_features": "Cấu hình tính năng",
    "sec_permissions": "Quyền truy cập",
    "sec_positions": "Vị trí",
    "sec_support": "Hỗ trợ & Phản hồi",
    "sec_about": "Giới thiệu",
    "card_notifications_privacy_title": "Thông báo & Quyền riêng tư",
    "card_notification_history_title": "Lịch sử thông báo",
    "card_color_studio_title": "Màu sắc & Độ trong suốt",
    "card_gestures_guide_title": "Cử chỉ",
    "card_permissions_setup_title": "Quyền truy cập",
    "card_about_app_title": "Giới thiệu ứng dụng",
    "btn_check_for_updates": "Kiểm tra cập nhật",
    "btn_checking_for_updates": "Đang kiểm tra cập nhật…",
    "changelogs_title": "Lịch sử cập nhật",
    "status_up_to_date": "Ứng dụng đã được cập nhật",
    "status_update_available": "Đã có phiên bản mới %1$s",
    "btn_download_apk": "Tải APK",
    "btn_open": "Mở",
    "btn_grant": "Cấp quyền",
    "btn_cancel": "Hủy",
    "btn_save_color": "Lưu màu",
    "btn_reset_colors": "Đặt lại tất cả màu",
    "btn_reset_position": "Đặt lại vị trí mặc định",
    "presets_title": "Bố cục nhanh",
    "preset_center_hole": "Camera chính giữa",
    "preset_wide_island": "Đảo rộng",
    "preset_left_corner": "Góc trái",
    "preset_right_corner": "Góc phải",
    "preset_compact_pill": "Viên thuốc nhỏ gọn",
    "slider_island_width": "Chiều rộng",
    "slider_island_height": "Chiều cao",
    "slider_horizontal_offset": "Độ lệch ngang",
    "slider_vertical_offset": "Độ lệch dọc",
    "slider_corner_radius": "Độ bo góc",
    "slider_island_opacity": "Độ mờ và trong suốt",
    "color_studio_title": "Tùy chỉnh màu sắc",
    "color_red": "Đỏ",
    "color_green": "Xanh lá",
    "color_blue": "Xanh dương",
    "gestures_guide_title": "Hướng dẫn cử chỉ",
    "gesture_1_tap_tab": "1. Chạm",
    "gesture_2_swipe_up_tab": "2. Vuốt lên",
    "gesture_4_swipe_down_tab": "4. Vuốt xuống",
    "gesture_5_swipe_horizontal_tab": "5. Vuốt ngang",
    "btn_save": "Lưu",
    "btn_done": "Hoàn tất",
    "btn_close": "Đóng",
    "search": "Tìm kiếm",
    "cancel": "Hủy",
    "settings": "Cài đặt",
    "about": "Giới thiệu",
}
for key, value in translations.items():
    pattern = re.compile(r'(<string\s+name="' + re.escape(key) + r'">).*?(</string>)', re.S)
    vi_data, count = pattern.subn(lambda m: m.group(1) + __import__("xml.sax.saxutils", fromlist=["escape"]).escape(value) + m.group(2), vi_data, count=1)
vi_file.write_text(vi_data, encoding="utf-8")

# Keep app identity visible and credit the local build maintainer.
print("Kinh Bao branding and Vietnamese main UI applied; upstream GPL notices retained.")
