# Create and registers the "Sequential Cloze v1" Note Type with unified .ctrl + .ibtn layout

import os
import re
import hashlib
try:
    from aqt import mw
except ImportError:
    mw = None

NOTE_TYPE_NAME = "Sequential Cloze v1"

FIELDS = [
    "Front",
    "Back",
    "Explanation",
    "Front Audio",
    "Back Audio",
    "Visible Image",
    "Image",
    "Info"
]

FRONT_HTML = """<div class="anki-card-container">
  <div class="ctrl">
    <div class="audio-ctrl">
      {{#Front Audio}}
      {{Front Audio}}
      {{/Front Audio}}
    </div>

    {{#Image}}
    <button type="button" class="ibtn" id="image-toggle-btn" onclick="toggleCardImage(event)" aria-label="Toggle Image" title="Toggle Image (G)">image</button>
    {{/Image}}

    {{#Info}}
    <button type="button" class="ibtn" id="info-toggle-btn" onclick="toggleInfo(event)" aria-label="Toggle Info" title="Toggle Info (I)">info</button>
    {{/Info}}
  </div>

  <div class="minimal-front">
    {{cloze:Front}}
  </div>

  {{#Visible Image}}
  <div class="img-area">
    {{Visible Image}}
  </div>
  {{/Visible Image}}

  <div id="extra-area"></div>

  {{#Image}}
  <div id="raw-image" class="ms" style="display:none !important;">{{Image}}</div>
  {{/Image}}

  {{#Info}}
  <div id="raw-info" class="ms" style="display:none !important;">{{Info}}</div>
  {{/Info}}

  <div id="raw-front" class="ms" style="display:none !important;">{{Front}}</div>
</div>"""

BACK_HTML = """<div class="anki-card-container">
  <div class="ctrl">
    <div class="audio-ctrl">
      {{#Back Audio}}
      {{Back Audio}}
      {{/Back Audio}}
    </div>

    {{#Image}}
    <button type="button" class="ibtn" id="image-toggle-btn" onclick="toggleCardImage(event)" aria-label="Toggle Image" title="Toggle Image (G)">image</button>
    {{/Image}}

    {{#Info}}
    <button type="button" class="ibtn" id="info-toggle-btn" onclick="toggleInfo(event)" aria-label="Toggle Info" title="Toggle Info (I)">info</button>
    {{/Info}}
  </div>

  <div class="minimal-front">
    {{cloze:Front}}
  </div>

  {{#Visible Image}}
  <div class="img-area">
    {{Visible Image}}
  </div>
  {{/Visible Image}}

  <hr id="answer-splitter">

  {{#Back}}
  <div class="minimal-back">
    {{Back}}
  </div>
  {{/Back}}

  {{#Explanation}}
  <div class="minimal-explanation">
    {{Explanation}}
  </div>
  {{/Explanation}}

  <div id="extra-area"></div>

  {{#Image}}
  <div id="raw-image" class="ms" style="display:none !important;">{{Image}}</div>
  {{/Image}}

  {{#Info}}
  <div id="raw-info" class="ms" style="display:none !important;">{{Info}}</div>
  {{/Info}}

  <div id="raw-front" class="ms" style="display:none !important;">{{Front}}</div>
</div>"""

def _read_css() -> str:
    addon_dir = os.path.dirname(__file__)
    css_path = os.path.join(addon_dir, "styles", "sequential.css")
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            return f.read()
    return "/* Sequential Cloze CSS */"

def _read_js() -> str:
    addon_dir = os.path.dirname(__file__)
    js_path = os.path.join(addon_dir, "js", "cloze.js")
    if os.path.exists(js_path):
        with open(js_path, "r", encoding="utf-8") as f:
            return f.read()
    return "// Sequential Cloze JS"

def _style_block(css: str) -> str:
    return f"<style id=\"sq-cloze-css\">\n{css}\n</style>"

def _script_block(js: str) -> str:
    return f"<script id=\"sq-cloze-js\">\n{js}\n</script>"

def get_front_template() -> str:
    css = _read_css()
    js = _read_js()
    return f"{FRONT_HTML}\n\n{_style_block(css)}\n\n{_script_block(js)}"

