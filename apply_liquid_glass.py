from pathlib import Path
import sys
root = Path(sys.argv[1])
base = root / "app/src/main/java/com/example/kinhbao"

glass = r"""package com.example.kinhbao;
import android.content.Context;
import android.graphics.*;
import android.graphics.drawable.Drawable;

/** Shared layered liquid-glass surface for the complete app UI. */
final class LiquidGlassDrawable extends Drawable {
    private final Paint fill=new Paint(3), shine=new Paint(3), glow=new Paint(3), rim=new Paint(3), sweep=new Paint(3);
    private final RectF rect=new RectF();
    private final Matrix matrix=new Matrix();
    private final float radius;
    private final boolean dark;
    private LinearGradient sweepShader;
    private float progress=-1f;
    LiquidGlassDrawable(Context c, boolean elevated) {
        int style=Ui.style(c);
        dark=style==2 || (style==3 && !Ui.darkText(c));
        int base=style==3?Ui.customColor(c):(style==2?0xFF171B27:(style==1?0xFFEAF0FA:0xFFF8FAFF));
        radius=Ui.dp(c,Ui.prefs(c).getInt("radius",26));
        float strength=Ui.prefs(c).getInt("glass_strength",82)/100f;
        int alpha=Math.round((elevated?.64f:.46f)*strength*255f);
        if(style==1) alpha=Math.min(235,alpha+30);
        fill.setColor(Color.argb(alpha,Color.red(base),Color.green(base),Color.blue(base)));
        shine.setShader(new LinearGradient(0,0,0,Ui.dp(c,elevated?130:100),
            new int[]{dark?0x35FFFFFF:0xBFFFFFFF,0x18FFFFFF,0x00FFFFFF},null,Shader.TileMode.CLAMP));
        glow.setShader(new RadialGradient(0,0,Ui.dp(c,170),dark?0x38A9CFFF:0x66FFFFFF,0x00FFFFFF,Shader.TileMode.CLAMP));
        rim.setStyle(Paint.Style.STROKE); rim.setStrokeWidth(Ui.dp(c,1.15f));
        rim.setShader(new LinearGradient(0,0,Ui.dp(c,320),Ui.dp(c,180),
            dark?new int[]{0xA0FFFFFF,0x22FFFFFF,0x58B9DFFF,0x90FFFFFF}
                :new int[]{0xF5FFFFFF,0x58FFFFFF,0x30A9BFFF,0xD0FFFFFF},null,Shader.TileMode.CLAMP));
        sweepShader=new LinearGradient(0,0,Ui.dp(c,110),Ui.dp(c,48),
            new int[]{0x00FFFFFF,dark?0x50FFFFFF:0xBFFFFFFF,0x00FFFFFF},null,Shader.TileMode.CLAMP);
        sweep.setShader(sweepShader);
    }
    void setSweep(float p){progress=p;invalidateSelf();}
    @Override protected void onBoundsChange(Rect b){rect.set(b);glow.setShader(new RadialGradient(rect.left+rect.width()*.18f,rect.top+rect.height()*.08f,Math.max(rect.width(),rect.height())*.8f,dark?0x2A9BCFFF:0x55FFFFFF,0x00FFFFFF,Shader.TileMode.CLAMP));}
    @Override public void draw(Canvas c){
        c.drawRoundRect(rect,radius,radius,fill);
        c.drawRoundRect(rect,radius,radius,shine);
        c.drawRoundRect(rect,radius,radius,glow);
        if(progress>=0){matrix.setTranslate(-rect.width()*.65f+rect.width()*1.7f*progress,0);sweepShader.setLocalMatrix(matrix);c.drawRoundRect(rect,radius,radius,sweep);}
        c.drawRoundRect(rect,radius,radius,rim);
    }
    @Override public void setAlpha(int a){fill.setAlpha(a);invalidateSelf();}
    @Override public void setColorFilter(ColorFilter f){fill.setColorFilter(f);invalidateSelf();}
    @Override public int getOpacity(){return PixelFormat.TRANSLUCENT;}
}
"""
(base / "LiquidGlassDrawable.java").write_text(glass, encoding="utf-8")

