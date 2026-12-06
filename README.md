# Sequential Cloze

A focused way to review cloze cards in Anki.
Reveal information step by step instead of all at once.

## Review Modes

- **Sequential Reveal:** Reveal hidden parts one by one on the same card.
- **Sequential Context:** Review ordered items with nearby context using `{{c1::}}`, `{{c2::}}`, `{{c3::}}`...

## How to review

- Press **Space** or **Enter** to reveal the next cloze
- Click **[...]** to reveal or hide that cloze
- Press **Shift + Space** to reveal all clozes at once
- Mouse wheel down can also reveal the next cloze
- When all clozes are revealed, press **Space** to flip the card

## Sequential Context options

- **Context Before:** previous items shown on the front
- **Context After:** next items shown on the front
- **Back Context Before / After:** how much context to show on the back
- **Mask Subsequent Items:** hide future items outside the context window

## Shortcuts

- **G** → toggle Image
- **H** → toggle Info
- You can change shortcuts and mouse bindings in **Settings → Reveal Controls**

## Optional fields

- **Visible Image** → always shown on the card
- **Image** → hidden until you press G (or the Image button)
- **Info** → hidden until you press H (or the Info button)
- **Front Audio / Back Audio** → play buttons in the control bar
- **Explanation** → shown on the back of the card

## Settings

- **General:** layout, font family, font size, bold cloze text
- **Reveal Controls:** reveal speed, click-to-reveal, shortcuts
- **Compatibility:** optional custom cloze colors
- **Sequential Context:** enable mode and context options

## Notes

- Settings are preserved across updates
- Cards remain usable on AnkiWeb and mobile
- Styles are scoped so other note types are not affected

## Changelog

### 1.0.6
- **Template repair for existing note types.** The default templates of 1.0.5 and earlier contained an
  optional "Front Sound" / "Back Sound" audio fallback for fields this add-on does not create, which
  Anki rejects. On startup such an obsolete block is now removed from the *Sequential Cloze v1*
  templates, but only when the note type has no field of that name. Nothing else in your templates,
  styling, settings, notes or review history is touched, and a note type that really has a
  "Front Sound" / "Back Sound" field is left exactly as it is.

### 1.0.5
- **Stable Front → Back layout.** Flipping a card no longer moves the front text.
  With *Card Vertical Position: Center* the front block stays at the exact vertical center
  and the answer is shown beneath it (a very tall answer scrolls instead of shifting the card).
  A reserved scrollbar gutter also removes the small sideways jump when the Back needs a scrollbar.
- Upgrades are non-destructive: only the add-on's own `sq-cloze-css` / `sq-cloze-js` blocks inside the
  card templates are refreshed. Your own template edits, settings and notes are left untouched
  (*Restore templates* still performs a full reset, as before).

## License

MIT License
Copyright (c) 2026 Adel Aitah