def get_back_template() -> str:
    css = _read_css()
    js = _read_js()
    return f"{BACK_HTML}\n\n{_style_block(css)}\n\n{_script_block(js)}"

# --- Non-destructive template upgrades -------------------------------------------------------
# The add-on owns exactly two blocks inside each template: <style id="sq-cloze-css"> and
# <script id="sq-cloze-js">. On an automatic upgrade only those blocks are refreshed; every other
# part of a template (HTML structure, fields, extra markup the user added) is left untouched.
_STYLE_BLOCK_RE = re.compile(r'<style id="sq-cloze-css">.*?</style>', re.DOTALL)
_SCRIPT_BLOCK_RE = re.compile(r'<script id="sq-cloze-js">.*?</script>', re.DOTALL)

# SHA-256 of stylesheets this add-on has shipped. The note type's own "Styling" field is only
# replaced when it still matches one of these (i.e. the user has not edited it).
_SHIPPED_CSS_SHA256 = {
    "0d343e269e67eb27f4005013e73c497bb6f47d64cc1835114c43955c6481f08c",  # 1.0.4
}

def _sha256(text: str) -> str:
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()

def _refresh_managed_blocks(html: str, style_block: str, script_block: str) -> str:
    """Return `html` with only the add-on-managed <style>/<script> blocks replaced.

    Templates that contain neither block are returned unchanged. Callables are used as the
    replacement so backslashes in the CSS/JS are never interpreted as regex escapes."""
    html = html or ""
    html = _STYLE_BLOCK_RE.sub(lambda _m: style_block, html, count=1)
    html = _SCRIPT_BLOCK_RE.sub(lambda _m: script_block, html, count=1)
    return html

# --- Obsolete "Front Sound" / "Back Sound" fallback (repair added in 1.0.6) ---------------------
# Up to 1.0.5 the default templates carried an extra fallback inside the audio bar, e.g.
#     {{^Front Audio}}{{#Front Sound}}{{Front Sound}}{{/Front Sound}}{{/Front Audio}}
# (and the Back equivalent). "Front Sound" / "Back Sound" are not in FIELDS, and Anki refuses to save a
# note type whose template refers to a field it does not have, so such a block is only a problem when
# the note type has no field of that name. The repair removes a block ONLY in that case. Consequences:
#   * a block that is fed by a real "Front Sound" / "Back Sound" field is never touched, so legacy audio
#     stored in such a field keeps playing and no field or field content is ever removed;
#   * nothing that holds data can be affected (a field that does not exist holds none);
#   * it is independent of sq_version / NOTE_TYPE_VERSION and stateless: once a block is gone there is
#     nothing left to match, so running it again changes nothing.
# Only the exact block (the five tags, whitespace-tolerant, nothing else inside) is removed; all
# surrounding HTML and every other template edit is left exactly as it was.
_OBSOLETE_SOUND_FALLBACKS = (
    ("Front Audio", "Front Sound"),
    ("Back Audio", "Back Sound"),
)

def _field_key(name) -> str:
    return (name or "").strip().casefold()

def _obsolete_sound_block_re(audio_field: str, sound_field: str):
    a = re.escape(audio_field)
    s = re.escape(sound_field)
    return re.compile(
        r"[ \t]*\{\{\^" + a + r"\}\}\s*"
        r"\{\{#" + s + r"\}\}\s*"
        r"\{\{" + s + r"\}\}\s*"
        r"\{\{/" + s + r"\}\}\s*"
        r"\{\{/" + a + r"\}\}"
        r"[ \t]*(?:\r?\n)?"
    )

_OBSOLETE_SOUND_BLOCKS = tuple(
    (_obsolete_sound_block_re(_audio, _sound), _sound) for _audio, _sound in _OBSOLETE_SOUND_FALLBACKS
)

def _strip_obsolete_sound_fallbacks(html: str, declared_fields) -> str:
    """Return `html` without the obsolete fallback blocks whose sound field is NOT declared.

    `declared_fields` is a set of _field_key() names. A block whose field exists is left untouched."""
    html = html or ""
    for block_re, sound_field in _OBSOLETE_SOUND_BLOCKS:
        if _field_key(sound_field) not in declared_fields:
            html = block_re.sub("", html)
    return html