p=base/"Ui.java"; s=p.read_text(encoding="utf-8")
start=s.index("    static boolean darkText(Context c) {")
end=s.index("    static int textColor(Context c) {", start)
s=s[:start]+"""    static boolean darkText(Context c) {
        int style=style(c);
        if(style==2) return false;
        if(style==0 || style==1) return true;
        int color=customColor(c);
        double lum=(0.299*android.graphics.Color.red(color)+0.587*android.graphics.Color.green(color)+0.114*android.graphics.Color.blue(color))/255.0;
        return lum>0.58;
    }
    static int solidBannerColor(Context c) {
        int style=style(c);
        int color=style==2?0xFF20232B:(style==3?customColor(c):(style==1?0xFFEDF1F7:0xFFF8F9FF));
        int alpha=Math.max(0,Math.min(100,prefs(c).getInt("opacity",78)));
        return android.graphics.Color.argb(Math.round(255f*alpha/100f),android.graphics.Color.red(color),android.graphics.Color.green(color),android.graphics.Color.blue(color));
    }
    static int textPrimary(Context c){return darkText(c)?0xFF172033:0xFFF5F7FC;}
    static int textSecondary(Context c){return darkText(c)?0xFF647086:0xFFCBD3E2;}
    static int accent(Context c){return style(c)==3?(darkText(c)?0xFF345F9D:0xFF8BCBFF):0xFF568DFF;}
    static android.graphics.drawable.Drawable surface(Context c,boolean elevated){return new LiquidGlassDrawable(c,elevated);}
    static android.graphics.drawable.Drawable backdrop(Context c){
        int s=style(c),a=(s==2||(s==3&&!darkText(c)))?0xFF101522:0xFFF0F4FB;
        int b=(s==2||(s==3&&!darkText(c)))?0xFF222B3B:0xFFE5ECF8;
        return new GradientDrawable(GradientDrawable.Orientation.TL_BR,new int[]{a,b,s==2?0xFF172536:(s==3?customColor(c):0xFFDCE8F8)});
    }

"""+s[end:]
p.write_text(s,encoding="utf-8")

p=base/"MainActivity.java"; s=p.read_text(encoding="utf-8")
s=s.replace("    private FrameLayout content;","    private FrameLayout content;\n    private LinearLayout screenRoot;\n    private LinearLayout bottomBar;")
s=s.replace("""        getWindow().setStatusBarColor(0xFFF2F3F7);
        getWindow().setNavigationBarColor(0xFFFFFFFF);
        getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);

        LinearLayout screen = new LinearLayout(this);
        screen.setOrientation(LinearLayout.VERTICAL);
        screen.setBackgroundColor(0xFFF2F3F7);""","""        applySystemTheme();
        LinearLayout screen = new LinearLayout(this);
        screenRoot=screen;
        screen.setOrientation(LinearLayout.VERTICAL);
        screen.setBackground(Ui.backdrop(this));""")
s=s.replace("""        LinearLayout bar = new LinearLayout(this);
        bar.setPadding(dp(10), dp(8), dp(10), dp(8));
        bar.setBackgroundColor(0xFFFFFFFF);""","""        LinearLayout bar = new LinearLayout(this);
        bottomBar=bar;
        bar.setPadding(dp(10), dp(8), dp(10), dp(8));
        bar.setBackground(Ui.surface(this,true));""")
s=s.replace("Ui.text(this, TABS[i], 13, GREY, true)","Ui.text(this, TABS[i], 13, Ui.textSecondary(this), true)")
s=s.replace("""            tabViews[i].setTextColor(i == index ? BLUE : GREY);
            tabViews[i].setBackground(i == index ? Ui.round(this, 0x1A2B8CFF, 22) : null);""","""            tabViews[i].setTextColor(i == index ? Ui.accent(this) : Ui.textSecondary(this));
            tabViews[i].setBackground(i == index ? Ui.round(this, 0x263F83D9, 22) : null);
            if(Ui.prefs(this).getBoolean("motion_enabled",true))
                tabViews[i].animate().scaleX(i==index?1.04f:1f).scaleY(i==index?1.04f:1f).setDuration(190).start();""")
