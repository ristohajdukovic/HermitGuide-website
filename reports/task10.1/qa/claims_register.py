"""Task 10 §15: website-wide claims register → next/content/editorial/claims-register.json and a markdown table."""
import json, sys
from pathlib import Path
R = Path('/home/claude/hermitguide-website')
E = [
 # claim, pages, evidence, state, scope, correction
 ('Every tour: 2 phones included', 'About, How it works, Get the app', 'One tour on sale (Imperial Vienna, entitlement 2 devices, provisional)', 'Corrected', 'Tour',
  'Claim engine: one tour on sale and a provisional record → “Planned for Imperial Vienna: 2 phones included”; “every tour on sale today” only when every tour has it confirmed. How it works lists companion listening per tour with its state.'),
 ('First 2 stops free (on every tour) / Try any tour before you buy it', 'How it works, Get the app', 'Imperial Vienna preview 2 stops (provisional)', 'Corrected', 'Tour',
  'Provisional record → “Where a tour offers a free preview, its first stops play before you buy. Planned for Imperial Vienna: First 2 stops free.” Tour page keeps the approved commercial presentation.'),
 ('Short, Balanced or Full stories (as a platform feature)', 'How it works, Press', 'Modes exist on Imperial Vienna only', 'Corrected', 'Tour',
  'Per-tour feature “A choice of lengths”; Help: “Does every tour come in several lengths? No.”'),
 ('Start at the first stop, or join anywhere on the route', 'How it works', 'No record supports joining anywhere', 'Corrected', 'Tour', 'Removed: “The tour page shows where the walk starts.”'),
 ('Stories, photos and the map are on your phone; no data needed on the walk (offline maps)', 'How it works, Get the app', 'Offline feature recorded per tour; map offline not confirmed', 'Corrected', 'Tour',
  '“What works without a connection depends on the tour: its page shows it.” (Task 10.1 also removed “Once downloaded, the stories play without a connection” and “Mobile data can be off”.)'),
 ('Ask by voice or text (every walk)', 'How it works, Press, About', 'Q&A recorded per tour (Imperial Vienna: provisional)', 'Corrected', 'Tour',
  '“On tours that offer it”; How it works: “Planned for Imperial Vienna · not yet confirmed” (the proposed handoff has Q&A disabled). Home “Ask the city” already says “planned · online only”; its text is now conditional too.'),
 ('Every Hermit Guide tour has stories at the stops and between them', 'Stories', 'Editorial intent, not a recorded fact for future tours', 'Corrected', 'Global',
  '“We write our tours with stories at the stops and on the way between them. Each tour page lists its stories.”'),
 ('Most audio tours: “In 300 metres, turn left.” Then silence', 'Stories', 'No comparison of other products', 'Corrected', 'Global', 'Label changed to “Directions only”.'),
 ('Every tour we publish has stories (FAQ)', 'Stories', 'As above', 'Corrected', 'Global', '“Where do I find a tour’s stories? On its tour page.”'),
 ('Hermit Guide is available for iPhone and Android', 'Help', 'No store URL configured (site.config.json)', 'Corrected', 'Global', '“An app for iPhone and Android. The Get the app page shows where to download it.”'),
 ('Scan the code to download', 'Get the app', 'QR encodes /app, which redirects to /get-app/', 'Corrected', 'Global', '“Scan … to open this page there.”'),
 ('Store badges on Get the app link to the stores', 'Get the app', 'Badges fell back to the same page', 'Corrected', 'Global', 'Shown as not yet linked with a note until URLs exist.'),
 ('You buy it once and keep it / Pay once for a tour and keep it. No subscription.', 'Help, About', 'Lasting access not a confirmed commercial term', 'Corrected', 'Tour',
  'Removed from Help and About.'),
 ('WhatsApp support, Monday to Friday 9:00–17:00; “A real person answers”', 'Help, How it works, Contact', 'No support number, email or hours confirmed', 'Corrected', 'Global',
  'Removed; customer help routes to Help and the contact form. Support channel: product owner to confirm.'),
 ('Founder story, team, “Why Hermit?”, founded year, founder, press coverage logos, company address, partner email, support email', 'About, Press, Contact, Partners, Help',
  'Visible placeholders', 'Corrected', 'Global', 'Removed from public pages (no invented biography or contacts). Content needed from the product owner.'),
 ('As featured in [publication logos]', 'Press', 'No coverage exists', 'Corrected', 'Global', 'Section removed.'),
 ('Do I need tickets? No. The walk stays outside.', 'Help', 'True for Imperial Vienna only', 'Corrected', 'Tour', 'Scoped to Imperial Vienna; general answer points to tour pages.'),
 ('Give your guests a walk they can start from your door', 'Partners', 'Routes do not start at partner premises', 'Corrected', 'Global', 'Removed; “a city walk they can start any time”.'),
 ('Access for a whole class (schools) / early access (travel writers)', 'Partners', 'Offers not confirmed', 'Corrected', 'Global', 'Removed; audiences: hotels, hostels, apartments, tourism businesses.'),
 ('Which Vienna tour can I walk today?', 'Vienna, Help', 'Catalogue state', 'Verified', 'Destination', 'Answer generated from the records (0, 1, several, upcoming-only, paused).'),
 ('Vienna tips and headings (14 claims)', 'Vienna', 'See editorial/verification.json (16 entries, sources and access dates)', 'Corrected', 'Destination', 'See the verification register.'),
 ('From famous landmarks to the little things most visitors walk past.', 'Home', 'No data on visitors', 'Corrected', 'Global', '“From famous landmarks to the little things you might otherwise walk past.” (DE: “… an denen du sonst vielleicht vorbeigehst.”)'),
 ('Stories play where they happened (GPS); stories between the stops; no group, no booked time; pause and carry on', 'How it works, About, Partners', 'Product concept as described since Task 01; app not inspected (application repository off limits)',
  'Unresolved', 'Global', 'Task 10.1: described as the intended concept (“built around your location”, “each story belongs to a place”); no trigger, pause or resume assurances. Open in the launch-readiness register.'),
 ('What if I leave the route? The stories play again when you are back near them.', 'How it works', 'App behaviour, not inspected', 'Corrected', 'Global', 'Replay claim removed: “there is no group waiting for you. The stories belong to places on the route.”'),
 ('Stories are timed to fit the walk / “a few minutes” per story', 'Stories, Home', 'Not inspected', 'Corrected', 'Global', 'No length stated: “It depends on the story and the stretch of the walk it belongs to”; Home: “short stories about …”.'),
 ('Are the stories true? Most are history; legends are told as legends.', 'Stories, About', 'Editorial policy', 'Unresolved', 'Global', 'Kept; story pages now label history/legend/mixed per article.'),
 ('Imperial Vienna €6.99 / 6,99 €, 2 free stops, 2 phones, English and German narration', 'Tour page, Press, Help, Get the app', 'Tour record (provisional)', 'Verified', 'Tour',
  'Unchanged (provisional product facts not confirmed or replaced).'),
 ('Typefaces under an open licence (Plus Jakarta Sans, Courier Prime, Caveat)', 'Press', 'Licences not reviewed', 'Corrected', 'Global', 'No licence claim and no font files: “Not included in this kit … check each typeface’s licence there before using it.”'),
 ('Terms: “First 2 stops free” and “2 phones included with each tour”', 'Terms', 'Legal page; one tour on sale; per-tour provisional entitlement', 'Flagged', 'Global', 'Not edited (outside legal scope). Universal companion entitlement conflicts with the per-tour record: commercial and legal review required (launch-readiness register).'),
('Pause and continue / finish another day / pause the story', 'Help, How it works, Vienna FAQ', 'App behaviour, not inspected', 'Corrected', 'Global', '“There is no group and no set time: stop whenever you like”; no pause/resume assurance.'),
 ('Form says to write by email when not connected', 'Contact, Partners', 'No email address exists; form_endpoint empty', 'Corrected', 'Global', '“This form is not connected yet, so nothing was sent. Please try again later.” No success message.'),
 ('Market opening hours (Naschmarkt flea market)', 'Vienna', 'wien.info page read in full; City of Vienna page seen as snippet', 'Verified', 'Destination', 'Tip now shows “Checked 5 December 2026” and links to the City of Vienna market page.'),
 ('Privacy and Imprint placeholders (company, address, contacts)', 'Privacy, Imprint', 'Legal pages', 'Flagged', 'Global', 'Only flagged: legal details needed.'),
]
reg = {'_doc': 'Task 10 §15 website-wide claims register. state: Verified | Corrected | Unsupported | Unresolved | Flagged (legal pages are only flagged). '
               'scope: Global (true of the product) | Tour | Destination. Maintain with every copy change; the Vienna destination claims have their own register (verification.json).',
       'checked': '2026-12-05',
       'entries': [dict(zip(('claim', 'pages', 'evidence', 'state', 'scope', 'correction'), e)) for e in E]}
((Path(sys.argv[1]) if len(sys.argv) > 1 else R / 'next/content/editorial') / 'claims-register.json').write_text(json.dumps(reg, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
md = ['| # | Claim | Pages | Evidence | State | Scope | Correction |', '|---|---|---|---|---|---|---|']
for i, e in enumerate(reg['entries'], 1):
    md.append(f"| {i} | {e['claim']} | {e['pages']} | {e['evidence']} | {e['state']} | {e['scope']} | {e['correction']} |")
(R / 'reports/task10.1/claims-register.md').write_text('# Website-wide claims register (Task 10, updated in Task 10.1)\n\n' + '\n'.join(md) + '\n', encoding='utf-8')
print(len(E))
