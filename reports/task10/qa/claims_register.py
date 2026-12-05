"""Task 10 §15: website-wide claims register → next/content/editorial/claims-register.json and a markdown table."""
import json
from pathlib import Path
R = Path('/home/claude/hermitguide-website')
E = [
 # claim, pages, evidence, state, scope, correction
 ('Every tour: 2 phones included', 'About, How it works, Get the app', 'One tour on sale (Imperial Vienna, entitlement 2 devices, provisional)', 'Corrected', 'Tour',
  'Claim engine "single" form names the tour; with several tours: "every tour on sale today". How it works lists companion listening per tour.'),
 ('First 2 stops free (on every tour) / Try any tour before you buy it', 'How it works, Get the app', 'Imperial Vienna preview 2 stops (provisional)', 'Corrected', 'Tour',
  '“Imperial Vienna: First 2 stops free. Every tour page shows whether it has a free preview.”'),
 ('Short, Balanced or Full stories (as a platform feature)', 'How it works, Press', 'Modes exist on Imperial Vienna only', 'Corrected', 'Tour',
  'Per-tour feature “A choice of lengths”; Help: “Does every tour come in several lengths? No.”'),
 ('Start at the first stop, or join anywhere on the route', 'How it works', 'No record supports joining anywhere', 'Corrected', 'Tour', 'Removed: “The tour page shows where the walk starts.”'),
 ('Stories, photos and the map are on your phone; no data needed on the walk (offline maps)', 'How it works, Get the app', 'Offline feature recorded per tour; map offline not confirmed', 'Corrected', 'Tour',
  '“What works without a connection depends on the tour: its page shows it.”'),
 ('Ask by voice or text (every walk)', 'How it works, Press, About', 'Q&A recorded per tour (Imperial Vienna: provisional)', 'Corrected', 'Tour',
  '“On tours that offer it”; voice/text detail removed. Home “Ask the city” still flagged (editorial_claims warning).'),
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
 ('From famous landmarks to the little things most visitors walk past.', 'Home', 'No data on visitors', 'Unsupported', 'Global', 'Flagged: Home is outside Task 10 scope; proposed “the little things you might walk past”.'),
 ('Stories play where they happened (GPS); stories between the stops; no group, no booked time; pause and carry on', 'How it works, About, Partners', 'Product concept as described since Task 01; app not inspected (application repository off limits)',
  'Unresolved', 'Global', 'Kept as platform description; product owner to confirm against the app.'),
 ('What if I leave the route? The stories play again when you are back near them.', 'How it works', 'App behaviour, not inspected', 'Unresolved', 'Global', 'Product owner to confirm.'),
 ('Stories between the stops are timed to fit the walk', 'Stories', 'Editorial practice, not inspected', 'Unresolved', 'Global', 'Softened from “a few minutes”; product owner to confirm.'),
 ('Are the stories true? Most are history; legends are told as legends.', 'Stories, About', 'Editorial policy', 'Unresolved', 'Global', 'Kept; story pages now label history/legend/mixed per article.'),
 ('Imperial Vienna €6.99 / 6,99 €, 2 free stops, 2 phones, English and German narration', 'Tour page, Press, Help, Get the app', 'Tour record (provisional)', 'Verified', 'Tour',
  'Unchanged (provisional product facts not confirmed or replaced).'),
 ('Typefaces under an open licence (Plus Jakarta Sans, Courier Prime, Caveat)', 'Press', 'Google Fonts; licence not re-checked in this task', 'Unresolved', 'Global', 'Product owner to confirm before press use.'),
 ('Terms: “First 2 stops free” and “2 phones included with each tour”', 'Terms', 'Legal page; one tour on sale', 'Flagged', 'Global', 'Only flagged (Task 10): legal review needed.'),
 ('Privacy and Imprint placeholders (company, address, contacts)', 'Privacy, Imprint', 'Legal pages', 'Flagged', 'Global', 'Only flagged: legal details needed.'),
]
reg = {'_doc': 'Task 10 §15 website-wide claims register. state: Verified | Corrected | Unsupported | Unresolved | Flagged (legal pages are only flagged). '
               'scope: Global (true of the product) | Tour | Destination. Maintain with every copy change; the Vienna destination claims have their own register (verification.json).',
       'checked': '2026-12-05',
       'entries': [dict(zip(('claim', 'pages', 'evidence', 'state', 'scope', 'correction'), e)) for e in E]}
(R / 'next/content/editorial/claims-register.json').write_text(json.dumps(reg, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
md = ['| # | Claim | Pages | Evidence | State | Scope | Correction |', '|---|---|---|---|---|---|---|']
for i, e in enumerate(reg['entries'], 1):
    md.append(f"| {i} | {e['claim']} | {e['pages']} | {e['evidence']} | {e['state']} | {e['scope']} | {e['correction']} |")
(R / 'reports/task10/claims-register.md').write_text('# Task 10 website-wide claims register\n\n' + '\n'.join(md) + '\n', encoding='utf-8')
print(len(E))
