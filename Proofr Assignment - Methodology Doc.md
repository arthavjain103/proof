# Proofr Assignment: Methodology Doc

**Cold-emailing tool for startups in India** 

This document explains what I built, what I chose not to build, and why. Where something is only designed and not built, I say so.

## Approach

**The problem as I understood it.** A student or early-career person wants to write to people at startups they would like to join. Four things make this hard: choosing who to write to, finding an email address that works, writing a message that is true and personal, and doing all this without spamming anyone. The brief is short, so I treated it as a product question and not only a coding task.

**What I learned from the reference tool.** I went through Mapped (mpped.com): its public walkthrough, FAQ and pricing \[and the signed-in screens, which I clicked through as the brief asked\]. It works in five steps.

1. Add your background: the user uploads a PDF resume and answers two or three short questions (where they grew up, where they studied, what they do outside work). A panel called "What Mapped read" shows the facts it took, so the user can see them.
2. Find the right people: a ranked list. Its demo shows 24,478 bankers ranked for one student. Each row has a role, a firm, a city and one "connection", such as the same school or the same sport.
3. Review and send: one draft per person, with a subject line, built from that connection. The user edits each draft and confirms each email address. The resume is attached.
4. Send from your own mailbox: emails go out from the user's own Gmail or Outlook, on days and hours the user picks.
5. Track: a pipeline follows each person from the first email to a coffee chat, with notes.

Three design choices stand out. A person stays in charge of every email. The tool shows what it read about the user, so mistakes can be fixed before they reach a stranger. And volume is limited: the paid plan allows up to 250 drafts in any 7 days, so the product is made for careful outreach, not mass mailing.

**What I kept and what I changed.** I kept the five steps, the idea of one clear connection per person, the review-first rule and the low volume. I changed what sits underneath. The pool is startups in India, not bankers, so there are no shared groups as common as a sports team. Founders also have thin public profiles, so my "connection" can be a skill fit or what the startup builds. I added a confidence label for each email (verified, likely, guess), because founder emails are much harder to find than banker emails. I also added a backend rule that only allows test sends to my own address.

**What I built.** Two parts. First, an offline data pipeline that collects Indian startups, scores them, finds founders and emails, and labels how sure I am about each email. Second, a web app with the five steps in the brief: add background, ranked people with a reason, a profile view, a review-and-send screen, and an outreach tracker.

| Part | Status |
| --- | --- |
| Startup database (collect, clean, score, shortlist) | Built |
| Email discovery: public pages plus one search step | Built |
| Email verification and confidence labels | \[Built / in progress\] |
| App: CV upload, ranked list, profile view, draft editor, tracker | \[Built / in progress\] |
| Delivery: queue, safe test send, optional GoMailer adapter | \[Built / in progress\] |

**How I went from a short brief to a product.** I listed the user's journey, then started with the riskiest part: data and emails. If I cannot find real people and real addresses, the nicest screen is worthless. I got a small real sample working end to end first, then made it bigger. I wrote down every rule that protects people (robots.txt checks, no scraping of sites that forbid it, no emails to real founders) before I wrote the first send button.

## Data sourcing

**Where the startups came from.** I used four kinds of sources and kept a record of which source gave each row.

- Y Combinator companies, from an open JSON mirror, keeping only companies linked to India that are active. This gives batch, hiring status, team size and a one-line description.
- The monthly "Ask HN: Who is hiring?" threads, keeping posts that mention India in the first line. These posts often include a hiring email meant for applicants.
- Portfolio pages of venture funds: Accel, 3one4 Capital, Together Fund, Nexus, Lightspeed and Blume. Some pages are built with JavaScript and gave few links, so I read company pages from the site's sitemap, and I followed at most 200 pages per fund.
- Wikidata as a small extra source. Its entries are often not startups and its queries kept timing out, so it is optional.

**Politeness and rules.** Before every fetch my script reads the site's robots.txt. If the file is unreadable, it treats the site as closed. Every decision is saved in a log file. One fund, pi Ventures, does not allow crawling, so I skipped it and kept the log line as evidence. The script waits 3 seconds between requests to one site, saves every page so it never fetches twice, and sends a user-agent with a contact address. I did not scrape LinkedIn.

