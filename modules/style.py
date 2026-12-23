"""All custom styling of the app, in ONE place.

Streamlit's theme (.streamlit/config.toml) sets the colours and fonts.
The CSS below only adds the finishing touches: page headers, KPI cards,
status pills, the receipt and a branded sidebar. Nothing else in the
project contains CSS except the small HTML pieces built in ui.py.
"""

# The paper-style receipt. It is also used by the downloadable .html receipt.
RECEIPT_CSS = """
.ss-receipt{background:#fff;border:1px solid #CBD5E1;border-radius:14px;max-width:470px;margin:6px auto 14px auto;
  padding:26px 28px;color:#0F172A;box-shadow:0 18px 34px -22px rgba(15,23,42,.45);
  font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;}
.ss-r-brand{text-align:center;font-size:1.25rem;font-weight:800;letter-spacing:.14em;}
.ss-r-sub{text-align:center;color:#64748B;font-size:.8rem;letter-spacing:.2em;text-transform:uppercase;margin:2px 0 14px 0;}
.ss-r-meta{border-top:2px dashed #CBD5E1;border-bottom:2px dashed #CBD5E1;padding:10px 0;margin-bottom:10px;font-size:.84rem;}
.ss-r-meta div{display:flex;justify-content:space-between;gap:12px;padding:2px 0;}
.ss-r-meta span{color:#64748B;}
.ss-receipt table{width:100%;border-collapse:collapse;font-size:.84rem;}
.ss-receipt th{text-align:left;color:#64748B;font-weight:600;padding:4px 0;border-bottom:1px solid #E2E8F0;}
.ss-receipt td{padding:5px 0;vertical-align:top;}
.ss-receipt .r{text-align:right;white-space:nowrap;padding-left:8px;}
.ss-r-totals{border-top:2px dashed #CBD5E1;margin-top:10px;padding-top:10px;font-size:.88rem;}
.ss-r-totals div{display:flex;justify-content:space-between;padding:2px 0;}
.ss-r-grand{font-size:1.15rem;font-weight:800;border-top:1px solid #0F172A;margin-top:6px;padding-top:8px !important;}
.ss-r-thanks{text-align:center;color:#64748B;font-size:.8rem;margin-top:16px;}
"""