s=s.replace("        }\n        LinearLayout page = new LinearLayout(this);","        }\n        applySystemTheme();\n        LinearLayout page = new LinearLayout(this);",1)
s=s.replace("        page.setPadding(dp(20), dp(24), dp(20), dp(28));","        page.setPadding(dp(20), dp(24), dp(20), dp(28));\n        page.setBackgroundColor(android.graphics.Color.TRANSPARENT);")
s=s.replace("if (animate) {","if (animate && Ui.prefs(this).getBoolean(\"motion_enabled\",true)) {")
s=s.replace(".setDuration(240).start();",".setDuration(420).setInterpolator(new android.view.animation.DecelerateInterpolator(1.7f)).start();")
s=s.replace("DARK","Ui.textPrimary(this)").replace("GREY","Ui.textSecondary(this)").replace("BLUE","Ui.accent(this)")
s=s.replace("private static final int Ui.textPrimary(this) = 0xFF14151A;","private static final int DARK = 0xFF14151A;")
s=s.replace("private static final int Ui.textSecondary(this) = 0xFF6B6F7A;","private static final int GREY = 0xFF6B6F7A;")
s=s.replace("private static final int Ui.accent(this) = 0xFF2B8CFF;","private static final int BLUE = 0xFF2B8CFF;")
s=s.replace("""        box.setBackground(Ui.round(this, 0xFFFFFFFF, 28));
        add(page, box, 16);
        return box;""","""        box.setBackground(Ui.prefs(this).getBoolean("liquid_glass",true)?Ui.surface(this,true):Ui.round(this,Ui.darkText(this)?0xDFFFFFFF:0xD8202633,26));
        box.setElevation(dp(3));
        if(Ui.prefs(this).getBoolean("motion_enabled",true)){
            box.setAlpha(0f);box.setTranslationY(dp(16));add(page,box,16);
            box.animate().alpha(1f).translationY(0f).setStartDelay(Math.min(220,page.getChildCount()*35L)).setDuration(430).setInterpolator(new android.view.animation.DecelerateInterpolator(1.6f)).start();
            animateGlassSweep(box);
        } else add(page,box,16);
        return box;""")
s=s.replace("        s.setTextColor(DARK);","        s.setTextColor(Ui.textPrimary(this));")
s=s.replace("""        s.setOnCheckedChangeListener(
                (v, on) -> Ui.prefs(this).edit().putBoolean(key, on).apply());""","""        s.setOnCheckedChangeListener((v,on)->{
            Ui.prefs(this).edit().putBoolean(key,on).apply();
            if("liquid_glass".equals(key)||"motion_enabled".equals(key))select(tab,false);
        });""")
s=s.replace("""        b.setBackground(Ui.round(this, Ui.accent(this), 28));""","""        GradientDrawable buttonBg=new GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT,new int[]{Ui.accent(this),blend(Ui.accent(this),0xFFB4D8FF,.42f)});
        buttonBg.setCornerRadius(dp(28));b.setBackground(buttonBg);b.setElevation(dp(2));""")
s=s.replace("""        page.addView(Ui.text(this, "Giao diện", 26, Ui.textPrimary(this), true));
        add(page, buildStage(), 16);""","""        page.addView(Ui.text(this, "Giao diện Liquid Glass", 26, Ui.textPrimary(this), true));
        add(page,Ui.text(this,"Kính nhiều lớp · viền phản quang · chuyển động mượt trên toàn ứng dụng",13,Ui.textSecondary(this),false),4);
        add(page, buildStage(), 16);
        LinearLayout motion=card(page);
        add(motion,Ui.text(this,"Liquid Glass & Motion",17,Ui.textPrimary(this),true),2);
        motion.addView(toggle("Bật hiệu ứng Liquid Glass toàn app","liquid_glass",true));
        motion.addView(toggle("Hoạt ảnh chuyển động mượt","motion_enabled",true));
        slider(motion,"Cường độ hiệu ứng kính","glass_strength",35,100,82,"%");""")