**From a raw pool to a shortlist.** The raw pool had 764 rows. I removed job-board links, forms, universities, navigation links and duplicates. I then gave each company a score out of 100. Each point can be traced in a "why" column, so I can explain any rank.

| Signal | Points |
| --- | --- |
| India evidence (India HQ in YC data is highest, then HN header, then a mention on a fund page) | up to 25 |
| Backed by a listed fund | 15 per fund, max 30 |
| Y Combinator company | 14 |
| Hiring now | 15 |
| Team size 5 to 200 (early stage) or 201 to 1,000 | 10 or 5 |
| Recent YC batch (2021 or later, or 2017 to 2020) | 10 or 6 |
| Founder known, public email known, working domain | 5, 5, 3 |

No one source can fill more than 40 percent of the list, so the shortlist is not all from one place. The top 250 became my shortlist, and \[238\] companies are in the final file.

**What "a startup I would want to work at" means here.** I used signals I can check: backed by known funds or YC, actively hiring, small enough that an intern gets real work, recently started, and based in India. These signals cannot measure culture or product quality, so I treat the list as a good starting pool and not a ranking of the best places to work.

**India check from the company's own site.** Fund pages do not always say where a company is based. During email discovery I look at the company's own pages for +91 phone numbers, "Pvt Ltd" and Indian city names. In my first 30 companies, 18 passed. So I expect about 60 percent of any shortlist to remain after this check, and I drop the rest.

## Email-finding method

**The honest starting point.** Public pages mostly show role addresses such as support@ and info@, not a founder's own address. In my first 30 companies, 22 showed at least one email, but most were role addresses, and a few were broken text (for example, an HTML code stuck to the start of a name). I fixed these cases and I never treat a role address as a founder address.

**The method is a ladder. I go down it until I have evidence.**

1. Read public pages: home, about, team, contact, careers, privacy, terms, and security.txt. Collect emails shown in text or mailto links, and founder names from structured data or "Name, Founder" patterns.
2. Use emails from hiring posts, because those are published for applicants.
3. If one real personal address is found at a company, learn its format (first, first.last, flast) and use that format for the founders.
4. If nothing is found, run one web search per company (search API) for the founder's name with the company domain. I only read titles and snippets, and I ignore role addresses. If an address starts with the founder's name, I label it "found in search". If not, I generate likely addresses and label them "pattern guess".
5. Check each address: syntax, mail-server records (MX), whether the server accepts any address ("catch-all"), and, when the network allows it, whether the server accepts this exact mailbox. This is done without sending an email.

**Confidence labels, not yes or no.** Many startups use catch-all servers, so a check cannot prove a mailbox exists.

| Label | Meaning |
| --- | --- |
| Verified | Seen publicly on the company's domain, or the mail server accepted this exact address and the domain is not catch-all |
| Likely | The company's format is confirmed by another real address, and the domain has valid mail servers |
| Guess | Only a format guess, or a catch-all domain with no other evidence |

**Tools.** The verification step is written in Go with the open-source AfterShip email-verifier library. It checks syntax, MX records, mailbox existence through SMTP, catch-all, role accounts, disposable domains and free providers. Its authors say SMTP checks are off by default because many internet providers block port 25. I test port 25 first and say in my results if it is blocked. The search step needs an API key, which I keep only in an environment variable and never in the repo. If no key is set, the tool skips that step and still works with public pages and pattern guesses.

**Places I do not use to find founder emails, and why.** Founder emails are often easiest to collect at scale in exactly the places that forbid it. I stayed out of them, even though they would have given me more addresses.

| Source | Why I do not use it | What I do instead |
| --- | --- | --- |
| LinkedIn (profiles, search, contact info) | LinkedIn's User Agreement bans bots, crawlers, scrapers and browser extensions that collect data or automate activity, including downloading contacts. Even where courts have argued about public profiles, the platform's own rules say no. | Founder names and roles come from the company's own pages. A user may paste a profile link by hand. The tool only stores the link and never fetches the page. |
| Search result pages scraped by my own script | This is usually against the search engine's rules and gets blocked. | One call per company to a search API that returns results as data. This step is optional. |
| Social networks (X, Instagram, Facebook) | They restrict automated collection and rarely show email addresses. | Not used. |
| Sites that say no in robots.txt | I treat robots.txt as a hard stop. pi Ventures is one example. | Skip the site and log the decision. |
| Sending a test email to see if it bounces | It would email a real founder, which the brief forbids, and it hurts sender reputation. | Mail-server checks that do not send a message. |