BASE_CSS = """
/* ---------- page frame ---------- */
[data-testid="stMainBlockContainer"]{max-width:1280px;padding-top:2.4rem;padding-bottom:3rem;}
[data-testid="stHeader"]{background:transparent;}
h2,h3{letter-spacing:-0.01em;}

/* ---------- page header banner ---------- */
.ss-hero{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;
  background:linear-gradient(115deg,#4338CA 0%,#4F46E5 45%,#7C3AED 100%);color:#fff;
  border-radius:18px;padding:22px 28px;margin:0 0 18px 0;box-shadow:0 16px 30px -18px rgba(79,70,229,.8);}
.ss-hero-title{font-size:1.7rem;font-weight:750;line-height:1.2;}
.ss-hero-sub{opacity:.88;font-size:.95rem;margin-top:4px;}
.ss-hero-chip{background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.32);border-radius:999px;
  padding:6px 14px;font-size:.82rem;white-space:nowrap;}

/* ---------- KPI cards ---------- */
.ss-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(225px,1fr));gap:14px;margin:0 0 14px 0;}
.ss-kpi{background:#fff;border:1px solid #E2E8F0;border-radius:16px;padding:16px 18px;
  box-shadow:0 1px 2px rgba(15,23,42,.05);}
.ss-kpi-top{display:flex;align-items:center;justify-content:space-between;gap:8px;}
.ss-kpi-label{font-size:.72rem;text-transform:uppercase;letter-spacing:.07em;color:#64748B;font-weight:700;}
.ss-kpi-icon{width:38px;height:38px;border-radius:11px;display:flex;align-items:center;justify-content:center;
  font-size:1.15rem;flex:none;}
.ss-kpi-value{font-size:1.65rem;font-weight:750;color:#0F172A;line-height:1.25;margin-top:8px;white-space:nowrap;}
.ss-kpi-hint{font-size:.78rem;color:#94A3B8;margin-top:2px;}
.ss-kpi-icon.blue{background:#E0E7FF;} .ss-kpi-icon.green{background:#D1FAE5;}
.ss-kpi-icon.amber{background:#FEF3C7;} .ss-kpi-icon.red{background:#FEE2E2;}
.ss-kpi-icon.violet{background:#EDE9FE;} .ss-kpi-icon.gray{background:#E2E8F0;}

/* ---------- small screens (phones): two KPI cards per row ---------- */
@media (max-width:640px){
  .ss-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;}
  .ss-kpi{padding:12px 12px;}
  .ss-kpi-value{font-size:1.2rem;}
  .ss-kpi-icon{width:30px;height:30px;font-size:.95rem;}
  .ss-kpi-label{font-size:.64rem;letter-spacing:.04em;}
  .ss-hero{padding:16px 18px;}
  .ss-hero-title{font-size:1.35rem;}
}

/* ---------- section titles ---------- */
.ss-section{display:flex;align-items:baseline;gap:10px;margin:14px 0 0 0;}
.ss-section-title{font-size:1.12rem;font-weight:750;color:#0F172A;}
.ss-section-sub{font-size:.85rem;color:#64748B;}

/* ---------- pills ---------- */
.ss-pill{display:inline-block;padding:3px 11px;border-radius:999px;font-size:.74rem;font-weight:700;white-space:nowrap;}
.ss-pill.green{background:#D1FAE5;color:#065F46;} .ss-pill.amber{background:#FEF3C7;color:#92400E;}
.ss-pill.red{background:#FEE2E2;color:#991B1B;} .ss-pill.blue{background:#E0E7FF;color:#3730A3;}
.ss-pill.gray{background:#E2E8F0;color:#334155;}

/* ---------- list card (needs attention) ---------- */
.ss-card{background:#fff;border:1px solid #E2E8F0;border-radius:16px;padding:4px 18px;box-shadow:0 1px 2px rgba(15,23,42,.05);}
.ss-row{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:12px 0;border-bottom:1px solid #F1F5F9;}
.ss-row:last-child{border-bottom:none;}
.ss-row-main{flex:1;min-width:0;}
.ss-row-title{font-weight:650;color:#0F172A;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.ss-row-sub{font-size:.78rem;color:#64748B;}
.ss-row-meter{width:34%;min-width:90px;}
.ss-row > .ss-pill{min-width:98px;text-align:center;}
.ss-bar{height:8px;background:#E2E8F0;border-radius:999px;overflow:hidden;margin-bottom:3px;}
.ss-bar span{display:block;height:100%;border-radius:999px;}
.ss-bar span.green{background:#10B981;} .ss-bar span.amber{background:#F59E0B;} .ss-bar span.red{background:#EF4444;}

/* ---------- empty state ---------- */
.ss-empty{background:#fff;border:1.5px dashed #CBD5E1;border-radius:16px;padding:30px 20px;text-align:center;}
.ss-empty-icon{font-size:2rem;}
.ss-empty-title{font-weight:700;color:#0F172A;margin-top:4px;}
.ss-empty-text{color:#64748B;font-size:.9rem;margin-top:2px;}

/* ---------- bill summary (Sales page) ---------- */
.ss-bill{background:#fff;border:1px solid #E2E8F0;border-radius:16px;padding:14px 20px;margin:8px 0 12px 0;
  box-shadow:0 1px 2px rgba(15,23,42,.05);}
.ss-bill-row{display:flex;justify-content:space-between;padding:5px 0;color:#475569;}
.ss-bill-total{display:flex;justify-content:space-between;align-items:baseline;border-top:1px solid #E2E8F0;
  margin-top:6px;padding-top:10px;font-weight:800;font-size:1.5rem;color:#0F172A;}
.ss-bill-note{margin-top:8px;font-size:.8rem;color:#64748B;}

/* ---------- Streamlit widgets ---------- */
[data-testid="stForm"]{background:#fff;border:1px solid #E2E8F0;border-radius:16px;padding:1.2rem 1.4rem;}
[data-testid="stDataFrame"]{border-radius:14px;overflow:hidden;border:1px solid #E2E8F0;}
button[data-baseweb="tab"]{font-weight:650;}
[data-testid^="stBaseButton"]{border-radius:10px;font-weight:600;}

/* ---------- sidebar ---------- */
[data-testid="stSidebarNavLink"]{border-radius:10px;margin:2px 0;}
.ss-side-title{font-size:.7rem;letter-spacing:.12em;text-transform:uppercase;color:#64748B;font-weight:700;margin:6px 0 8px 2px;}
.ss-side-pill{display:flex;align-items:center;gap:8px;border-radius:10px;padding:8px 12px;margin-bottom:8px;
  font-size:.86rem;font-weight:600;}
.ss-side-pill.red{background:rgba(239,68,68,.16);color:#FCA5A5;}
.ss-side-pill.amber{background:rgba(245,158,11,.16);color:#FCD34D;}
.ss-side-pill.green{background:rgba(16,185,129,.16);color:#6EE7B7;}
.ss-side-tag{font-size:.78rem;color:#94A3B8;margin:2px 0 14px 2px;}
"""


def build_css(app_name, show_text_brand):
    """Return all CSS as one text.

    The sidebar shows the app name as text only when there is no logo.
    """
    brand = ""
    if show_text_brand:
        brand = (
            '[data-testid="stSidebarHeader"]::before{content:"📦  ' + app_name + '";'
            "color:#FFFFFF;font-weight:800;font-size:1.2rem;letter-spacing:.01em;padding-left:6px;}\n"
        )
    return BASE_CSS + RECEIPT_CSS + brand