def _remove_obsolete_sound_fallbacks(models, notetype) -> bool:
    """Repair the templates of `notetype` as described above. Returns True if something was changed
    and saved. Never raises: on any problem the note type is left exactly as it was."""
    try:
        declared = {_field_key(f.get("name")) for f in (notetype.get("flds") or [])}
        changes = []
        for tmpl in notetype.get("tmpls") or []:
            for key in ("qfmt", "afmt"):
                current = tmpl.get(key) or ""
                updated = _strip_obsolete_sound_fallbacks(current, declared)
                if updated != current:
                    changes.append((tmpl, key, current, updated))
        if not changes:
            return False
        for tmpl, key, _old, new in changes:
            tmpl[key] = new
        try:
            models.save(notetype)
        except Exception:
            for tmpl, key, old, _new in changes:
                tmpl[key] = old
            raise
        return True
    except Exception as err:
        print("Sequential Cloze: could not remove the obsolete Sound fallback from the templates:", err)
        return False

FRONT_TEMPLATE = get_front_template()
BACK_TEMPLATE = get_back_template()

NOTE_TYPE_VERSION = "1.0.13"

def setup_note_type(force_update_templates: bool = False) -> None:
    if not mw:
        return
    models = mw.col.models
    existing = models.by_name(NOTE_TYPE_NAME)
    css = _read_css()
    fresh_front = get_front_template()
    fresh_back = get_back_template()

    if existing:
        # 1.0.6: repair obsolete "Front Sound" / "Back Sound" fallback blocks (no matching field).
        # Independent of sq_version and idempotent - see _remove_obsolete_sound_fallbacks().
        _remove_obsolete_sound_fallbacks(models, existing)

        existing_field_names = set(models.field_names(existing))
        modified = False

        for f_name in FIELDS:
            if f_name not in existing_field_names:
                fld = models.new_field(f_name)
                models.add_field(existing, fld)
                modified = True

        stored_version = existing.get("sq_version")
        # Only update templates if explicitly requested or if the note type version has upgraded
        should_update_templates = force_update_templates or (stored_version != NOTE_TYPE_VERSION)

        if should_update_templates:
            if force_update_templates:
                # Explicit "Restore templates" request: full reset to the shipped templates.
                if existing.get('tmpls'):
                    for tmpl in existing['tmpls']:
                        if tmpl.get('qfmt') != fresh_front or tmpl.get('afmt') != fresh_back:
                            tmpl['qfmt'] = fresh_front
                            tmpl['afmt'] = fresh_back
                            modified = True
                if existing.get('css') != css:
                    existing['css'] = css
                    modified = True
            else:
                # Automatic upgrade: never overwrite user customizations.
                #  - templates: refresh only the add-on-managed <style>/<script> blocks
                #  - styling field: replace only if it is still an unmodified shipped stylesheet
                #    (the refreshed <style> block inside the templates is later in the cascade
                #    and carries the same rules, so a customized field keeps working as before)
                style_block = _style_block(css)
                script_block = _script_block(_read_js())
                for tmpl in existing.get('tmpls') or []:
                    for key in ('qfmt', 'afmt'):
                        current = tmpl.get(key) or ''
                        refreshed = _refresh_managed_blocks(current, style_block, script_block)
                        if refreshed != current:
                            tmpl[key] = refreshed
                            modified = True
                current_css = existing.get('css') or ''
                if current_css != css and (not current_css.strip() or _sha256(current_css) in _SHIPPED_CSS_SHA256):
                    existing['css'] = css
                    modified = True
            existing['sq_version'] = NOTE_TYPE_VERSION
            modified = True
        elif stored_version is None:
            # Stamp current version so future restarts will not overwrite customized templates
            existing['sq_version'] = NOTE_TYPE_VERSION
            modified = True

        if modified:
            models.save(existing)
        return existing

    # Create new Cloze Note Type if not present
    m = models.new(NOTE_TYPE_NAME)
    m['type'] = 1  # Cloze note type in Anki
    m['sq_version'] = NOTE_TYPE_VERSION

    for f_name in FIELDS:
        fld = models.new_field(f_name)
        models.add_field(m, fld)

    t = models.new_template("Card 1")
    t['qfmt'] = fresh_front
    t['afmt'] = fresh_back
    models.add_template(m, t)

    m['css'] = css
    models.add(m)
    models.save(m)
    return m