Because of these limits, some founders will have no usable email. In that case the app shows no founder email and offers the company's public contact address, labelled as a role address. A missing email is better than a wrong one, or one collected against a site's rules.

**Results on a real sample.** First 30 companies: 6 had no page I could fetch (blocked by robots.txt or unreachable), 22 showed some email, 11 showed founder names, 18 passed the India check. Full run: \[X\] founders, \[Y\] "found in search", \[Z\] "pattern guess". Port 25: \[open / blocked\].

**Cost per 1,000 founders.** About $3 to $21. The search service gives 2,500 free queries, and the smallest paid pack is $50 for 50,000 queries, about $1 per 1,000. One query per company is about $0.5 per 1,000 founders. Own checks cost nothing. A paid checker costs about $0.65 to $6.50 per 1,000 addresses; with 3 candidate addresses per founder that is about $2 to $20.

## Matching and personalisation

**Input.** The user uploads a PDF resume. Text is read in the browser (pdf.js), so the file does not need to be stored on my server. The app then shows a "What we read" panel with school, past companies, skills and interests, and the user can edit any line. This is important because parsing mistakes would otherwise go straight into an email. The user can also answer two or three short questions, as in the reference tool.

**Ranking: retrieve many, then rerank a few.** I use the two-stage pattern that modern search systems use. The first stage finds possible matches quickly. The second stage looks at the best few more carefully.

1. **Retrieve (fast and wide).** Three signals each make their own ranked list: checkable facts (same college, same past company, same city), keyword search (BM25) over each startup's description and tags, and meaning-based search with sentence embeddings, so that "ML" can match "machine learning". I merge the lists with reciprocal rank fusion, a simple rule that rewards a startup for ranking high in more than one list. The top 30 move on.
2. **Rerank (slower and more careful).** An open-source cross-encoder reranker reads the user's profile and a startup's fact sheet together and scores how well they fit. This is more accurate than embeddings alone, because the model sees both texts at once. I keep the top 10 to 15.
3. **Final order.** The rerank score is combined with bonuses for checkable shared facts and for hiring now. Email confidence is shown next to each name and is not part of the match score, so a weak email never hides a good match.

With only \[238\] companies, the reranker could read every one of them. The two stages are there so the design still works at thousands of companies, and I keep the reranker only if it helps in my test.