s=s.replace("t.setBackground(Ui.round(this, on ? Ui.accent(this) : 0xFFF0F1F5, 20));","t.setBackground(Ui.round(this,on?Ui.accent(this):(Ui.darkText(this)?0xDFFFFFFF:0x33202C42),20));")
s=s.replace("option.setBackground(Ui.round(this, Ui.prefs(this).getInt(\"banner_layout\", 0) == i ? 0xFFDCE9FF : 0xFFF0F2F6, 18));","option.setBackground(Ui.round(this,Ui.prefs(this).getInt(\"banner_layout\",0)==i?Ui.accent(this):(Ui.darkText(this)?0xDFFFFFFF:0x33202C42),18));")
s=s.replace("option.setBackground(Ui.round(this, current.equals(value) ? 0xFFDCE9FF : 0xFFF0F2F6, 18));","option.setBackground(Ui.round(this,current.equals(value)?Ui.accent(this):(Ui.darkText(this)?0xDFFFFFFF:0x33202C42),18));")
s=s.replace("        GradientDrawable sky = new GradientDrawable(GradientDrawable.Orientation.TL_BR,\n                new int[]{0xFF6A4FB3, 0xFF1F2A55, 0xFF4F98A8});","        int tint=Ui.style(this)==3?Ui.customColor(this):(Ui.style(this)==2?0xFF25344D:0xFF739BCB);\n        GradientDrawable sky=new GradientDrawable(GradientDrawable.Orientation.TL_BR,new int[]{blend(tint,0xFFB5CFFF,.38f),tint,blend(tint,0xFF14243A,.42f)});")
s=s.replace("""    private boolean listening() {""","""    private void applySystemTheme(){
        boolean dark=!Ui.darkText(this);
        if(screenRoot!=null)screenRoot.setBackground(Ui.backdrop(this));
        if(bottomBar!=null)bottomBar.setBackground(Ui.prefs(this).getBoolean("liquid_glass",true)?Ui.surface(this,true):Ui.round(this,Ui.darkText(this)?0xDFFFFFFF:0xD8202633,24));
        getWindow().setStatusBarColor(dark?0xFF101522:0xFFEAF0F8);
        getWindow().setNavigationBarColor(dark?0xFF151D2B:0xFFEAF0F8);
        getWindow().getDecorView().setSystemUiVisibility(dark?0:View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR|View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);
    }
    private int blend(int a,int b,float r){
        return android.graphics.Color.rgb(Math.round(android.graphics.Color.red(a)*(1-r)+android.graphics.Color.red(b)*r),
            Math.round(android.graphics.Color.green(a)*(1-r)+android.graphics.Color.green(b)*r),
            Math.round(android.graphics.Color.blue(a)*(1-r)+android.graphics.Color.blue(b)*r));
    }
    private void animateGlassSweep(View v){
        if(!Ui.prefs(this).getBoolean("liquid_glass",true)||!Ui.prefs(this).getBoolean("motion_enabled",true)||!(v.getBackground() instanceof LiquidGlassDrawable))return;
        LiquidGlassDrawable d=(LiquidGlassDrawable)v.getBackground();
        android.animation.ValueAnimator a=android.animation.ValueAnimator.ofFloat(0,1);a.setDuration(1350);a.setStartDelay(180);
        a.addUpdateListener(x->d.setSweep((Float)x.getAnimatedValue()));
        a.addListener(new android.animation.AnimatorListenerAdapter(){@Override public void onAnimationEnd(android.animation.Animator x){d.setSweep(-1);}});
        a.start();
    }

    private boolean listening() {""")
p.write_text(s,encoding="utf-8")

p=base/"BannerView.java"; s=p.read_text(encoding="utf-8")
s=s.replace("if (layout == 2) {","if (layout == 2 || !Ui.prefs(c).getBoolean(\"liquid_glass\",true)) {",1)
s=s.replace("""    void appear() {
        presence.set(0);""","""    void appear() {
        if(!Ui.prefs(getContext()).getBoolean("motion_enabled",true)){presence.set(1);if(sweep!=null)sweep.cancel();glass.setSweep(-1);return;}
        presence.set(0);""")
s=s.replace("""    void disappear(Runnable end) {
        removeCallbacks(longPress);
        presence.to(0, end);
    }""","""    void disappear(Runnable end) {
        removeCallbacks(longPress);
        if(!Ui.prefs(getContext()).getBoolean("motion_enabled",true)){presence.set(0);if(end!=null)end.run();return;}
        presence.to(0,end);
    }""")
p.write_text(s,encoding="utf-8")

p=base/"MenuView.java"; s=p.read_text(encoding="utf-8")
s=s.replace("""    void stagger() {
        for (int i = 0; i < items.length; i++) {""","""    void stagger() {
        if(!Ui.prefs(getContext()).getBoolean("motion_enabled",true)){for(View item:items){item.setAlpha(1f);item.setTranslationY(0f);}return;}
        for (int i = 0; i < items.length; i++) {""")
p.write_text(s,encoding="utf-8")
gradle = root / "app/build.gradle"
g = gradle.read_text(encoding="utf-8")
g = g.replace("versionCode 2", "versionCode 3").replace("versionName '1.1'", "versionName '2.1'")
gradle.write_text(g, encoding="utf-8")
print("Liquid Glass app-wide patch applied; version 2.1")
