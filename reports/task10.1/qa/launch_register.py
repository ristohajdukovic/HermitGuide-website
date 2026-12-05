"""Task 10.1 §2: launch-readiness register → content/editorial/launch-readiness.json and reports/task10.1/launch-readiness.md.
Nothing here is confirmed by the website; every item is open until the product owner records evidence."""
import json, sys
from pathlib import Path
R = Path('/home/claude/hermitguide-website')
DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else R / 'next/content/editorial'
C = {
 'Product verification': [
  ('Final tour configurations', 'Imperial Vienna record is provisional (price, preview, devices, modes, durations, narration); other tours coming soon', 'Tour pages show the provisional record; How it works says “Planned for … · not yet confirmed”'),
  ('GPS-trigger behaviour', 'Not inspected (application repository off limits)', 'Described as the intended concept: stories belong to places on the route'),
  ('Pause, resume and replay behaviour', 'Not inspected', 'No pause/resume/replay assurances; “stop whenever you like” describes the walk, not an app function'),
  ('Story lengths', 'Not inspected', 'No duration per story stated; Stories FAQ: “depends on the story”'),
  ('Offline behaviour', 'Imperial Vienna offline feature provisional; tour page shows the record wording', 'Help and How it works: “depends on the tour: its page shows it”'),
  ('Actual recorded narration', 'No recorded narration on the website; samples are “coming soon”', 'Device-voice demonstration with the approved disclaimer'),
  ('Companion functionality', 'Entitlement of 2 devices is provisional; how sharing works is not confirmed', 'Planned for Imperial Vienna · not yet confirmed'),
  ('Conversational questions (Q&A)', 'Record: provisional, available; the proposed Vienna handoff has Q&A disabled (not imported)', 'Planned for Imperial Vienna · not yet confirmed; conditional wording everywhere'),
  ('Purchase restoration', 'No procedure supplied', 'Not described anywhere (placeholder removed in Task 10)'),
 ],
 'Commercial and operational': [
  ('Store URLs', 'site.config.json app_store_url and play_store_url are empty', 'Get the app shows both stores as not yet linked; other badges lead to Get the app'),
  ('Customer-support channels and hours', 'None supplied', 'No channel or hours shown; customer help goes to Help and the contact form'),
  ('Contact and partner form service', 'form_endpoint is empty', 'Forms validate but say “not connected yet, so nothing was sent”; no success message'),
  ('Refund procedures', 'None supplied', 'Not described'),
  ('Partner commercial terms', 'None supplied', 'No commission, terms or dashboard shown'),
  ('Company and registration information', 'Imprint placeholders', 'Contact links to the imprint only'),
  ('Legal documentation', 'Terms, Privacy, Imprint not reviewed (outside scope)', 'Terms still says “2 phones included with each tour”: a universal companion entitlement that conflicts with the per-tour record; needs commercial and legal review'),
 ],
 'Brand and editorial': [
  ('Founder and team details', 'None supplied', 'About has no biography or team section'),
  ('Representative application screenshots', 'None exist', 'Press marks them “not available yet”'),
  ('Photographs', 'None exist', 'Press marks them “not available yet”'),
  ('Press contact', 'None supplied', 'Press points to the contact form'),
  ('Approved public editorial articles', 'No story has an approved article', 'No production story page; the 9 Vienna stories stay excerpts'),
  ('Outstanding factual verification', 'Vienna register: 14 claims with an outcome; 2 rest on snippet-level support for part of the wording (see verification.json); website-wide register lists 5 unresolved product statements', 'Conservative wording published; recheck market hours (checked 5 Dec 2026) and fountain figures yearly'),
  ('Font licensing for press use', 'Not reviewed', 'Press does not distribute fonts; it points to Google Fonts and asks readers to check each licence'),
 ],
}
reg = {'_doc': 'Task 10.1 launch-readiness register. Website-design completion is not commercial launch readiness: every item is open until the '
               'product owner records evidence. Items block website promotion only if they cause a misleading public claim, a privacy problem '
               'or a functional regression; none does in the Task 10.1 build. Never describe the website or the app as launch-ready from this file.',
       'checked': '2026-12-05',
       'categories': [{'category': c, 'items': [{'item': i, 'status': 'open', 'current_state': s, 'website_today': w, 'blocks_website_promotion': False}
                                                for i, s, w in items]} for c, items in C.items()]}
DIR.mkdir(parents=True, exist_ok=True)
(DIR / 'launch-readiness.json').write_text(json.dumps(reg, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
md = ['# Launch-readiness register (Task 10.1)', '', 'Not a launch approval: every item is **open**. None blocks the website-design promotion.', '']
for c in reg['categories']:
    md += [f'## {c["category"]}', '', '| Item | Current state | Website today |', '|---|---|---|']
    md += [f'| {x["item"]} | {x["current_state"]} | {x["website_today"]} |' for x in c['items']] + ['']
out = R / 'reports/task10.1'; out.mkdir(parents=True, exist_ok=True)
(out / 'launch-readiness.md').write_text('\n'.join(md), encoding='utf-8')
print(sum(len(c['items']) for c in reg['categories']), 'items')
