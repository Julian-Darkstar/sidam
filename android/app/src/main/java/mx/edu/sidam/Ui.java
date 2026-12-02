package mx.edu.sidam;

import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.widget.*;
import com.google.android.material.button.MaterialButton;
import com.google.android.material.card.MaterialCardView;

/** Identidad visual SIDAM: fondo oscuro, amarillo crash-test del logo y rojo solo para emergencia. */
final class Ui {
    static final int BG = 0xFF0E0F12, SURFACE = 0xFF191B20, SURFACE2 = 0xFF262931, TEXT = 0xFFF4F4F5,
        MUTED = 0xFF9CA0AA, ACCENT = 0xFFFEE404, DANGER = 0xFFE53935, OK = 0xFF3DDC84;
    private final Context c;
    Ui(Context c) { this.c = c; }
    int dp(float n) { return Math.round(n * c.getResources().getDisplayMetrics().density); }

    LinearLayout column() { LinearLayout l = new LinearLayout(c); l.setOrientation(LinearLayout.VERTICAL); return l; }
    LinearLayout row() { LinearLayout l = new LinearLayout(c); l.setOrientation(LinearLayout.HORIZONTAL); return l; }

    TextView label(LinearLayout parent, String text, float size, int color, boolean bold) {
        TextView v = new TextView(c); v.setText(text); v.setTextSize(size); v.setTextColor(color);
        if (bold) v.setTypeface(Typeface.DEFAULT_BOLD);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2); lp.bottomMargin = dp(6);
        parent.addView(v, lp); return v;
    }
    MaterialButton button(LinearLayout parent, String text, int bg, int fg, Runnable r) {
        MaterialButton b = new MaterialButton(c); b.setText(text); b.setAllCaps(false); b.setTextSize(16);
        b.setMinHeight(dp(52)); b.setCornerRadius(dp(14)); b.setTextColor(fg);
        b.setBackgroundTintList(new ColorStateList(new int[][]{{-android.R.attr.state_enabled}, {}}, new int[]{SURFACE2, bg}));
        if (bg == SURFACE2) b.setTextColor(new ColorStateList(new int[][]{{-android.R.attr.state_enabled}, {}}, new int[]{0xFF5C606A, fg}));
        b.setOnClickListener(v -> r.run());
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2); lp.topMargin = dp(4); lp.bottomMargin = dp(4);
        parent.addView(b, lp); return b;
    }
    /** Tarjeta redondeada; devuelve el contenedor interno. */
    LinearLayout card(LinearLayout parent) {
        MaterialCardView card = new MaterialCardView(c);
        card.setCardBackgroundColor(SURFACE); card.setRadius(dp(20)); card.setStrokeWidth(0); card.setCardElevation(0);
        LinearLayout inner = column(); inner.setPadding(dp(18), dp(16), dp(18), dp(16)); card.addView(inner);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2); lp.bottomMargin = dp(12);
        parent.addView(card, lp); return inner;
    }
    static GradientDrawable dot(int color, int size) {
        GradientDrawable d = new GradientDrawable(); d.setShape(GradientDrawable.OVAL); d.setColor(color); d.setSize(size, size); return d;
    }
}
