"""
lead_form.py — the per-page lead form block + page-specific WhatsApp links.

Used by scripts/apply_lead_forms.py (existing pages) and scripts/generate.py (new pages).
Every licensing page gets:
  * a short enquiry form above the FAQ (formsubmit.co -> mardo@consulting24.co, same endpoint
    as /contact/), with the page and jurisdiction carried in hidden fields and in the e-mail subject
    so every lead is attributable to the page it came from;
  * a "Book a 20-minute call" button (WhatsApp with a page-specific message until BOOKING_URL is set);
  * WhatsApp links whose prefilled text names the page, for the same attribution.
"""
import re
import urllib.parse

PHONE = "37258155779"
FORM_ACTION = "https://formsubmit.co/mardo@consulting24.co"
BASE = "https://www.consulting24.co"
# Set to a Calendly / cal.com URL once one exists; until then the button opens WhatsApp.
BOOKING_URL = ""

MARK_START = "<!-- LEAD_FORM_START -->"
MARK_END = "<!-- LEAD_FORM_END -->"

_PROPER = {
    "bvi": "BVI", "usa": "USA", "uae": "UAE", "uk": "UK", "svg": "SVG",
    "el-salvador": "El Salvador", "isle-of-man": "Isle of Man", "hong-kong": "Hong Kong",
    "czech-republic": "Czech Republic", "saint-lucia": "Saint Lucia", "south-africa": "South Africa",
    "south-korea": "South Korea", "costa-rica": "Costa Rica", "cayman-islands": "Cayman Islands",
    "abu-dhabi": "Abu Dhabi", "marshall-islands": "Marshall Islands", "new-zealand": "New Zealand",
    "saint-vincent": "Saint Vincent", "st-vincent": "St Vincent", "sri-lanka": "Sri Lanka",
    "bosnia-and-herzegovina": "Bosnia and Herzegovina", "united-kingdom": "United Kingdom",
    "united-states": "United States", "puerto-rico": "Puerto Rico", "san-marino": "San Marino",
    "north-macedonia": "North Macedonia", "trinidad-and-tobago": "Trinidad and Tobago",
}
_ACTIVITY = {
    "exchange": "crypto exchange", "broker": "crypto broker", "wallet-custody": "crypto wallet / custody",
    "otc-desk": "crypto OTC desk", "fund": "crypto fund", "nft-marketplace": "NFT marketplace",
    "payment-institution": "crypto payment institution", "token-issuance": "token issuance",
    "stablecoin": "stablecoin", "staking": "crypto staking", "gambling": "crypto gambling",
}
_GENERIC = {
    "vasp-license": "a VASP license", "casp-license": "a CASP license", "mica-license": "a MiCA license",
    "msb-license": "an MSB license", "vara-license": "a VARA license", "dasp-license": "a DASP license",
    "cryptocurrency-license": "a cryptocurrency license", "crypto-license": "a crypto license",
    "cheapest-crypto-license": "the cheapest crypto license", "ready-made-crypto-license": "a ready-made crypto license",
    "fastest-crypto-license": "the fastest crypto license", "offshore-crypto-license": "an offshore crypto license",
    "stablecoin-license": "a stablecoin license", "crypto-exchange-license": "a crypto exchange license",
    "best-country-for-crypto-license": "the best country for a crypto license",
}


def country_name(key: str) -> str:
    if key in _PROPER:
        return _PROPER[key]
    small = {"and", "of", "the"}
    return " ".join(w if w in small else w.capitalize() for w in key.split("-"))


def page_label(slug: str):
    """Returns (country or None, label used in copy), e.g. ('Jersey', 'a crypto exchange license in Jersey')."""
    slug = slug.strip("/")
    if slug in _GENERIC:
        return None, _GENERIC[slug]
    m = re.match(r"^crypto-([a-z-]+?)-license-([a-z-]+)$", slug)
    if m and m.group(1) in _ACTIVITY:
        c = country_name(m.group(2))
        return c, f"a {_ACTIVITY[m.group(1)]} license in {c}"
    for pre, tmpl in (("cost-crypto-license-", "crypto license cost in {c}"),
                      ("best-country-crypto-license-", "a crypto license in {c}"),
                      ("offshore-crypto-license-", "an offshore crypto license in {c}"),
                      ("crypto-license-", "a crypto license in {c}")):
        if slug.startswith(pre):
            c = country_name(slug[len(pre):])
            return c, tmpl.format(c=c)
    m = re.match(r"^([a-z-]+)-vs-([a-z-]+?)(?:-crypto-license)?$", slug)
    if m:
        a, b = country_name(m.group(1)), country_name(m.group(2))
        return None, f"{a} vs {b} for a crypto license"
    if slug.endswith("-crypto-license"):
        c = country_name(slug[: -len("-crypto-license")])
        return c, f"a crypto license in {c}"
    words = slug.replace("-", " ")
    return None, words