**Retrieval for drafting (RAG).** Each startup and founder has a small fact sheet: a few short statements, each with a source link (what the product does, whether it is hiring, the founder's background). For one email, I retrieve only the 3 to 5 lines that best match the user's profile and write the draft from those lines alone. This is retrieval-augmented generation, used so the writer only sees facts that have a source. The draft check described below still rejects anything outside those lines. The one clear "reason" shown for each person comes from checkable facts first, and then from the best-matching fact line.

**Models and where they run.** Startup embeddings are computed once, offline, in Python with a small open-source model (for example, a BGE small model) and stored with the data. The user's profile is embedded at upload time. The reranker is an open-source cross-encoder (for example, a BGE reranker or a MiniLM model trained on MS MARCO). Go cannot run these models easily, so they sit in a small optional helper service (Python or ONNX Runtime). If the helper is not running, the app falls back to facts plus keyword search, and the demo still works. \[State which stage is built: facts and keywords only, or the full hybrid with reranker.\]

**How I test it.** The plan is 5 sample users, each with my own hand-made top-5 list. I compare four setups by precision at 5: facts only, facts plus keywords, plus embeddings, plus reranker. I keep a stage only if it improves the result. \[Add the results, or state that this test is not done yet.\]

**Keeping each email true.** The code chooses one or two facts from the user's profile and one or two public facts about the person or company. Each fact has a source link. The draft is built from only these facts using a template, and a model can only polish the wording. A check then compares every name, school, company and number in the draft with the fact list. If something is not in the list, the draft is rejected and replaced with the plain template. The user also sees the evidence behind each sentence.

**Keeping it personal.** Many founders have little public information, so a shared fact is often not available. In that case the email says what the startup builds, which part of the user's work is relevant, and a small, clear ask (15 minutes). I would not invent a connection. Drafts stay short (about 100 words), have a clear subject line, and always go to the user for review before anything is sent.

## Tools and AI used

**AI assistants.** I used an AI assistant (Claude) to plan the pipeline, write and debug the scripts, and draft this document. I ran every script myself, read the outputs, and fixed problems found in the real files. \[Add any other AI tools you used.\] I did not let a model fill in facts about founders from memory, because it can invent them.

**Models inside the product.** None are required. The default draft builder is template-based, so the tool runs without any model or key. Optional extras: small open-source embedding and reranker models in a helper service (see Matching and personalisation), and a local model through Ollama for structuring resume text and polishing wording. \[Delete what you did not use.\]

**Free and open-source tools.**

- Python with requests and selectolax for the offline data pipeline (collect, clean, score, crawl).
- Public data: the yc-oss mirror of YC companies, the Hacker News search API, Wikidata, and VC portfolio pages that allow crawling.
- Go for the app and workers. Libraries: asynq (Redis job queue), go-redis, and AfterShip email-verifier.
- Redis for queue and counters. A local test inbox for development.
- A search API (Serper) with free credits, optional.
- My own earlier product, GoMailer, as an optional delivery backend (see next section).

## Tech stack and architecture

| Layer | Choice | Why |
| --- | --- | --- |
| Offline data | Python scripts, CSV files | Best scraping and data tools. Runs once or on a schedule, so it does not need to be fast. |
| App and workers | Go, one binary | Easy goroutine worker pools, low memory, simple deploy. |
| Queue and counters | Redis with asynq | Jobs survive a restart, retries, scheduled send time, duplicate protection, set concurrency. |
| Storage | SQLite file (or Postgres at scale) | Startups, founders, emails, outreach events. No setup needed. |
| Front end | \[Go templates with HTMX / React\] | \[Reason\] |
| Delivery | Sender interface with three options: GoMailer, plain SMTP, local mock | Same code path for all; evaluators need no keys. |

**How the parts fit.** The pipeline writes CSV files. The Go app imports them. The user uploads a resume, the app extracts facts, ranks people, builds drafts, and shows them. When the user presses Send, the app checks the recipient guard and puts a job in the queue. A worker picks it up, applies rate limits, calls the sender, and records the result. Results and status changes appear in the tracker.

**Why Go and Redis.** I already know Go and have built a bulk email engine in it, so I could reuse tested ideas instead of starting from zero. Goroutines make it easy to run many workers at once, and Redis keeps the queue safe if the app restarts. asynq gives retries, scheduled jobs, and duplicate protection. Its scheduled and retried tasks are picked up by a poller about every 5 seconds, which is fine for email but not for exact timing. For 250 companies this is more than needed, and I say so openly: it is chosen so the design can grow, not because the demo needs it. If Redis is not available, the app falls back to an in-memory queue, so reviewers can still run it.

**Safety guard.** The send step only allows my own test address (set in an environment variable). Any other recipient is blocked and logged. This rule sits in the backend, not in the UI, so it cannot be bypassed by a button.

**GoMailer.** GoMailer is a separate bulk-email product I built earlier. It is not part of this repo and its code is not included. The app calls it through a small adapter (HTTP or MCP). It has modes (read, prepare, send), scoped API keys, and suppression and unsubscribe checks. \[Confirm this list matches your product.\] The Send button calls it directly from my backend. No AI agent sits in the middle, so nothing can be sent without a person pressing the button. If the GoMailer address or key is not set, the app records the test send in a local outbox and shows "test logged (demo mode)".

**Deliverability design.** Google's rules for senders say all senders need SPF or DKIM and valid DNS records, and spam complaints must stay below 0.3 percent. Bulk senders (about 5,000 a day to Gmail) also need DMARC and one-click unsubscribe, and must honour unsubscribes within 48 hours. My volume is far below that, but I design to the stricter bar: SPF, DKIM, DMARC, TLS, an unsubscribe line, a suppression list, and low daily caps per sender.

## Costs

| Item | 250 companies | 1,000 companies |
| --- | --- | --- |
| Crawling (own laptop, 3 s polite delay) | about 2.3 hours, free | about 9 hours on one worker, or about 1.5 hours with 6 workers; free |
| Founders to find | about 500 | about 2,000 |
| Search queries | about 250 to 900 | about 1,000 to 3,600 |
| Search cost | free (inside 2,500 free queries) | about $1 to $4 of use; the smallest pack to buy is $50 |
| Own DNS and mail-server checks | free | free |
| Optional paid email checker | about $1 to $10 | about $4 to $39 |
| **Total use** | **about $0 to $10** | **about $5 to $43** |

**Running cost of the app.** One small server runs the Go binary and Redis. \[Your actual hosting cost.\] Sending from my own mailbox costs nothing.

**At larger scale** the cost that grows is sending, not finding. Each sending domain needs setup and warm-up, and each mailbox has daily limits. I would keep every user's outreach on their own mailbox with a low cap, like the reference tool, so reputation is spread out and one bad sender cannot hurt everyone.

## Limitations and trade-offs

- Founder emails are rarely public. Many results are "likely" or "guess", and catch-all servers cannot be fully checked.
- My founder detector sometimes picks testimonial or advisor names, so every founder row is marked for review.
- Some sites show content only with JavaScript, and some block crawlers. I respected both and accepted fewer rows.
- Port 25 is blocked on many networks, which limits mailbox checks. \[State your result.\]
- The score uses signals I can check and cannot judge culture or product quality.
- Roughly 40 percent of a shortlist can be non-Indian or unclear and is removed after the India check.
- No replies are read automatically yet. The tracker status is updated by the user or by simple bounce events.
- Two languages (Python and Go) add some friction. I accepted this because each is the best tool for its part.
- What I cut: LinkedIn data (against its rules), paid data tools (against the free-tools rule), automatic follow-ups, calendar booking, and a full embedding evaluation.
- Not legal advice, but I kept data use small: only business contact data from public pages, a source link for every fact, and no real founder is ever emailed. India's data protection rules were published in November 2025, and the main duties (notice, consent, retention and breach reporting) apply from May 2027, so a real product would need a clear notice, easy opt-out and deletion.

## Beyond the product

### What I would add to the reference workflow

- Warm paths: show who in the user's network (college, past company) can introduce them, before a cold email.
- Reply handling: read replies with the user's permission and move people to the next stage, with follow-up reminders sent through the queue.
- Hiring signals: alert the user when a startup starts hiring, since the best time to write is when a role opens.
- A "why this person" panel, so the user learns how to choose targets, not only whom.

### How I would engineer it to scale

Split queues by job type, rate-limit by recipient domain and by sender, and keep every send idempotent so a retry never sends twice. Store outreach as a log of events, so reports are easy. Feed bounce and reply webhooks into the same log. Refresh the startup data on a schedule and keep a log of every robots.txt decision. Measure bounce rate, reply rate and spam complaints per sender, and pause automatically when a number crosses a limit.

### How I would shape its direction as founder or product owner

The goal is not emails sent. It is replies, then conversations, then interviews. Proofr is a distribution-first community, so I would let founders opt in to receive introductions. That gives verified addresses, no legal doubt, and better replies. Candidates get a short list of startups that want to hear from them, and startups get better candidates. I would keep strict caps per user, so the product stays trusted by both sides and never turns into a spam tool.

## Sources used for facts in this document

- Reference tool: mpped.com (landing page, FAQ and pricing, read December 2026)
- Google: Email sender guidelines FAQ (support.google.com/mail/answer/14229414)
- AfterShip email-verifier (github.com/AfterShip/email-verifier)
- asynq task queue (github.com/hibiken/asynq) and Redis docs for asynq
- India DPDP Rules 2025 phased timeline (PIB release of 17 November 2025, and law-firm summaries)
- Serper pricing (serper.dev, packs and free credits)

* LinkedIn: User Agreement ("Dos and Don'ts") and the "Prohibited software and extensions" help page
* GitHub: Acceptable Use Policies (restrictions on using information from the service)