def wa_href(slug: str, text=None) -> str:
    _, label = page_label(slug)
    msg = text or f"Hi, I'd like to ask about {label} (consulting24.co/{slug.strip('/')}/)."
    return f"https://wa.me/{PHONE}?text={urllib.parse.quote(msg, safe='')}"


def booking_href(slug: str) -> str:
    if BOOKING_URL:
        return BOOKING_URL
    _, label = page_label(slug)
    return wa_href(slug, f"Hi, I'd like to book a 20-minute call about {label} (consulting24.co/{slug.strip('/')}/).")


def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


def lead_form_html(slug: str) -> str:
    slug = slug.strip("/")
    country, label = page_label(slug)
    heading = f"Get a quote for {country}" if country else "Get a quote"
    subject = f"Enquiry: {label} - consulting24.co/{slug}/"
    nxt = f"{BASE}/{slug}/?sent=1"
    return (
        f'{MARK_START}<section class="lead-form" id="enquire"><div class="lead-form-grid">'
        f'<div class="lead-form-intro"><h2>{_esc(heading)}</h2>'
        f'<p>Tell us your model for {_esc(label)}. We reply within 24 hours with the route we recommend, the price and the timeline.</p>'
        f'<a href="{booking_href(slug)}" class="btn btn-primary lead-form-book">&#128197; Book a 20-minute call</a>'
        f'<p class="lead-form-note">Or message us on <a href="{wa_href(slug)}">WhatsApp</a> &middot; '
        f'<a href="mailto:mardo@consulting24.co">mardo@consulting24.co</a></p></div>'
        f'<form action="{FORM_ACTION}" method="POST" class="lead-form-form">'
        f'<input type="hidden" name="_subject" value="{_esc(subject)}">'
        f'<input type="hidden" name="_template" value="table">'
        f'<input type="hidden" name="_next" value="{nxt}">'
        f'<input type="hidden" name="page" value="/{slug}/">'
        f'<input type="hidden" name="jurisdiction" value="{_esc(country or label)}">'
        f'<input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off">'
        f'<div class="field"><label for="lf-name">Full name *</label><input id="lf-name" name="name" required autocomplete="name"></div>'
        f'<div class="field"><label for="lf-email">Email *</label><input id="lf-email" name="email" type="email" required autocomplete="email"></div>'
        f'<div class="field"><label for="lf-wa">WhatsApp number (optional)</label><input id="lf-wa" name="whatsapp" type="tel" autocomplete="tel" placeholder="+1 ..."></div>'
        f'<div class="field"><label for="lf-activity">What do you need?</label><select id="lf-activity" name="activity">'
        f'<option value="" selected>Choose one</option>'
        f'<optgroup label="Crypto licensing"><option>Crypto exchange (CEX or DEX)</option><option>OTC desk</option><option>Crypto wallet / custodian</option><option>Crypto fund</option><option>Payment / EMI</option><option>Token issuance</option><option>Stablecoin issuer</option><option>NFT marketplace</option><option>Ready-made licensed company</option></optgroup>'
        f'<optgroup label="Company registration"><option value="Panama company setup">Panama company setup</option><option value="Estonia company registration (OÜ)">Estonia company registration (O&Uuml;)</option><option value="BVI company registration">BVI company registration</option></optgroup>'
        f'<option>Other / not sure</option></select></div>'
        f'<div class="field"><label for="lf-when">When do you want to launch?</label><select id="lf-when" name="timeline">'
        f'<option>As soon as possible</option><option>Within 1-3 months</option><option>Later this year</option><option>Just researching</option></select></div>'
        f'<div class="field"><label for="lf-msg">Your project (optional)</label><textarea id="lf-msg" name="message" rows="3" placeholder="e.g. Pre-launch exchange, targeting LatAm, need fast setup"></textarea></div>'
        f'<button type="submit" class="btn btn-primary" style="width:100%">Send enquiry</button>'
        f'<p class="lead-form-note">We reply within 24 hours. General guidance, not legal advice.</p>'
        f'</form></div></section>{MARK_END}'
    )


_WA_RE = re.compile(r"https://wa\.me/" + PHONE + r"\?text=[^\"'\s<>]*")


def rewrite_wa_links(html: str, slug: str) -> str:
    """Point every WhatsApp link on the page at a message that names the page (lead attribution)."""
    generic = wa_href(slug)
    book = booking_href(slug)
    def _sub(m):
        # keep the booking button's own message
        return book if "book%20a%2020-minute" in m.group(0) else generic
    return _WA_RE.sub(_sub, html)
