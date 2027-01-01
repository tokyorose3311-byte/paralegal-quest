#!/usr/bin/env python3
"""Generate the crawlable marketing site for playparalegalquest.com.

Output goes to marketing/ (static HTML, copied into build/web by netlify/build.sh).
The Flutter game itself is served from /app/ — everything here is plain HTML so
search engines can read it.

Usage: python3 scripts/build_site.py
"""
import os
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "marketing"
SITE = "https://playparalegalquest.com"
TODAY = "2026-12-02"
EMAIL = "questforwondersbooks@gmail.com"

# ---------------------------------------------------------------- helpers


def slug_to_path(slug):
    if not slug:
        return "index.html"
    if slug.endswith("/"):
        return slug + "index.html"
    return slug


def doc(slug, title, desc, body, schema=None, og_type="website", noindex=False):
    # keep prose sections left-aligned with the rest of the page
    import re as _re
    body = _re.sub(r'<section class="wrap prose">(.*?)</section>',
                   r'<section class="wrap"><div class="prose">\1</div></section>',
                   body, flags=_re.S)
    body = _re.sub(r'<section class="wrap hero">', '<section class="hero wrap">', body)
    url = f"{SITE}/{slug}" if slug else f"{SITE}/"
    robots = "noindex,follow" if noindex else "index,follow"
    schema_html = ""
    for block in schema or []:
        import json
        schema_html += (
            '\n<script type="application/ld+json">'
            + json.dumps(block, separators=(",", ":"))
            + "</script>"
        )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
<meta name="google-site-verification" content="yDVHJjbdyVsQuI2_1u8XOvxOWJct_iFHxV0k83wrKS8">
<link rel="canonical" href="{url}">
<meta property="og:site_name" content="Paralegal Quest">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/icons/Icon-512.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{SITE}/icons/Icon-512.png">
<link rel="icon" href="/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/icons/Icon-192.png">
<link rel="stylesheet" href="/assets/site.css">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"Organization","name":"Paralegal Quest","url":"{SITE}/","logo":"{SITE}/icons/Icon-512.png","email":"{EMAIL}"}}</script>{schema_html}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="header-inner">
    <a class="brand" href="/"><span class="brand-mark">PQ</span> Paralegal Quest</a>
    <nav class="site-nav" aria-label="Main">
      <a href="/practice-areas/">Practice areas</a>
      <a href="/free-practice-questions/">Free questions</a>
      <a href="/pricing/">Pricing</a>
      <a href="/how-it-works/">How it works</a>
      <a href="/blog/">Blog</a>
    </nav>
    <a class="btn btn-primary header-cta" href="/app/">Play free</a>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div>
        <a class="brand" href="/"><span class="brand-mark">PQ</span> Paralegal Quest</a>
        <p style="margin-top:12px;max-width:34ch">Staged, game-style practice for paralegal students and the programs that teach them.</p>
      </div>
      <div>
        <h4>Learn</h4>
        <ul>
          <li><a href="/practice-areas/">All practice areas</a></li>
          <li><a href="/free-practice-questions/">Free practice questions</a></li>
          <li><a href="/free-practice-questions/hearsay/">Hearsay explained</a></li>
          <li><a href="/free-practice-questions/jurisdiction/">Jurisdiction explained</a></li>
          <li><a href="/free-practice-questions/burden-of-proof/">Burden of proof</a></li>
        </ul>
      </div>
      <div>
        <h4>Program</h4>
        <ul>
          <li><a href="/pricing/">Pricing</a></li>
          <li><a href="/pricing/">Classroom licenses</a></li>
          <li><a href="/how-it-works/">How it works</a></li>
          <li><a href="/blog/">Study guides</a></li>
          <li><a href="/faq/">FAQ</a></li>
          <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
        </ul>
      </div>
    </div>
    <div class="legal">
      <p>Paralegal Quest is an independent study tool for educational use. It is not legal advice, and it is not affiliated with or endorsed by NALA, any state bar, or any certifying body. Questions reflect general U.S. principles; rules vary by state and by jurisdiction — always verify against the rules that govern your exam and your state.</p>
      <p>© 2026 Paralegal Quest. <a href="/privacy-policy.html">Privacy policy</a>.</p>
    </div>
  </div>
</footer>
</body>
</html>
"""


def card(href, title, text, cta="Explore"):
    return f"""<div class="card"><h3><a href="{href}">{title}</a></h3><p>{text}</p><p class="more">→ {cta}</p></div>"""


def qa(question, choices, correct_index, explanation):
    items = "".join(f"<li>{c}</li>" for c in choices)
    return f"""<div class="qa">
<p class="q">{question}</p>
<ol type="A">{items}</ol>
<p class="answer"><strong>Answer: {'ABCD'[correct_index]}.</strong> {explanation}</p>
</div>"""


def crumbs(items):
    links = []
    for i, (label, href) in enumerate(items):
        if href:
            links.append(f'<a href="{href}">{label}</a>')
        else:
            links.append(label)
    inner = " / ".join(links)
    return f'<div class="wrap crumbs">{inner}</div>'


def breadcrumb_schema(items):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": label,
             "item": f"{SITE}{href}" if href else f"{SITE}/"}
            for i, (label, href) in enumerate(items)
        ],
    }


# ---------------------------------------------------------------- practice areas

AREAS = [
    {
        "slug": "civil-litigation",
        "name": "Civil Litigation",
        "short": "Pleadings, discovery, motions, trial and appeal — the full arc of a civil case.",
        "intro": "Civil litigation is the backbone of paralegal work: a dispute between two private parties, carried from the first pleading to judgment and sometimes to appeal. The questions here track that arc, so you practice the sequence the way a real file moves — not as isolated trivia.",
        "topics": [
            "Jurisdiction, venue and the choice of forum",
            "Pleadings: complaint, answer, counterclaim, reply",
            "Service of process and proof of service",
            "Discovery devices: interrogatories, requests for production, requests for admission, depositions",
            "Motions practice, including motions to dismiss and summary judgment",
            "Trial preparation, exhibit lists and witness lists",
            "Post-trial motions and the appeals process",
        ],
        "stage_note": "Each question lands inside a stage of the case — pleadings, discovery, pre-trial motions, trial, post-trial — so the sequence becomes muscle memory.",
        "sample": (
            "A defendant believes the plaintiff's complaint does not state a claim on which relief can be granted. What is the standard pretrial response?",
            ["A motion for summary judgment", "A motion to dismiss for failure to state a claim", "A motion in limine", "A notice of appeal"],
            1,
            "A Rule 12(b)(6) motion to dismiss challenges the legal sufficiency of the complaint. Summary judgment comes later, after discovery, and asks whether the facts are genuinely in dispute. A motion in limine excludes evidence at trial; an appeal comes after judgment.",
        ),
        "related": ["federal-law", "court-procedures", "codes-and-rules"],
    },
    {
        "slug": "criminal-law",
        "name": "Criminal Law",
        "short": "Intake and custody, arraignment and bail, discovery, pleas, trial and sentencing.",
        "intro": "Criminal practice runs on deadlines: custody status, arraignment dates, speedy-trial clocks, discovery cutoffs. The question bank is staged the same way, beginning with the intake call and ending at sentencing.",
        "topics": [
            "Client intake, custody status and immediate deadlines",
            "Arraignment, bail and pretrial release",
            "Charging documents and probable cause",
            "Discovery and the prosecution's disclosure obligations",
            "Plea bargaining and plea colloquies",
            "Trial rights, jury selection and the rules of evidence",
            "Sentencing, presentence reports and post-conviction options",
        ],
        "stage_note": "Stages: intake and initial charges → arraignment and bail → pretrial discovery → plea bargaining → trial → sentencing.",
        "sample": (
            "During intake on a new criminal case, which piece of information is MOST urgent for a paralegal to confirm first?",
            ["The client's employment history", "Whether the client is currently in custody and any upcoming court dates", "The client's preferred plea", "The victim's contact information"],
            1,
            "Custody status and upcoming deadlines — an arraignment date above all — drive the urgency of everything else on the file. Employment history and plea preference matter, but they are not time-critical on day one.",
        ),
        "related": ["court-procedures", "codes-and-rules", "federal-law"],
    },
    {
        "slug": "family-law",
        "name": "Family Law",
        "short": "Intake, petition, financial disclosure, temporary orders, mediation and judgment.",
        "intro": "Family law files move fast and carry real consequences: service deadlines, temporary orders, mandatory disclosures. The staged format walks a divorce or custody matter from the first client interview to the final judgment.",
        "topics": [
            "Client intake and conflict checks",
            "Filing the petition and service of process",
            "Financial disclosures and discovery",
            "Temporary orders: support, custody, possession",
            "Mediation and settlement conferences",
            "Final judgment, decree terms and enforcement",
            "Community property versus equitable distribution (state-dependent)",
        ],
        "stage_note": "Stages: intake → filing the petition → discovery and financial disclosures → temporary orders → mediation → final judgment.",
        "sample": (
            "During an initial client interview for a divorce case, which piece of information is MOST critical for a paralegal to gather first?",
            ["The client's preferred settlement outcome", "The opposing party's attorney's name", "The client's social media passwords", "Whether the client has been served with any documents"],
            3,
            "Whether the client has already been served sets the response deadline and the urgency of the whole matter. Settlement goals matter, but they come after you know the clock is running.",
        ),
        "related": ["civil-litigation", "estate-law", "court-procedures"],
    },
    {
        "slug": "estate-law",
        "name": "Estate Law",
        "short": "Estate planning intake, wills, opening probate, administration and distribution.",
        "intro": "Estate work rewards precision: the wrong witness, the missing signature, the unfunded trust. The staged questions follow a matter from the planning interview through probate to closing the estate.",
        "topics": [
            "Estate planning intake: assets, debts, family relationships",
            "Wills: formalities, witnesses, self-proving affidavits",
            "Trusts and beneficiary designations",
            "Opening probate and letters testamentary",
            "Inventory, accounting and creditor claims",
            "Distribution of assets and closing the estate",
            "Intestacy and the state rules that differ",
        ],
        "stage_note": "Stages: intake and planning → will drafting and execution → opening probate → estate administration → distribution and trusts → closing the estate.",
        "sample": (
            "During estate planning intake, which piece of information is essential to gather first?",
            ["A full inventory of assets, debts, and family members", "The client's employer's name", "The client's social media accounts", "The client's favorite charity only"],
            0,
            "A complete picture of assets, debts and family relationships is the foundation of any estate plan — it determines whether a will is enough or whether trusts and beneficiary designations are needed.",
        ),
        "related": ["family-law", "civil-litigation", "codes-and-rules"],
    },
    {
        "slug": "consumer-law",
        "name": "Consumer Law",
        "short": "Debt collection, credit reporting, contracts, warranties and small claims.",
        "intro": "Consumer matters are deadline-driven and statute-specific: validation windows, dispute periods, warranty notice. These questions test the statutes a paralegal actually cites.",
        "topics": [
            "Fair Debt Collection Practices Act (FDCPA): validation notices and prohibited conduct",
            "Fair Credit Reporting Act (FCRA): disputes and reinvestigation",
            "Truth in Lending Act (TILA) disclosures",
            "Contracts, unconscionability and unfair trade practice statutes",
            "Warranties and the Magnuson-Moss Warranty Act",
            "Debt collection litigation and judgment defenses",
            "Small claims procedure",
        ],
        "stage_note": "Questions move from intake and demand letters through dispute and litigation.",
        "sample": (
            "Under the FDCPA, how long does a consumer have after receiving a validation notice to request validation of the debt?",
            ["15 days", "30 days", "60 days", "90 days"],
            1,
            "The consumer has 30 days after receipt of the validation notice. A timely written dispute requires the collector to pause collection until it verifies the debt.",
        ),
        "related": ["civil-litigation", "court-procedures", "federal-law"],
    },
    {
        "slug": "court-procedures",
        "name": "Court Procedures",
        "short": "Filing, service, docketing, calendaring, e-filing and courtroom practice.",
        "intro": "Most paralegal errors are procedural, not substantive: a missed filing deadline, a defective proof of service, the wrong local rule. This area drills the mechanics that keep a case alive.",
        "topics": [
            "Commencing an action: complaint, filing fees, summons",
            "Service of process and proof of service",
            "Docketing, calendaring and deadline calculation",
            "E-filing rules and document formatting",
            "Local rules, standing orders and judge-specific requirements",
            "Courtroom protocol and exhibit handling",
            "Continuances, scheduling orders and case management",
        ],
        "stage_note": "Each stage mirrors a point where procedure decides the outcome — filing, service, scheduling, hearing.",
        "sample": (
            "Which document commences a civil action in federal court?",
            ["A summons", "A motion for judgment", "A complaint", "A notice of appearance"],
            2,
            "A civil action begins when the plaintiff files a complaint. The summons is issued after filing and serves to notify the defendant; it does not start the case.",
        ),
        "related": ["civil-litigation", "codes-and-rules", "criminal-law"],
    },
    {
        "slug": "codes-and-rules",
        "name": "Codes & Rules",
        "short": "The CFR, Federal Register, FRCP, FRE, and the rules of professional conduct.",
        "intro": "Paralegals are expected to know where the rule lives. This area covers the difference between statutes, regulations and court rules, and the citation habits that follow from it.",
        "topics": [
            "Code of Federal Regulations (C.F.R.) and the Federal Register",
            "Federal Rules of Civil Procedure",
            "Federal Rules of Evidence",
            "Federal Rules of Criminal Procedure",
            "Model Rules of Professional Conduct and unauthorized practice of law",
            "State codes, local rules and their hierarchy",
            "Reading and citing authority correctly",
        ],
        "stage_note": "Questions build from where a rule is published to how it is applied and cited.",
        "sample": (
            "Codified rules issued by federal agencies are published in the:",
            ["Federal Register only", "United States Code", "Code of Federal Regulations (C.F.R.)", "Federal Rules of Evidence"],
            2,
            "Agency rules are first published in the Federal Register as proposed and final rules, then codified by subject in the Code of Federal Regulations. The U.S. Code holds statutes passed by Congress, not agency regulations.",
        ),
        "related": ["federal-law", "court-procedures", "civil-litigation"],
    },
    {
        "slug": "federal-law",
        "name": "Federal Law",
        "short": "The Constitution, federal statutes, jurisdiction and the federal–state divide.",
        "intro": "Federal practice questions test structure: who has power, over what, and which court hears it. Getting jurisdiction right is the difference between a case that proceeds and one that is dismissed.",
        "topics": [
            "Article III courts and the scope of federal jurisdiction",
            "Subject matter jurisdiction and diversity",
            "Personal jurisdiction and minimum contacts",
            "Federal question versus diversity cases",
            "Preemption and the Supremacy Clause",
            "Administrative agencies and judicial review",
            "Habeas corpus and federal collateral review",
        ],
        "stage_note": "Questions progress from the source of federal power through filing and review.",
        "sample": (
            "A court's authority to hear a particular type of case is called:",
            ["Personal jurisdiction", "Venue", "Subject matter jurisdiction", "Standing"],
            2,
            "Subject matter jurisdiction is the court's power over the kind of case — for example, federal question or diversity. Personal jurisdiction is power over the parties; venue is the proper geographic location.",
        ),
        "related": ["civil-litigation", "codes-and-rules", "court-procedures"],
    },
]


CIVIL_EXTRA = [
    ("After filing the complaint, how long does a plaintiff have to serve the defendant under the Federal Rules of Civil Procedure?",
     ["30 days", "60 days", "90 days", "One year"], 2,
     "Rule 4(m) gives 90 days after the complaint is filed. Miss it without good cause and the court may dismiss the action — usually without prejudice, but the clock has cost you months."),
    ("How many interrogatories may a party serve on another party without leave of court or a stipulation?",
     ["10", "25", "50", "Unlimited"], 1,
     "Rule 33(a)(1) caps interrogatories at 25, including subparts. Many states set a different number, which is why reading your jurisdiction's rule matters more than memorising the federal one."),
    ("A party is served with requests for admission and does not respond within 30 days. What is the consequence?",
     ["Nothing — responses are optional", "The requests are deemed admitted", "The court automatically sanctions the party", "The requests are withdrawn"], 1,
     "Under Rule 36(a)(3) the matter is admitted unless a written answer or objection arrives within 30 days. Deemed admissions are one of the quietest ways a case is lost."),
    ("What must the moving party show to win summary judgment?",
     ["That the facts are more likely true than not", "That there is no genuine dispute of material fact and the movant is entitled to judgment as a matter of law", "That the opposing party failed to answer", "That the evidence is clear and convincing"], 1,
     "Rule 56(a). Note what it is not: summary judgment is not a trial on the papers and not a credibility contest — if a material fact is genuinely disputed, the motion fails."),
    ("In a federal civil case, how long after entry of judgment does a party have to file a notice of appeal?",
     ["14 days", "30 days", "60 days", "90 days"], 1,
     "Federal Rule of Appellate Procedure 4(a)(1)(A): 30 days. When the United States is a party it is 60. The deadline is jurisdictional — late means no appeal, whatever the merits."),
]
CIVIL_PITFALLS = [
    "Treating venue as if it were jurisdiction. A court can have both kinds of jurisdiction and still be the wrong place to file; the remedy is transfer, not dismissal.",
    "Blowing the service window. The 90-day clock under Rule 4(m) runs from filing, not from when you got around to it.",
    "Confusing interrogatories with depositions — written questions answered under oath in writing, versus oral testimony taken live.",
    "Raising an argument for the first time at trial when it belonged in the summary judgment motion.",
]

CRIMINAL_EXTRA = [
    ("What is the primary purpose of an arraignment?",
     ["To set bail", "To inform the defendant of the charges and take a plea", "To conduct discovery", "To sentence the defendant"], 1,
     "The arraignment is where the charge is read, counsel is confirmed, and a plea is entered. Bail may be addressed at the same hearing, but it is not the purpose of it."),
    ("Which amendment protects against excessive bail?",
     ["Fourth", "Fifth", "Sixth", "Eighth"], 3,
     "The Eighth Amendment. It restricts excessive bail, excessive fines and cruel and unusual punishment — it does not create a right to affordable bail in every case."),
    ("Brady v. Maryland requires the prosecution to disclose:",
     ["All witness statements", "Evidence favourable to the defence that is material to guilt or punishment", "The defendant's prior record", "Only evidence the defence requests"], 1,
     "Brady covers exculpatory and impeaching evidence that is material. It is a duty to disclose, not a duty to hunt — but the prosecution is charged with what its own team knows."),
    ("Under the federal Speedy Trial Act, trial must generally begin within how many days of indictment or information?",
     ["30 days", "70 days", "120 days", "180 days"], 1,
     "70 days, subject to excluded periods. The Sixth Amendment right is separate and vaguer — the statute is the one with a number attached."),
    ("A presentence investigation report is prepared by:",
     ["The prosecutor", "The defence attorney", "A probation officer", "The judge's clerk"], 2,
     "Probation prepares the PSI: offence conduct, criminal history, and the guideline calculation the judge starts from. Defence objections to it are a paralegal's routine work."),
]
CRIMINAL_PITFALLS = [
    "Missing the deadlines that decide everything: custody status, the arraignment date, speedy-trial clocks.",
    "Assuming discovery works the same way it does in civil cases — the prosecution's constitutional disclosure duty has no civil equivalent.",
    "Treating bail as punishment. It is risk management: flight risk and danger to the community.",
    "Letting a client plead without a record that the plea was knowing and voluntary — the colloquy exists for exactly that reason.",
]


FAMILY_EXTRA = [
    ("What is the general term for the document that formally initiates a divorce case?",
     ["Motion to dismiss", "Summons", "Complaint", "Petition for dissolution"], 3,
     "Many states open a divorce with a Petition for Dissolution of Marriage; others use a Complaint for Divorce. Knowing which your state uses decides how the whole file is captioned."),
    ("Which document typically requires both parties to disclose income, assets, and debts?",
     ["Petition", "Financial affidavit or financial statement", "Custody evaluation", "Decree"], 1,
     "Financial affidavits are mandatory disclosure in most family cases. An incomplete one is one of the fastest ways to lose credibility with the court."),
    ("Temporary orders in a family law case are used to:",
     ["Replace the final judgment", "Address urgent issues such as custody, support and use of the home while the case is pending", "Seal the court record", "Finalise the divorce early"], 1,
     "Temporary orders set the rules for the months the case is open — who lives where, who pays what — and they are modifiable until final judgment."),
    ("What is the primary role of a mediator in a family law case?",
     ["File paperwork with the court", "Decide the outcome for the parties", "Represent one party's interests", "Facilitate agreement between the parties"], 3,
     "A mediator is a neutral who helps the parties reach their own agreement. A mediator who starts deciding has stopped mediating."),
    ("The final document that legally ends a marriage is generally called:",
     ["Petition for dissolution", "Financial affidavit", "Motion for temporary orders", "Decree of divorce or judgment of dissolution"], 3,
     "The decree (or judgment of dissolution) is the court's final order. Everything after it — enforcement, modification — starts from that document."),
]
FAMILY_PITFALLS = [
    "Missing service. Whether the other side has been served sets every deadline downstream.",
    "Treating temporary orders as permanent — they are interim and modifiable.",
    "Filing a financial affidavit that is incomplete or rounded; it is a sworn document.",
]

ESTATE_EXTRA = [
    ("For a will to be considered validly executed in most states, it generally must be:",
     ["Verbally recorded only", "Signed by the testator and witnessed according to state formalities", "Notarised but never signed", "Handwritten only, with no witnesses"], 1,
     "Signature plus the witnesses your state requires. A self-proving affidavit is common but separate — it proves the will, it does not execute it."),
    ("Probate is best described as:",
     ["A pre-death planning document", "A tax filing only", "A type of trust", "The court-supervised process of administering a deceased person's estate"], 3,
     "Probate is the court's oversight of the estate: proving the will, appointing the personal representative, and supervising distribution."),
    ("One of the executor's key duties during administration is to:",
     ["Sell all estate property regardless of the will's terms", "Inventory assets and pay valid debts and taxes before distribution", "Avoid contacting any creditors", "Distribute assets immediately before paying any debts"], 1,
     "Inventory first, then debts and taxes, then distribution. Reverse that order and the executor can be personally liable for the shortfall."),
    ("A living trust (revocable trust) is generally used to:",
     ["Automatically pay off all estate debts", "Apply only after the grantor's death", "Replace the need for a will in all cases", "Hold and manage assets during life and pass them outside probate at death"], 3,
     "The point of a revocable trust is control during life plus probate avoidance at death — not tax magic, and not a substitute for a will in every case."),
    ("Before an estate can be formally closed, the executor typically must:",
     ["Distribute assets with no documentation", "Avoid notifying beneficiaries", "Provide a final accounting showing all transactions", "Skip filing any final accounting"], 2,
     "A final accounting of income, expenses and distributions is what lets the court close the estate and release the executor."),
]
ESTATE_PITFALLS = [
    "Assuming a will avoids probate — it does not; a trust or beneficiary designations are what do that.",
    "Distributing before creditors are resolved.",
    "Missing the state variation: probate thresholds, community property, and will formalities all differ.",
]

CONSUMER_EXTRA = [
    ("Which federal agency is the primary enforcer of the Fair Debt Collection Practices Act?",
     ["The SEC", "The Federal Trade Commission", "The FCC", "The Department of Labour"], 1,
     "The FTC enforces the FDCPA; the CFPB also has authority over consumer finance. Neither one sues for the individual consumer — private actions are how most FDCPA claims are brought."),
    ("Under the Fair Credit Reporting Act, how long does a credit bureau generally have to investigate a dispute?",
     ["7 days", "30 days", "60 days", "90 days"], 1,
     "30 days in most cases (45 if the consumer provides additional information during the period). The bureau must then correct, verify, or delete the item."),
    ("The Truth in Lending Act is primarily concerned with:",
     ["Debt collection conduct", "Credit card fraud", "Disclosure of credit terms such as the APR and finance charge", "Warranty terms"], 2,
     "TILA is a disclosure statute: the lender must tell the borrower the real cost of credit, in a prescribed format, before they sign."),
    ("The Magnuson-Moss Warranty Act governs:",
     ["Debt collection", "Written warranties on consumer products", "Credit reporting", "Small claims procedure"], 1,
     "It sets the rules for written warranties — full versus limited — and allows a consumer to recover attorney's fees when a warranty is breached."),
    ("A debt collector may contact a consumer at work:",
     ["At any time", "Only if the employer permits it", "Only with a court order", "Never, under any circumstances"], 1,
     "The FDCPA bars contact at a place of employment if the collector knows the employer prohibits it — which is why a paralegal documents that call early."),
]
CONSUMER_PITFALLS = [
    "Missing the 30-day validation window — dispute in writing and in time, or the collector may assume the debt is valid.",
    "Treating every collector as covered; the FDCPA applies to third-party collectors, not to the original creditor in most cases.",
    "Quoting a state consumer statute without checking whether the client's state has one and what it adds.",
]

COURT_EXTRA = [
    ("Under the Federal Rules, who may serve process?",
     ["Any party to the case", "Any person at least 18 years old who is not a party", "Only a marshal", "The plaintiff's attorney"], 1,
     "Rule 4(c)(2): anyone 18 or older and not a party. That is why a paralegal cannot serve — they are part of the case team, even when they are not the named party."),
    ("A summons in a federal civil case must inform the defendant that they have how long to respond?",
     ["7 days", "21 days", "30 days", "60 days"], 1,
     "Rule 12(a)(1)(A)(i): 21 days after service, 60 if the defendant is outside the United States or is the United States itself."),
    ("Proof of service is typically established by:",
     ["A verbal statement in court", "An affidavit or certificate of service filed with the court", "The plaintiff's own notes", "A text message to the defendant"], 1,
     "Proof of service is a document — a signed affidavit or certificate — and without it the clock on the defendant's response may never start."),
    ("The single most important calendaring rule for a paralegal is to:",
     ["Calendar the hearing date only", "Calendar every deadline from the trigger event, with the counting method the rules require", "Rely on the court to remind the parties", "Calendar deadlines a week early and stop"], 1,
     "Deadlines run from events, not from dates on a list: service, entry of order, receipt of discovery. Count the way the rule counts — calendar days versus court days, and whether the trigger day counts."),
    ("A request to move a hearing to a later date is made by:",
     ["A phone call to the clerk", "A motion for a continuance", "A notice of appearance", "An amended complaint"], 1,
     "A continuance is a motion, and it usually needs to show good cause and the other side's position. Some judges require a proposed order with it."),
]
COURT_PITFALLS = [
    "Counting deadlines in calendar days when the rule says court days — or forgetting that the trigger day itself usually does not count.",
    "Filing without checking the judge's standing order; local rules decide formatting, page limits and courtesy copies.",
    "Assuming e-filing is acceptance — the filing is not complete until the confirmation is saved and docketed.",
]

CODES_EXTRA = [
    ("Statutes passed by Congress are codified in the:",
     ["Code of Federal Regulations", "United States Code", "Federal Register", "Model Rules"], 1,
     "The U.S. Code is the subject arrangement of statutes. The C.F.R. holds agency regulations; the Federal Register is the daily publication where rules are proposed and adopted."),
    ("Proposed and newly adopted federal agency rules are published first in the:",
     ["United States Code", "Federal Register", "Code of Federal Regulations", "Congressional Record"], 1,
     "The Federal Register is the daily journal. Once final, the rule is codified by subject in the C.F.R."),
    ("The Federal Rules of Civil Procedure govern:",
     ["Criminal prosecutions", "Civil actions in federal district courts", "State court procedure", "Administrative hearings"], 1,
     "The FRCP applies in federal civil practice. State courts have their own rules, often modelled on the federal ones but not identical."),
    ("The Model Rules of Professional Conduct are:",
     ["Binding federal law", "A model code that states adopt, often with changes", "A court's local rules", "A statute governing paralegals only"], 1,
     "The ABA Model Rules are a template. Your state's adopted version is what governs — and the comments often matter as much as the rule text."),
    ("A paralegal giving a client legal advice would most likely be:",
     ["Fine, if supervised", "Engaging in the unauthorised practice of law", "Protected by the First Amendment", "Allowed if the client asks"], 1,
     "Giving legal advice is the practice of law. A paralegal may explain procedure and relay advice the attorney has given — not substitute their own judgment."),
]
CODES_PITFALLS = [
    "Confusing the U.S. Code (statutes) with the C.F.R. (agency regulations). They cite differently and mean different things.",
    "Citing the Model Rules when your state has amended them.",
    "Quoting a rule without its subdivision — the exception usually lives in the subsection.",
]

FEDERAL_EXTRA = [
    ("Federal diversity jurisdiction generally requires:",
     ["Any two parties from different states", "Complete diversity and an amount in controversy over $75,000", "A federal question", "A state law claim only"], 1,
     "Complete diversity — no plaintiff shares a state with any defendant — plus more than $75,000. One shared state destroys diversity for the whole case."),
    ("A claim 'arises under' federal law when it is based on:",
     ["State common law", "The Constitution, a federal statute, or a treaty", "A local ordinance", "A contract between two companies"], 1,
     "Federal question jurisdiction under 28 U.S.C. § 1331. Whether the claim arises under federal law is judged from the plaintiff's well-pleaded complaint."),
    ("The Supremacy Clause means that:",
     ["States may ignore federal law they disagree with", "Federal law prevails over conflicting state law", "Federal courts hear all state cases", "Treaties have no effect on states"], 1,
     "Article VI: the Constitution, federal statutes and treaties are supreme. Preemption is the doctrine that follows from it."),
    ("A writ of habeas corpus is used to:",
     ["Compel a witness to testify", "Challenge the lawfulness of a person's detention", "Appeal a civil judgment", "Subpoena documents"], 1,
     "Habeas is a collateral attack on custody — not a direct appeal. Federal habeas for state prisoners runs through 28 U.S.C. § 2254."),
    ("To have standing in federal court, a plaintiff must show:",
     ["A financial interest in the outcome", "An injury in fact, fairly traceable to the defendant, that the court can redress", "That they are a US citizen", "That they notified the defendant first"], 1,
     "The three-part test. Congress can create standing by statute, but the constitutional core — injury, causation, redressability — cannot be waived."),
]
FEDERAL_PITFALLS = [
    "Assuming any federal issue makes a case federal; the well-pleaded complaint rule usually decides it.",
    "Forgetting that personal jurisdiction and subject matter jurisdiction are tested separately, and only one of them can be waived.",
    "Treating venue as a jurisdictional defect when it is usually curable by transfer.",
]

for _a in AREAS:
    _extra = {
        "family-law": (FAMILY_EXTRA, FAMILY_PITFALLS),
        "estate-law": (ESTATE_EXTRA, ESTATE_PITFALLS),
        "consumer-law": (CONSUMER_EXTRA, CONSUMER_PITFALLS),
        "court-procedures": (COURT_EXTRA, COURT_PITFALLS),
        "codes-and-rules": (CODES_EXTRA, CODES_PITFALLS),
        "federal-law": (FEDERAL_EXTRA, FEDERAL_PITFALLS),
    }
    if _a["slug"] in _extra:
        _a["more_questions"], _a["pitfalls"] = _extra[_a["slug"]]

for _a in AREAS:
    if _a["slug"] == "civil-litigation":
        _a["more_questions"] = CIVIL_EXTRA
        _a["pitfalls"] = CIVIL_PITFALLS
    if _a["slug"] == "criminal-law":
        _a["more_questions"] = CRIMINAL_EXTRA
        _a["pitfalls"] = CRIMINAL_PITFALLS

AREA_BY_SLUG = {a["slug"]: a for a in AREAS}


def area_page(a):
    topics = "".join(f"<li>{t}</li>" for t in a["topics"])
    rel = "".join(
        f'<li><a href="/practice-areas/{s}">{AREA_BY_SLUG[s]["name"]}</a></li>' for s in a["related"]
    ) + '<li><a href="/blog/ethics-questions-in-every-practice-area/">The ethics questions hidden in every practice area</a></li>' 
    q = a["sample"]
    more = a.get("more_questions", [])
    extra_questions = "".join(qa(*x) for x in more)
    pitfalls_html = ""
    if a.get("pitfalls"):
        items = "".join(f"<li>{x}</li>" for x in a["pitfalls"])
        pitfalls_html = f"<h2>Where students lose points</h2><ul>{items}</ul>"
    all_qs = [q] + more
    faq_schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": x[0],
             "acceptedAnswer": {"@type": "Answer",
                                "text": f"{x[1][x[2]]}. {x[3]}"}}
            for x in all_qs
        ],
    }
    body = f"""{crumbs([("Home", "/"), ("Practice areas", "/practice-areas/"), (a["name"], None)])}
<section class="wrap">
  <p class="eyebrow">Practice area</p>
  <h1>{a["name"]} practice questions</h1>
  <p class="lede">{a["intro"]}</p>
  <div class="hero-actions">
    <a class="btn btn-primary" href="/app/">Practice {a["name"].lower()} now</a>
    <a class="btn btn-ghost" href="/free-practice-questions/">See free questions</a>
  </div>
</section>

<section class="wrap prose">
  <h2>What this area covers</h2>
  <ul>{topics}</ul>
  <h2>How the questions are staged</h2>
  <p>{a["stage_note"]} You answer one question at a time, get the explanation immediately, and earn points toward your school's standing on the leaderboard.</p>
  <h2>Practice questions</h2>
  {qa(*q)}
  {extra_questions}
  {pitfalls_html}
</section>

<section class="wrap">
  <div class="cta-band">
    <h2>Practice {a["name"].lower()} in the game</h2>
    <p>Eight practice areas, staged cases and school leaderboards. Pilot access is $20, one time.</p>
    <a class="btn btn-primary" href="/pricing/">See pricing</a>
  </div>
</section>

<section class="wrap prose">
  <h2>Related practice areas</h2>
  <ul>{rel}</ul>
</section>"""
    desc = f"Six {a['name']} practice questions with explanations, the topics tested, and staged exam practice for paralegal students."
    return doc(
        f"practice-areas/{a['slug']}/",
        f"{a['name']} Practice Questions | Paralegal Quest",
        desc,
        body,
        schema=[breadcrumb_schema([("Home", "/"), ("Practice areas", "/practice-areas/"), (a["name"], f"/practice-areas/{a['slug']}/")])] + ([faq_schema] if more else []),
        og_type="article",
    )


# ---------------------------------------------------------------- guides

GUIDES = [
    {
        "slug": "hearsay",
        "h1": "The hearsay rule (FRE 801), what it excludes, and how to object",
        "card": "Hearsay and FRE 801",
        "crumb": "Hearsay",
        "title": "FRE 801 Hearsay Rule: Definition, Exclusions, Objections",
        "desc": "What FRE 801 defines as hearsay, the 801(d) statements that are not hearsay, party admissions, and how to make a hearsay objection, with practice questions.",
        "intro": "FRE 801 defines hearsay as an out-of-court statement offered to prove the truth of what it asserts. Rule 801(d) then declares two categories not hearsay at all — the declarant's own prior statements and an opposing party's statements — which is why \"the defendant said it himself\" rarely draws a successful objection.",
        "sections": [
            ("The rule in three lines", "<p><strong>Rule 801(a)–(c)</strong> builds hearsay out of three parts. A <em>statement</em> is an oral or written assertion, or nonverbal conduct the person intended as an assertion. The <em>declarant</em> is the person who made it. Hearsay is that statement, made outside the current hearing, offered <strong>to prove the truth of the matter it asserts</strong>.</p><p>Rule 802 then does the work: hearsay is inadmissible unless a statute, the rules themselves, or a constitutional principle says otherwise. So the analysis is always definition first, exclusion second, exception third.</p>"),
            ("What is not hearsay: Rule 801(d)", "<p>Rule 801(d) is where exams set their traps, because it is <em>not</em> a list of exceptions. These statements are declared not hearsay, so the hearsay question never arises.</p><h3>Prior statements by the declarant — 801(d)(1)</h3><ul><li><strong>Prior inconsistent statement</strong>, but only if given under oath at a trial, hearing or other proceeding.</li><li><strong>Prior consistent statement</strong>, offered to rebut a claim of recent fabrication or improper influence.</li><li><strong>Statement of identification</strong> of a person after perceiving them.</li></ul><h3>Opposing party statements — 801(d)(2)</h3><ul><li>Made by the party in an individual or representative capacity.</li><li>Adopted by the party — silence, use of the statement, or assent.</li><li>Made by someone the party authorized to speak on the subject.</li><li>Made by an agent or employee on a matter within the scope of the relationship while it existed.</li><li>Made by a co-conspirator during and in furtherance of the conspiracy.</li></ul>"),
            ("Party admissions, in detail", "<p>The phrase \"party admission\" is the old name for 801(d)(2), and it causes two mistakes. First, the statement does not have to be against the party's interest at the time it was made — a party's own helpful-sounding remark can still be an opposing party statement. Second, it has to be offered <em>against</em> that party; the same words offered by the party who said them are ordinary hearsay if offered for their truth.</p><p>The common exam scenarios are a supervisor's statement about a company policy offered against the company (employee agent, matter within scope), a defendant's admission to a police officer offered by the plaintiff, and a statement a party adopted by staying silent when accused in circumstances where a denial was expected.</p>"),
            ("Making and meeting a hearsay objection", "<p>The objection has to come when the evidence is offered, and it has to name the ground: \"Objection, hearsay.\" A general objection that never mentions hearsay can be treated as waived on appeal. The proponent then has the burden to show the statement is not hearsay, or falls inside an exclusion or exception — the judge does not go looking for one.</p><ul><li><strong>Non-hearsay purpose.</strong> The most common way a hearsay objection is defeated: the statement is offered to prove it was said, not that it was true — notice, effect on the listener, a verbal act that creates a legal relationship, or impeachment.</li><li><strong>Multiple layers.</strong> If a statement contains another statement, each layer needs its own basis (Rule 805) — a business record full of gossip is still hearsay inside hearsay.</li><li><strong>Conditional relevance.</strong> A co-conspirator statement needs evidence of the conspiracy, and the judge may admit it subject to later proof (Rule 104(b)).</li><li><strong>Balancing.</strong> Even a statement that clears every hearsay hurdle can be excluded under Rule 403, and a statement admitted for a limited purpose usually draws a limiting instruction under Rule 105.</li></ul>"),
            ("The exceptions that come up most", "<p>Rule 803 applies whether or not the declarant is available: present sense impression, excited utterance, then-existing condition, statements for medical diagnosis or treatment, recorded recollection, business records, public records, and the residual exception in Rule 807.</p><p>Rule 804 applies only when the declarant is unavailable: former testimony, a dying declaration in a homicide case, and statements against interest — which are narrower than party admissions, because they require that the statement was against the declarant's interest when made.</p>"),
            ("How the exam asks it", "<p>Most questions give you a scenario and ask whether a statement is admissible. Work in order: Is it a statement? Was it made out of court? Is it offered for its truth? Is the declarant the opposing party? Only then do you look for an exception. Answering the exception question first is how candidates talk themselves into the wrong choice.</p>"),
        ],
        "questions": [
            ("Hearsay is generally defined as:", ["Any spoken testimony", "An out-of-court statement offered to prove the truth of what it asserts", "Any statement by a witness who is not present", "A statement made under oath"], 1, "The definition turns on three elements: a statement, made outside the current proceeding, offered for its truth."),
            ("A plaintiff offers a bystander's statement, 'The light was red,' to prove the light was red. The statement is:", ["Not hearsay, because it describes an event", "Hearsay, because it is offered for its truth", "Inadmissible under the best evidence rule", "An opposing party statement"], 1, "It is an out-of-court assertion offered to prove exactly what it asserts — hearsay, unless an exception applies (a present sense impression would be the likely candidate)."),
            ("A defendant's own statement, offered against him by the plaintiff, is:", ["Hearsay, but admissible under an exception", "Not hearsay — an opposing party statement", "Inadmissible unless the defendant testifies", "Admissible only if recorded"], 1, "Rule 801(d)(2) defines an opposing party's statement as not hearsay. It is not an exception; it is outside the definition."),
            ("An employee's statement about a matter within her job is offered against her employer. It is:", ["Inadmissible hearsay", "Not hearsay, if made while the relationship existed and on a matter within its scope", "Admissible only if the employee testifies", "Admissible only as a business record"], 1, "Rule 801(d)(2)(D) covers a statement by an agent or employee on a matter within the scope of the relationship while it existed."),
            ("Which is the strongest example of an excited utterance?", ["A witness's written statement given a week later", "A caller telling the 911 operator, 'He just ran out the back door!'", "A neighbor's opinion about who was at fault", "A police report summary of the incident"], 1, "The statement is made while still under the stress of the startling event — the core of the excited-utterance exception."),
            ("A hospital record noting the patient's reported symptoms, made for treatment, is typically admissible as:", ["A business record only", "A statement for medical diagnosis or treatment", "Hearsay with no exception", "An opposing party statement"], 1, "Statements made to obtain medical diagnosis or treatment are excepted, and the record may also qualify as a business record."),
            ("Opposing counsel offers a witness's out-of-court statement to show that the listener was warned, not that the warning was true. The hearsay objection is:", ["Sustained, because the declarant is not present", "Sustained, because warnings are always hearsay", "Overruled, because the statement is offered for its effect on the listener", "Overruled, because the statement is an opposing party admission"], 2, "Offered to prove the listener heard and understood it — not for its truth — the statement is outside the definition of hearsay."),
        ],
        "related": [("Burden of proof and the standards that apply", "/free-practice-questions/burden-of-proof"), ("Jurisdiction", "/free-practice-questions/jurisdiction"), ("Codes & Rules practice", "/practice-areas/codes-and-rules"), ("Hearsay exceptions, ranked by how often they are tested", "/blog/hearsay-exceptions-ranked/")],
    },
    {
        "slug": "jurisdiction",
        "h1": "The difference between subject matter and personal jurisdiction",
        "card": "Subject matter vs personal jurisdiction",
        "crumb": "Jurisdiction",
        "title": "Subject Matter vs Personal Jurisdiction: The Difference",
        "desc": "Subject matter jurisdiction is power over the kind of case and personal jurisdiction over the parties — the difference, how venue fits, with practice questions.",
        "intro": "Subject matter jurisdiction is a court's power over the kind of case; personal jurisdiction is its power over the parties. That is the whole difference, and the exam tests it by handing you a scenario where one exists and the other does not.",
        "sections": [
            ("The difference in one table", """<p>Everything else follows from these two columns.</p>
<table>
  <thead><tr><th>&nbsp;</th><th>Subject matter jurisdiction</th><th>Personal jurisdiction</th></tr></thead>
  <tbody>
    <tr><th>What it is</th><td>Power over the <strong>kind of case</strong></td><td>Power over the <strong>parties</strong></td></tr>
    <tr><th>Where it comes from</th><td>Article III for federal courts — federal question, diversity, or a specific grant; state constitutions and statutes for state courts</td><td>Residence, service inside the forum, consent, or minimum contacts that make the exercise fair</td></tr>
    <tr><th>Can it be waived?</th><td>No. Consent cannot create it, and a judgment without it is void</td><td>Yes — appearing and litigating without objecting waives it</td></tr>
    <tr><th>Who can raise it</th><td>The court itself, at any point, or any party</td><td>The defendant, and only in the first response</td></tr>
    <tr><th>Typical exam trap</th><td>Believing a state court cannot hear a federal claim — it usually can</td><td>An out-of-state defendant with a single thin contact with the forum</td></tr>
  </tbody>
</table>"""),
            ("Subject matter jurisdiction", "<p>The court's authority over the <strong>type of case</strong>. Because it is a limit on the court's own power, it cannot be waived or consented to, and it can be raised at any time — including on appeal, by a party who never objected, or by the judge on her own motion. A judgment entered without it is void.</p><p>State courts have general subject matter jurisdiction: they hear state claims, and they also hear federal claims unless Congress has given exclusive jurisdiction to the federal courts. Federal courts are the limited ones — Article III, and then a statute, usually federal question or diversity. Diversity requires complete diversity of citizenship between the opposing parties and an amount in controversy above $75,000.</p>"),
            ("Personal jurisdiction", "<p>The court's authority over the <strong>parties</strong>. It comes from residence or domicile, service of process inside the forum, consent (including a forum-selection clause), or minimum contacts — purposeful availment of the forum such that jurisdiction is fair and reasonable, the test from <em>International Shoe</em>.</p><p><strong>General</strong> jurisdiction means the defendant can be sued there on any claim: it is \"at home\" in the forum, which for a corporation normally means its place of incorporation or principal place of business. <strong>Specific</strong> jurisdiction is claim-linked: the suit must arise out of or relate to the defendant's contacts with the forum. An out-of-state driver who causes a crash on a Texas highway can be sued in Texas over that crash — not over anything else.</p><p>Because it protects the defendant rather than the court, personal jurisdiction is waivable. A defendant who appears and litigates without objecting has consented to it, which is the single most tested consequence of the distinction.</p>"),
            ("Venue is not jurisdiction", "<p>Venue is the proper <strong>geographic location</strong> — which district within a court system hears the case. A court can have both kinds of jurisdiction and still be the wrong venue. The remedy is a motion to transfer under 28 U.S.C. § 1404, not dismissal: nothing is wrong with the court's power, only with where the case landed.</p>"),
            ("Appellate jurisdiction", "<p>The authority of a higher court to <strong>review</strong> a lower court's decision. It is usually limited to final judgments, with narrow interlocutory exceptions such as injunctions and certified questions. Appellate courts have no original jurisdiction over the facts — they review the record.</p>"),
            ("How the exam asks it", "<p>The questions are almost always dressed as a scenario, and the fastest route is to ask which power is missing. If the court is the wrong <em>kind</em> of court — a federal court hearing a state-law claim with no diversity, say — the answer is subject matter jurisdiction, and the objection can never be waived. If the problem is that the defendant has nothing to do with the state, it is personal jurisdiction, and you must check whether the defendant objected in time.</p>"),
        ],
        "questions": [
            ("A court's authority to hear a particular type of case is called:", ["Personal jurisdiction", "Venue", "Subject matter jurisdiction", "Standing"], 2, "Subject matter jurisdiction is power over the kind of case. Personal jurisdiction is power over the parties; venue is location."),
            ("A court's authority over the specific people involved in a lawsuit is called:", ["Subject matter jurisdiction", "Personal jurisdiction", "Appellate jurisdiction", "Removal"], 1, "Personal jurisdiction is power over the parties — obtained through residence, service, consent or minimum contacts."),
            ("A defendant appears and litigates without ever objecting to personal jurisdiction. The objection is:", ["Preserved for appeal", "Waived", "Automatically granted", "Converted into a venue challenge"], 1, "Personal jurisdiction is waivable. Subject matter jurisdiction is the one that is not."),
            ("Which defect can be raised for the first time on appeal?", ["Lack of personal jurisdiction", "Improper venue", "Lack of subject matter jurisdiction", "Failure to join a party"], 2, "Subject matter jurisdiction is never waived — the court can raise it at any time, and a judgment without it is void."),
            ("Diversity jurisdiction in federal court requires:", ["Any disagreement between the parties", "Complete diversity of citizenship and more than $75,000 in controversy", "A federal statute creating the claim", "That the defendant consents"], 1, "Both elements are required: complete diversity between opposing parties, and an amount in controversy above the statutory threshold."),
            ("A federal court in the wrong district for a properly filed case should typically:", ["Dismiss for lack of subject matter jurisdiction", "Transfer venue", "Remand to state court", "Dismiss for lack of personal jurisdiction"], 1, "Wrong venue is cured by transfer, not dismissal — jurisdiction itself is intact."),
            ("A corporation is generally \"at home\", for general personal jurisdiction, where it is:", ["Registered to do business anywhere in the country", "Incorporated or has its principal place of business", "Suable on any claim arising from any contact", "Named in any pending federal action"], 1, "General jurisdiction over a corporation normally lies where it is incorporated or has its principal place of business — not merely wherever it does business."),
        ],
        "related": [("Hearsay", "/free-practice-questions/hearsay"), ("Burden of proof", "/free-practice-questions/burden-of-proof"), ("Federal law practice", "/practice-areas/federal-law"), ("State rules that trip up CP exam candidates", "/blog/state-rules-that-trip-up-candidates/")],
    },
    {
        "slug": "burden-of-proof",
        "h1": "Burden of proof, explained — with practice questions",
        "title": "Burden of Proof Standards — Practice Questions",
        "desc": "Preponderance, clear and convincing, beyond a reasonable doubt: what each standard means and five practice questions with explanations.",
        "intro": "Three standards, one ladder. Most exam questions are not asking you to define the phrase — they are asking you to match the standard to the kind of case.",
        "sections": [
            ("Preponderance of the evidence", "<p>The civil default: more likely true than not — a feather on the scale, anything over 50 percent. Used for most civil claims, including negligence and breach of contract.</p>"),
            ("Clear and convincing evidence", "<p>Higher than preponderance, lower than beyond a reasonable doubt. It requires a firm belief that the claim is true. Used where the stakes are elevated: fraud, termination of parental rights, some will contests and punitive damages.</p>"),
            ("Beyond a reasonable doubt", "<p>The criminal standard. Not certainty — but proof so convincing that no reasonable doubt remains. It applies to every element the prosecution must prove.</p>"),
            ("Who carries it", "<p>The party bringing the claim carries the burden of persuasion: the plaintiff in a civil case, the prosecution in a criminal case. The burden of <em>production</em> — the duty to come forward with evidence — can shift during trial, which is a different thing from the burden of persuasion and a common exam distinction.</p>"),
        ],
        "questions": [
            ("In most civil cases, the plaintiff must prove the claim by a:", ["Preponderance of the evidence", "Clear and convincing standard", "Reasonable doubt standard", "Prima facie showing only"], 0, "Preponderance — more likely than not — is the default civil standard."),
            ("Beyond a reasonable doubt applies to:", ["All civil claims", "Criminal cases", "Administrative hearings", "Small claims"], 1, "It is the criminal standard, applied to each element the prosecution must prove."),
            ("A petition to terminate parental rights generally requires:", ["Preponderance of the evidence", "Clear and convincing evidence", "Beyond a reasonable doubt", "No evidentiary standard"], 1, "Because of the fundamental liberty interest involved, the standard is clear and convincing evidence."),
            ("The burden of production is best described as:", ["The duty to persuade the factfinder", "The duty to come forward with evidence", "The duty to file a responsive pleading", "The duty to pay filing fees"], 1, "Production is about putting evidence forward; persuasion is about convincing the factfinder at the end."),
            ("The party who bears the burden of persuasion in a civil case is generally the:", ["Defendant", "Plaintiff", "Judge", "Jury"], 1, "The party bringing the claim carries the burden of persuading the factfinder."),
        ],
        "related": [("Hearsay", "/free-practice-questions/hearsay"), ("Jurisdiction", "/free-practice-questions/jurisdiction"), ("Civil litigation practice", "/practice-areas/civil-litigation"), ("What is actually on the CP exam, section by section", "/blog/what-is-on-the-cp-exam/")],
    },
]

GUIDE_BY_SLUG = {g["slug"]: g for g in GUIDES}


def guide_page(g):
    secs = "".join(f"<h2>{h}</h2>{b}" for h, b in g["sections"])
    questions = "".join(qa(*q) for q in g["questions"])
    rel = "".join(f'<li><a href="{href}">{label}</a></li>' for label, href in g["related"])
    body = f"""{crumbs([("Home", "/"), ("Free practice questions", "/free-practice-questions/"), (g.get("crumb") or g["h1"].split(",")[0], None)])}
<section class="wrap">
  <p class="eyebrow">Free study guide</p>
  <h1>{g["h1"]}</h1>
  <p class="lede">{g["intro"]}</p>
</section>

<section class="wrap prose">
  {secs}
  <h2>Practice questions</h2>
  <p>Answer first, then read the explanation. That order is what makes the repetition stick.</p>
  {questions}
</section>

<section class="wrap">
  <div class="cta-band">
    <h2>Want the full staged bank?</h2>
    <p>Paralegal Quest runs these topics as a staged case with points, explanations and school leaderboards.</p>
    <a class="btn btn-primary" href="/pricing/">See pricing</a>
  </div>
</section>

<section class="wrap prose">
  <h2>Keep going</h2>
  <ul>{rel}</ul>
</section>"""
    faq_schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q[0],
             "acceptedAnswer": {"@type": "Answer", "text": f"{q[1][q[2]]}. {q[3]}"}}
            for q in g["questions"]
        ],
    }
    return doc(
        f"free-practice-questions/{g['slug']}/",
        g["title"], g["desc"], body,
        schema=[faq_schema, breadcrumb_schema([("Home", "/"), ("Free practice questions", "/free-practice-questions/"), (g.get("crumb") or g["h1"].split(",")[0], f"/free-practice-questions/{g['slug']}.html")])],
        og_type="article",
    )


# ---------------------------------------------------------------- pages

def home_page():
    areas = "".join(card(f"/practice-areas/{a['slug']}/", a["name"], a["short"], "Practice this area") for a in AREAS)
    guides = "".join(card(f"/free-practice-questions/{g['slug']}/", g.get("card") or g["h1"].split(" — ")[0], g["desc"][:110].rsplit(" ", 1)[0] + "…", "Read and practice") for g in GUIDES)
    body = f"""<section class="hero wrap">
  <p class="eyebrow">Paralegal exam prep</p>
  <h1>Paralegal exam practice that plays like a game</h1>
  <p class="lede">Paralegal Quest turns certification study into a case you work through stage by stage — intake, discovery, trial — one question at a time. Eight practice areas, an explanation after every answer, and leaderboards that make the repetition stick.</p>
  <div class="hero-actions">
    <a class="btn btn-primary" href="/app/">Start the $20 pilot</a>
    <a class="btn btn-ghost" href="/free-practice-questions/">Try free questions</a>
  </div>
  <p class="fineprint">One-time $20 for pilot access. Classroom licenses for paralegal programs. No subscription.</p>
</section>

<section class="wrap">
  <h2>How it works</h2>
  <div class="steps">
    <div class="step"><h3>Pick a practice area</h3><p>Civil litigation, criminal, family, estate, consumer, court procedures, codes and rules, or federal law.</p></div>
    <div class="step"><h3>Work the case, stage by stage</h3><p>Each area is a staged matter — intake, filing, discovery, trial — so questions arrive in the order real work does.</p></div>
    <div class="step"><h3>Answer, then read why</h3><p>Every question carries an explanation. Get it wrong and you learn the rule; get it right and you learn why you were right.</p></div>
    <div class="step"><h3>Climb the board</h3><p>Points, individual standings and school leaderboards — the accountability that turns a study session into a habit.</p></div>
  </div>
</section>

<section class="wrap">
  <h2>Eight practice areas</h2>
  <p class="sub">The topics that show up on the NALA-style knowledge and skills sections, plus the coursework that precedes them.</p>
  <div class="grid">{areas}</div>
</section>

<section class="wrap">
  <h2>Free practice questions, with the reasoning</h2>
  <p class="sub">Read the guide, answer the questions, check the explanation. No account needed.</p>
  <div class="grid">{guides}</div>
</section>

<section class="wrap">
  <div class="cta-band">
    <h2>For paralegal programs</h2>
    <p>Classroom licenses give every student a code, instructors a question editor, and the program a school standing on the leaderboard.</p>
    <a class="btn btn-primary" href="/pricing/">See classroom licenses</a>
  </div>
</section>

<section class="wrap prose">
  <h2>Questions, answered</h2>
  <p><strong>Is this a certification?</strong> No. Paralegal Quest is practice — study material for exams and coursework, not a credential.</p>
  <p><strong>How much does it cost?</strong> Individual pilot access is $20, one time. Classroom licenses are arranged per program.</p>
  <p><strong>Is the content state-specific?</strong> Questions reflect general U.S. principles with a state-variation disclaimer where it matters. Always check your own jurisdiction.</p>
  <p><a href="/faq/">More questions →</a></p>
</section>"""
    schema = [
        {"@context": "https://schema.org", "@type": "WebSite", "name": "Paralegal Quest", "url": f"{SITE}/"},
        {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Paralegal Quest",
         "applicationCategory": "EducationalApplication", "operatingSystem": "Web",
         "url": f"{SITE}/", "description": "Game-style staged practice questions for paralegal students across eight practice areas.",
         "offers": {"@type": "Offer", "price": "20.00", "priceCurrency": "USD", "description": "Individual pilot access"}},
    ]
    return doc("", "Paralegal Quest — Exam Practice That Plays Like a Game",
               "Staged, game-style practice for the paralegal certification exam: eight practice areas, instant explanations, points and school leaderboards. Pilot access $20.",
               body, schema=schema)


def areas_hub():
    cards = "".join(card(f"/practice-areas/{a['slug']}/", a["name"], a["short"], "Practice questions") for a in AREAS)
    body = f"""{crumbs([("Home", "/"), ("Practice areas", None)])}
<section class="wrap">
  <p class="eyebrow">Practice areas</p>
  <h1>Eight practice areas, one staged case each</h1>
  <p class="lede">Every area runs like a matter: the questions arrive in the order the work does. Pick the one you are studying and start at intake.</p>
</section>
<section class="wrap"><div class="grid">{cards}</div></section>
<section class="wrap prose">
  <h2>Why staged instead of shuffled</h2>
  <p>Random flashcards test recall in a vacuum. A staged case tests recall <em>and</em> sequence — the thing that separates a paralegal who knows the rules from one who can run a file. Each stage has its own questions, its own explanation after every answer, and its own points.</p>
  <h2>Not sure where to start?</h2>
  <p>Begin with <a href="/practice-areas/civil-litigation">civil litigation</a> — it touches the most areas of practice — or take the <a href="/free-practice-questions/">free questions</a> first to see the format.</p>
  <h2>Study guides</h2>
  <ul>
    <li><a href="/blog/contracts-and-torts-vocabulary-students-confuse/">Contracts and torts vocabulary students confuse</a></li>
    <li><a href="/blog/ethics-questions-in-every-practice-area/">The ethics questions hidden in every practice area</a></li>
    <li><a href="/blog/hearsay-exceptions-ranked/">Hearsay exceptions, ranked by how often they are tested</a></li>
    <li><a href="/blog/what-is-on-the-cp-exam/">What is actually on the CP exam, section by section</a></li>
  </ul>
</section>"""
    return doc("practice-areas/", "Paralegal Practice Areas — Civil, Criminal, Family & More",
               "Eight staged practice areas for paralegal exam prep: civil litigation, criminal, family, estate, consumer, court procedures, codes and rules, and federal law.",
               body, schema=[breadcrumb_schema([("Home", "/"), ("Practice areas", "/practice-areas/")])])


def questions_hub():
    cards = "".join(card(f"/free-practice-questions/{g['slug']}/", g.get("card") or g["h1"].split(" — ")[0], g["desc"][:110].rsplit(" ", 1)[0] + "…", "Read the guide") for g in GUIDES)
    body = f"""{crumbs([("Home", "/"), ("Free practice questions", None)])}
<section class="wrap">
  <p class="eyebrow">Free practice</p>
  <h1>Free paralegal practice questions, with explanations</h1>
  <p class="lede">Short guides on the concepts that get tested most, each followed by practice questions you can answer right here. No account, no email.</p>
</section>
<section class="wrap"><div class="grid">{cards}</div></section>
<section class="wrap prose">
  <h2>How to use these</h2>
  <ol>
    <li>Read the concept section once, without trying to memorise it.</li>
    <li>Answer all five questions before checking any answer.</li>
    <li>Read every explanation, including the ones you got right.</li>
    <li>Come back in two days and answer again — spaced repetition is the whole trick.</li>
  </ol>
  <div class="callout">These are samples. The full bank lives inside the game, staged by case and scored.</div>
</section>
<section class="wrap">
  <div class="cta-band">
    <h2>Ready for the full bank?</h2>
    <p>Pilot access is $20, one time, and covers all eight practice areas.</p>
    <a class="btn btn-primary" href="/pricing/">See pricing</a>
  </div>
</section>"""
    return doc("free-practice-questions/", "Free Paralegal Practice Questions with Explanations",
               "Free practice questions for paralegal students on hearsay, jurisdiction and burden of proof, each with a worked explanation. No account needed.",
               body, schema=[breadcrumb_schema([("Home", "/"), ("Free practice questions", "/free-practice-questions/")])])


def pricing_page():
    body = f"""{crumbs([("Home", "/"), ("Pricing", None)])}
<section class="wrap">
  <p class="eyebrow">Pricing</p>
  <h1>Simple pricing, no subscription</h1>
  <p class="lede">One price for individual study, one arrangement for programs. No monthly charge, no upsell ladder.</p>
</section>

<section class="wrap">
  <table>
    <thead><tr><th>&nbsp;</th><th>Individual pilot</th><th>Classroom license</th></tr></thead>
    <tbody>
      <tr><th>Price</th><td><strong>$20</strong>, one time</td><td>Per program — <a href="mailto:{EMAIL}">ask for a quote</a></td></tr>
      <tr><th>Who it is for</th><td>Students studying on their own</td><td>Paralegal programs and instructors</td></tr>
      <tr><th>Practice areas</th><td>All eight</td><td>All eight</td></tr>
      <tr><th>Staged questions and explanations</th><td>Included</td><td>Included</td></tr>
      <tr><th>Leaderboards</th><td>Individual and regional</td><td>School and classroom standings</td></tr>
      <tr><th>Student access codes</th><td>—</td><td>Included, one per student</td></tr>
      <tr><th>Question editor</th><td>—</td><td>Included — add your own questions</td></tr>
      <tr><th>Setup</th><td>Instant, by email code</td><td>Coordinated with your program</td></tr>
    </tbody>
  </table>
</section>

<section class="wrap prose">
  <h2>Individual pilot — $20</h2>
  <p>Pay once and get a pilot access code by email, then sign in and start. The pilot exists so students can use the full bank before their exam without committing to a subscription.</p>
  <p><a class="btn btn-primary" href="/app/">Start the pilot</a></p>
  <h2>Classroom license</h2>
  <p>Built for programs that want the whole cohort practicing together.</p>
  <ul>
    <li>A code per student — no per-seat billing surprises and no student cards on file.</li>
    <li>Class and school standings on the leaderboard, so the program competes, not just the individual.</li>
    <li>A question editor, with bulk upload, so a whole unit's questions can match your syllabus.</li>
    <li>Assign by unit before class, use the board as low-stakes weekly accountability, or set all eight areas as cumulative review before the exam.</li>
  </ul>
  <p>Email <a href="mailto:{EMAIL}">{EMAIL}</a> with your program name and roughly how many students you have, and we will send terms.</p>
  <h2>What we will not do</h2>
  <p>No auto-renewing subscription, no upsell to a "premium" tier of the same questions, and no selling your data. If the pilot is not right for you, tell us.</p>
</section>"""
    schema = [breadcrumb_schema([("Home", "/"), ("Pricing", "/pricing")]),
              {"@context": "https://schema.org", "@type": "Product", "name": "Paralegal Quest pilot access",
               "description": "One-time pilot access to staged paralegal exam practice across eight practice areas.",
               "image": [f"{SITE}/icons/Icon-512.png"],
               "brand": {"@type": "Brand", "name": "Paralegal Quest"},
               "offers": {"@type": "Offer", "price": "20.00", "priceCurrency": "USD",
                          "availability": "https://schema.org/InStock", "url": f"{SITE}/pricing/"}}]
    return doc("pricing/", "Pricing — $20 Pilot Access and Classroom Licenses",
               "Individual pilot access is $20, one time. Classroom licenses give paralegal programs student codes, school leaderboards and a question editor.",
               body, schema=schema)


def how_page():
    body = f"""{crumbs([("Home", "/"), ("How it works", None)])}
<section class="wrap">
  <p class="eyebrow">How it works</p>
  <h1>Study that behaves like a case file</h1>
  <p class="lede">Paralegal Quest is a browser game. You pick a practice area, work through its stages, answer one question at a time, and collect points for your school.</p>
</section>
<section class="wrap">
  <div class="steps">
    <div class="step"><h3>Choose a practice area</h3><p>Eight areas, each mapped to the topics tested on paralegal certification exams and coursework.</p></div>
    <div class="step"><h3>Enter the case</h3><p>Each area opens at intake and moves through filing, discovery, motions, trial and resolution.</p></div>
    <div class="step"><h3>Answer in turn</h3><p>Multiple choice, one question per turn, with the explanation shown immediately after you commit.</p></div>
    <div class="step"><h3>Score and compare</h3><p>Correct answers earn points. Individual, class and school leaderboards update as you play.</p></div>
  </div>
</section>
<section class="wrap prose">
  <h2>What "staged" actually means</h2>
  <p>A stage is a phase of a matter. In criminal law the bank runs intake and initial charges, arraignment and bail, pretrial discovery, plea bargaining, trial, then sentencing. In estate law it runs planning, will execution, opening probate, administration, distribution, then closing. Questions inside a stage assume the context of that stage — so you are not answering in a vacuum, you are answering at the point in the file where the question would really come up.</p>
  <h2>Points, and why they matter</h2>
  <p>Points are the accountability layer. A study guide you read once is forgotten by Thursday; a leaderboard you are two places from the top of is not. Individual standings are for solo students, school standings for programs.</p>
  <h2>What you need</h2>
  <p>A modern browser on a laptop, tablet or phone. Nothing to install. Sign-in is by account, and pilot access is unlocked with a code sent after purchase.</p>
  <div class="callout">Questions reflect general U.S. principles. Where rules vary by state, the explanation says so — always check your own jurisdiction.</div>
</section>
<section class="wrap"><div class="cta-band"><h2>See it for yourself</h2><p>Start with the free questions, then decide about the pilot.</p><a class="btn btn-primary" href="/free-practice-questions/">Try free questions</a></div></section>"""
    return doc("how-it-works/", "How It Works — Staged Cases, Points, Leaderboards",
               "How the game works: pick a practice area, work its stages from intake to resolution, answer one question at a time, and climb the school leaderboard.",
               body, schema=[breadcrumb_schema([("Home", "/"), ("How it works", "/how-it-works")])])


FAQS = [
    ("Is Paralegal Quest a certification?", "No. It is a study tool. Completing practice questions does not certify you, and we are not affiliated with NALA, any state bar, or any certifying body."),
    ("Which exam does it help with?", "It covers the topics that appear on the NALA-style certified paralegal knowledge and skills sections, plus the substantive areas in a typical paralegal program: civil litigation, criminal, family, estate, consumer, court procedures, codes and rules, and federal law."),
    ("How much does it cost?", "Individual pilot access is $20, one time. Classroom licenses are arranged per program through " + EMAIL + ". There is no subscription."),
    ("Do I need an account?", "Yes — an account keeps your progress and puts you on the leaderboard. Free practice questions on this site need no account."),
    ("Does it work on a phone?", "Yes. It runs in a modern browser on a laptop, tablet or phone with nothing to install."),
    ("Is the content state-specific?", "Questions reflect general U.S. principles, with disclaimers where state rules diverge — community property versus equitable distribution, probate thresholds, will formalities, and similar splits. Always verify against your own jurisdiction."),
    ("Can instructors add their own questions?", "Yes. Classroom licenses include an editor, and bulk uploads are supported so a whole unit can be added at once."),
    ("How do I get a classroom license?", "Email " + EMAIL + " with your program name, the course it supports, and roughly how many students you have per term."),
]


def faq_page():
    items = "".join(
        f'<h3>{q}</h3><p>{a}</p>' for q, a in FAQS
    )
    body = f"""{crumbs([("Home", "/"), ("FAQ", None)])}
<section class="wrap">
  <p class="eyebrow">FAQ</p>
  <h1>Paralegal exam prep questions, answered</h1>
  <p class="lede">The short version of everything students and instructors ask before starting.</p>
</section>
<section class="wrap prose">{items}
  <p>Still stuck? Email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</section>"""
    schema = [breadcrumb_schema([("Home", "/"), ("FAQ", "/faq")]),
              {"@context": "https://schema.org", "@type": "FAQPage",
               "mainEntity": [{"@type": "Question", "name": q,
                               "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQS]}]
    return doc("faq/", "Paralegal Exam Prep FAQ — Cost, Content and Classroom Licenses",
               "Answers to the common questions: what Paralegal Quest is, what it costs, which exam topics it covers, and how classroom licenses work.",
               body, schema=schema)


def notfound_page():
    body = f"""<section class="wrap hero">
  <p class="eyebrow">404</p>
  <h1>That page is not in the file</h1>
  <p class="lede">The link may be old, or the page may have moved. Here is where everything lives now.</p>
  <div class="hero-actions">
    <a class="btn btn-primary" href="/">Home</a>
    <a class="btn btn-ghost" href="/practice-areas/">Practice areas</a>
    <a class="btn btn-ghost" href="/free-practice-questions/">Free questions</a>
  </div>
</section>"""
    return doc("404.html", "Page not found | Paralegal Quest",
               "That page does not exist. Browse practice areas or free practice questions instead.",
               body, noindex=True)


POSTS = [
    {
        "slug": "how-to-study-for-the-nala-cp-exam",
        "title": "How to Study for the NALA CP Exam in Eight Weeks",
        "h1": "How to study for the NALA CP exam in eight weeks",
        "desc": "A week-by-week study plan for the NALA Certified Paralegal exam: what each exam tests, how to run a 45-minute session, and how to practise so it sticks.",
        "date": "2026-12-02",
        "lede": "The CP exam is two exams, not one — a multiple-choice knowledge paper and a written skills paper — and the people who fail usually did the same thing: read a lot, practised almost nothing. Eight weeks is enough if the practice is deliberate.",
        "body": """
<h2>First, know what you are sitting</h2>
<p>NALA's Certified Paralegal exam has two parts. The knowledge exam is three hours of multiple choice, administered year-round. The skills exam is two hours of writing, offered in February, April, July and October, and you must pass the knowledge paper before you can sit it:</p>
<ul>
  <li><strong>Knowledge exam</strong> — 120 multiple-choice questions across the substantive areas: the US legal system, civil litigation, criminal law and procedure, contracts, torts, real property, estates and family law, plus the rules and ethics that run through them. One hundred questions are scored; twenty are unscored pretests that look identical.</li>
  <li><strong>Skills exam</strong> — a two-hour written essay worth 30 points: legal writing (10, split composition 7 and mechanics 3) and critical thinking (20, split relevant facts 4, issue spotting 7, analysis 7, conclusions 2). There is no research component in the published specification.</li>
</ul>
<p>Check the current <a href="https://nala.org/about-the-cp-exam/">specifications on NALA's site</a> before you build a plan — they are revised periodically, and every study hour should point at the version you will actually sit.</p>

<h2>The eight-week plan</h2>
<p>Six substantive weeks, one skills week, one simulation week. Roughly 45 minutes a day, five days a week, plus a longer session at the weekend.</p>
<table>
  <thead><tr><th>Week</th><th>Focus</th><th>What you actually do</th></tr></thead>
  <tbody>
    <tr><td>1</td><td>US legal system, sources of law, jurisdiction</td><td>Read the topic once, then answer 60 questions on it. Log every miss by topic.</td></tr>
    <tr><td>2</td><td>Civil litigation through trial</td><td>Same cycle, plus write out the stage sequence from memory each morning.</td></tr>
    <tr><td>3</td><td>Criminal law and procedure</td><td>Questions first, reading second. The misses tell you what to read.</td></tr>
    <tr><td>4</td><td>Contracts and torts</td><td>Two short sessions a day rather than one long one — these are vocabulary-heavy.</td></tr>
    <tr><td>5</td><td>Real property, estates, family</td><td>Same, plus a weekly re-test of weeks 1&ndash;4 (20 questions, no notes).</td></tr>
    <tr><td>6</td><td>Rules, ethics and the codes</td><td>Learn where the rule lives: U.S. Code, C.F.R., FRCP, FRE, your state's adopted rules.</td></tr>
    <tr><td>7</td><td>Skills: the two-hour written essay</td><td>Two full written answers under time. Have someone read them, or read them a day later with fresh eyes.</td></tr>
    <tr><td>8</td><td>Simulation and repair</td><td>Two timed halves of the knowledge exam, then spend the rest of the week only on what you missed.</td></tr>
  </tbody>
</table>

<h2>What a 45-minute session should look like</h2>
<ol>
  <li><strong>Ten minutes of retrieval.</strong> No notes. Write down what you remember about yesterday's topic, then check it.</li>
  <li><strong>Twenty-five minutes of questions.</strong> Answer before looking. Every explanation gets read, including the ones you got right.</li>
  <li><strong>Ten minutes of logging.</strong> One line per miss: the topic, and the rule you got wrong. That log is the syllabus for week eight.</li>
</ol>
<p>Reading feels like progress and is the easiest way to waste eight weeks. Retrieval — answering, then checking — is the part that moves the score.</p>

<h2>The four traps</h2>
<ul>
  <li><strong>Studying the material you already know.</strong> It is comfortable and it is worthless. Your miss log should decide what you revise, not your mood.</li>
  <li><strong>Skipping the skills exam.</strong> Thirty points, and a lot of candidates treat it as an afterthought until week seven.</li>
  <li><strong>Learning rules without their subdivisions.</strong> Most exam questions turn on the exception inside the subsection.</li>
  <li><strong>Never simulating.</strong> Three hours of sustained concentration is a skill in itself. Sit two full timed papers before the real one.</li>
</ul>

<h2>Where practice fits</h2>
<p>Free sample questions for each practice area, with written explanations, are <a href="/free-practice-questions/">here</a> — hearsay, jurisdiction and burden of proof are the three that repay the most attention. The <a href="/practice-areas/">practice-area pages</a> cover what each section tests and what students get wrong most often.</p>
<p>If you want the staged version — questions in the order a real case moves, scored, with a leaderboard to hold you to the schedule — that is what <a href="/pricing/">Paralegal Quest</a> is for.</p>

<h2>Questions people ask</h2>
<h3>Is eight weeks enough?</h3>
<p>For most candidates studying consistently, yes. The variable is not hours, it is whether the hours involve retrieval. Eight weeks of reading is worth less than four weeks of answering and reviewing.</p>
<h3>Should I take the knowledge and skills exams together?</h3>
<p>They are separate exams and can be scheduled separately. Check the current rules with NALA, then pick the order that matches how you study — many candidates take the knowledge exam first while the substantive material is fresh.</p>
<h3>What score do I need?</h3>
<p>Passing standards are set by NALA and change with the specifications. Read the current handbook rather than relying on a number from a forum post.</p>
""",
        "related": [("What is actually on the CP exam, section by section", "/blog/what-is-on-the-cp-exam/"), ("Building a study calendar around a full-time job", "/blog/study-calendar-around-a-full-time-job/"), ("What the CP skills exam actually grades", "/blog/skills-exam-no-research-section/"), ],
    },
    {
        "slug": "what-is-on-the-cp-exam",
        "title": "What Is Actually on the CP Exam, Section by Section",
        "h1": "What is actually on the CP exam, section by section",
        "desc": "The CP exam's 10 knowledge domains and 5 skills sections with their point weights, from NALA's 2024 specifications, and what the weights mean for your study time.",
        "date": "2026-12-04",
        "lede": "Most study plans are built on how a subject feels, not on how much it is worth. The exam publishes its weights. Laid out side by side, they tell you where the points are and where you are probably over-studying.",
        "body": """
<h2>Two papers, 130 points</h2>
<p>The Certified Paralegal exam has a knowledge portion worth 100 points and a skills portion worth 30. They test different things: the knowledge paper asks whether you know the rule, the skills paper asks whether you can work with it. Three hours of multiple choice for the first, two hours of writing for the second, and you have to pass the knowledge paper before the skills paper is even open to you.</p>
<p>Everything below is from NALA's 2024 specifications. Weights are revised periodically, usually after a job analysis study, so check the current document before you rely on any number here.</p>

<h2>Knowledge exam: where the 100 points sit</h2>
<table>
  <thead><tr><th>Section</th><th>Points</th><th>Subtopics</th></tr></thead>
  <tbody>
    <tr><td>United States Legal System</td><td>15</td><td>Sources of law, judicial system, remedies, administrative law</td></tr>
    <tr><td>Civil Litigation</td><td>15</td><td>Jurisdiction, FRCP and evidence, alternative dispute resolution</td></tr>
    <tr><td>Professional and Ethical Responsibility</td><td>12</td><td>ABA Model Rules, unauthorised practice of law</td></tr>
    <tr><td>Contracts</td><td>10</td><td>Formation, rights and duties; enforcement and defences</td></tr>
    <tr><td>Corporate and Commercial Law</td><td>10</td><td>Business organisations; rights and responsibilities</td></tr>
    <tr><td>Torts</td><td>10</td><td>Negligence and strict liability</td></tr>
    <tr><td>Real Estate and Property</td><td>8</td><td>Property rights, ownership, transactions</td></tr>
    <tr><td>Criminal Law and Procedure</td><td>7</td><td>Substantive and procedural</td></tr>
    <tr><td>Estate Planning and Probate</td><td>7</td><td>Estates, trusts and wills</td></tr>
    <tr><td>Debtor/Creditor and Bankruptcy</td><td>6</td><td>Collection, bankruptcy basics</td></tr>
  </tbody>
</table>

<h2>Skills exam: the 30 points</h2>
<table>
  <thead><tr><th>Section</th><th>Points</th><th>What is measured</th></tr></thead>
  <tbody>
    <tr><td>Legal Writing</td><td>10</td><td>Composition (7), mechanics (3)</td></tr>
    <tr><td>Critical Thinking</td><td>20</td><td>Relevant facts (4), issue spotting (7), analysis of facts and rules (7), drawing conclusions (2)</td></tr>
  </tbody>
</table>

<h2>What the weights tell you</h2>
<p>Three sections carry 42 of the 100 knowledge points: the legal system, civil litigation and ethics. If you have two weeks and a weak foundation, that is where they should go, and the ethics section is the cheapest of the three because it is finite. Twelve points rest on a fixed set of rules rather than a sprawling body of doctrine.</p>
<p>Criminal law is 7 points. It matters, and any program teaching it will spend real time there, but if you are deciding where extra study hours go after the big three, the 15-point sections pay better per hour. Contracts, corporate and torts add up to 30 between them, so they are not optional either, though none rewards depth the way civil litigation does.</p>
<p>The skills paper is the one people leave until week seven. Twenty of its 30 points are critical thinking, not writing polish. Mechanics are worth 3 points in total, which means a well-organised answer with a couple of comma errors beats a beautifully punctuated answer that misses the issue.</p>

<h2>How the knowledge paper is built</h2>
<p>One hundred and twenty multiple-choice questions in three hours, of which 100 are scored and 20 are unscored pretest items that look identical on the screen. You cannot tell which is which, so answer every question as though it counts. That is roughly 90 seconds a question, which is enough to read carefully and not enough to deliberate.</p>

<h2>Studying to the weights</h2>
<p>The <a href="/practice-areas/">practice-area pages</a> are organised the same way as the sections above, so you can work them in order of points rather than in order of comfort. If you want to see the format first, the <a href="/free-practice-questions/">free questions</a> cover hearsay, jurisdiction and burden of proof with written explanations, and those three topics reach into the legal system, civil litigation and evidence sections at once.</p>

<h2>Questions people ask</h2>
<h3>Do I need both papers to pass?</h3>
<p>They are separate exams with separate scores, and the passing standard is set by NALA. Check the current handbook for how the two interact rather than relying on what someone told you at a study group.</p>
<h3>Is the skills exam harder?</h3>
<p>It is harder to cram. You cannot recognise your way through a written answer, and 20 of its 30 points reward analysis rather than recall. Two timed practice answers are worth more than a week of reading about legal writing.</p>
<h3>How current are these weights?</h3>
<p>These are the 2024 specifications. NALA revises them after periodic job analysis studies, so confirm against the published document for the year you sit.</p>
""",
        "related": [("How to study for the NALA CP exam in eight weeks", "/blog/how-to-study-for-the-nala-cp-exam/"), ("How to answer the skills exam's legal writing prompt", "/blog/skills-exam-legal-writing/"), ("The ethics questions hidden in every practice area", "/blog/ethics-questions-in-every-practice-area/"), ],
    },
    {
        "slug": "skills-exam-legal-writing",
        "title": "How to Answer the Skills Exam's Legal Writing Prompt",
        "h1": "How to answer the skills exam's legal writing prompt",
        "desc": "The CP skills exam is two hours of writing, graded on four specific things. What the graders reward, the order to work in, and the mistakes that cost the most points.",
        "date": "2026-12-08",
        "lede": "The skills exam is two hours, one written answer, offered four times a year. It is also the paper candidates prepare for last, and the one where the grading is most literal: NALA publishes the four things it scores, so there is no mystery to aim at.",
        "body": """
<h2>What you are actually being scored on</h2>
<p>NALA's own description of the skills exam lists four graded abilities:</p>
<ol>
  <li>Identify which facts are relevant and state them concisely and accurately.</li>
  <li>Identify the threshold or main issue and any secondary issues.</li>
  <li>Identify the relevant legal authority and apply it to the facts.</li>
  <li>Draw persuasive, logical conclusions.</li>
</ol>
<p>Read that list again and notice what is missing: there is no credit for length, for how much law you can recite, or for how impressive the document looks. Every point is attached to a judgement about relevance.</p>

<h2>The weights, so you know where the points are</h2>
<p>The skills paper is worth 30 points. Twenty of them sit under critical thinking: four for identifying the relevant facts, seven for issue spotting, seven for analysing facts against rules, two for the conclusion. The other ten are legal writing, split seven for composition and three for mechanics.</p>
<p>That split is the most useful thing on the page. Mechanics are worth three points in total. If you spend the last half hour of a two-hour exam polishing commas, you have spent it on three points while the twenty sit untouched.</p>

<h2>How to use two hours</h2>
<p>Two hours is not much for a written answer, so decide the shape before you start writing.</p>
<ul>
  <li><strong>First fifteen minutes: read and plan.</strong> Identify the main issue and the secondary ones. Write them in order. Find the authority you will use. Do not start drafting yet.</li>
  <li><strong>Next seventy minutes: write the analysis first.</strong> Not the facts section, not the introduction. The analysis is where seven points live, and it is the part people run out of time for.</li>
  <li><strong>Last thirty-five minutes: facts, conclusion, then mechanics.</strong> Facts stated concisely, conclusion stated plainly, and only then a read-through.</li>
</ul>
<p>If you over-run on the analysis, you still have a document with the graded core in it. If you write the facts beautifully and run out of time before the analysis, you have written an expensive summary.</p>

<h2>The four failures that cost the most</h2>
<h3>1. Writing a summary of the facts instead of using them</h3>
<p>Stating facts earns up to four points. Applying them earns seven. The difference is whether each fact is attached to an element of the rule, in a sentence that says so. "The client signed on 3 March" is a fact. "The client signed on 3 March, which satisfies the writing requirement in the statute" is analysis.</p>
<h3>2. Naming one issue</h3>
<p>The prompt usually carries a main issue and at least one secondary issue. A candidate who spots the main one and stops leaves marks on the table. Name every issue you can see, even the ones you then dismiss in a sentence.</p>
<h3>3. Reciting law without applying it</h3>
<p>A paragraph of rule statement with no facts attached reads as knowledge, not skill. The graders are looking for the sentence where the rule meets this client's situation.</p>
<h3>4. Ignoring the document the prompt asked for</h3>
<p>If it asks for a memorandum, write a memorandum. If it asks for a letter to a client, write a letter and drop the citations. Composition is seven points and part of it is following the instruction you were given.</p>

<h2>Practice that actually transfers</h2>
<p>Write two full answers under time before exam day, and read them a day later as though someone else had written them. The gap between what you meant and what is on the page is the thing you are training.</p>
<p>If you can find someone to read them, ask one question: <em>can you point to the sentence where the rule is applied to a fact?</em> If they cannot, that is your next draft.</p>
<p>The knowledge side of the exam is covered across the <a href="/practice-areas/">eight practice areas</a>, and the <a href="/free-practice-questions/">free questions</a> are a quick way to see where your recall is thin before you start writing about it.</p>

<h2>Questions people ask</h2>
<h3>How often can I take the skills exam?</h3>
<p>It is offered in February, April, July and October, and you must have passed the knowledge exam first.</p>
<h3>Can I use the same answer structure for any prompt?</h3>
<p>Mostly. Issue, rule, application, conclusion works for a memorandum and for an exam answer. A client letter needs the same reasoning in plainer words and without the citations.</p>
<h3>How much law do I need to cite?</h3>
<p>Enough relevant authority to answer the question, applied correctly. More citation is not more marks; the grading criteria reward application, not volume.</p>
""",
        "related": [("What the CP skills exam actually grades", "/blog/skills-exam-no-research-section/"), ("What is actually on the CP exam, section by section", "/blog/what-is-on-the-cp-exam/"), ("How to study for the NALA CP exam in eight weeks", "/blog/how-to-study-for-the-nala-cp-exam/"), ],
    },
    {
        "slug": "state-rules-that-trip-up-candidates",
        "title": "State Rules That Trip Up CP Exam Candidates",
        "h1": "State rules that trip up CP exam candidates",
        "desc": "Where state law diverges from the general rule, why answering from your own state's law costs marks on the CP exam, and how to tell which rule a question is testing.",
        "date": "2026-12-11",
        "lede": "Most candidates lose more marks to their own state than to anything they never studied. The exam is written to the general rule, and a paralegal who works in a state with a different one will confidently pick the wrong answer.",
        "body": """
<h2>The exam is not testing your state</h2>
<p>NALA's specification is national. Questions are written to the prevailing rule across US jurisdictions, with the federal rules where they apply. That is why a question can ask about a topic where your office does something entirely different and still have one correct answer.</p>
<p>The trap is not ignorance. It is fluency: you know how your state handles it, you have done it that way a hundred times, and the answer that feels wrong is the right one.</p>

<h2>Where the divergence bites hardest</h2>
<h3>Marital property</h3>
<p>Nine states are community property jurisdictions: Arizona, California, Idaho, Louisiana, Nevada, New Mexico, Texas, Washington and Wisconsin. Everywhere else uses equitable distribution. A question about how a divorce divides property is testing one of those two systems, and if you work in Texas, the instinctive answer is the minority one nationally.</p>
<h3>Wills and probate</h3>
<p>Witness requirements, self-proving affidavits, whether a holographic will is valid, and the threshold below which an estate can skip formal probate are all state decisions. A question about a will signed with one witness has a different answer in different states, so the exam asks the general requirement rather than the exception.</p>
<h3>Civil procedure</h3>
<p>Service requirements, response deadlines and the mechanics of e-filing vary by court. Where the exam asks about procedure it is usually testing the federal rule, and the federal numbers are the ones to know.</p>
<h3>Consumer and debtor law</h3>
<p>State consumer protection statutes add remedies on top of the federal ones, and exemption amounts in bankruptcy are state-specific. The exam tends to test the federal framework, which is the part that applies everywhere.</p>
<h3>Landlord and tenant</h3>
<p>Notice periods, security deposit deadlines and habitability remedies are almost entirely state law. This is one of the subjects where candidates most often answer from local practice.</p>

<h2>How to tell which rule a question wants</h2>
<p>Three signals, in order:</p>
<ol>
  <li><strong>The question names a source.</strong> If it says "under the Federal Rules" or cites a statute, that is the rule being tested, whatever your state does.</li>
  <li><strong>The question sounds generic.</strong> No jurisdiction named, no local detail, just facts and a question. That is the general rule.</li>
  <li><strong>The options include your state's answer.</strong> This is deliberate more often than candidates think. If an option matches exactly what your office would do and another matches the majority rule, the exam is checking whether you know the difference.</li>
</ol>

<h2>What to do with your own state's rules</h2>
<p>Keep them, but keep them separate. Build a one-page list of the places your state departs from the general rule, and use it at work where it belongs. For the exam, learn the majority rule and treat your state's version as a deliberate exception you have to switch off.</p>
<p>That list is also useful in the other direction. Once you know where your state differs, you stop being surprised by questions that seem to have two right answers.</p>

<h2>Practising the distinction</h2>
<p>The <a href="/practice-areas/">practice-area pages</a> note where state variation matters as it comes up, and the <a href="/free-practice-questions/">free questions</a> include several where the majority rule and the Texas rule are different answers to the same facts.</p>
<p>If you want the timed, staged version with points and explanations, that is what <a href="/pricing/">Paralegal Quest</a> is for.</p>

<h2>Questions people ask</h2>
<h3>Should I answer with the federal rule if the question doesn't specify?</h3>
<p>Usually yes, because the federal rule is the common denominator and the specification is national. If a question clearly turns on a state variation, the answer will turn on the majority position.</p>
<h3>Will my state's rules ever be the right answer?</h3>
<p>Only when the question says so. Otherwise treat them as context, not as the key.</p>
<h3>Is it worth learning all nine community property states?</h3>
<p>Worth recognising the list. It comes up in property and family questions, and knowing which system a state uses is faster than reasoning it out.</p>
""",
        "related": [("Subject matter vs personal jurisdiction, the difference", "/free-practice-questions/jurisdiction/"), ("Contracts and torts vocabulary students confuse", "/blog/contracts-and-torts-vocabulary-students-confuse/"), ("Hearsay exceptions, ranked by how often tested", "/blog/hearsay-exceptions-ranked/"), ],
    },
    {
        "slug": "study-calendar-around-a-full-time-job",
        "title": "CP Exam Study Calendar for a Full-Time Job",
        "h1": "Building a CP exam study calendar around a full-time job",
        "desc": "A realistic calendar for the CP exam when you work full time: the three weekly anchors, spending time by point value, and the rule for a lost week.",
        "date": "2026-12-15",
        "lede": "A study calendar fails for one of two reasons: it assumes hours you do not have, or it spreads those hours evenly across topics that are not worth the same. Fix the weighting and the anchors, and a working week stops being the obstacle.",
        "body": """
<h2>Start from the exam date, not the reading list</h2>
<p>Most calendars are built the wrong way round: a list of chapters, then whatever time survives the week. Build it from the exam instead, because one rule decides the whole plan. The knowledge exam runs year-round, but the skills exam is offered only in February, April, July and October, and you have to pass the knowledge paper before you can sit it.</p>
<p>That sequencing catches people who study well. Pass the knowledge exam in March and the next skills window is April, which is fine. Pass it in May and you are waiting until July whether you are ready or not. If the skills paper is the part you fear, work the calendar so the knowledge exam lands three to six weeks before a skills window, and leave those weeks for writing practice.</p>

<h2>Spend the hours by point value</h2>
<p>The knowledge exam is 100 scored points spread across ten domains, and the spread is not close to even. A calendar that gives every chapter the same attention is quietly wasting the hours on the cheap ones.</p>
<table>
  <thead><tr><th>Domain</th><th>Points</th><th>Share of study time</th></tr></thead>
  <tbody>
    <tr><td>United States Legal System</td><td>15</td><td>15%</td></tr>
    <tr><td>Civil Litigation</td><td>15</td><td>15%</td></tr>
    <tr><td>Professional and Ethical Responsibility</td><td>12</td><td>12%</td></tr>
    <tr><td>Contracts</td><td>10</td><td>10%</td></tr>
    <tr><td>Corporate and Commercial Law</td><td>10</td><td>10%</td></tr>
    <tr><td>Torts</td><td>10</td><td>10%</td></tr>
    <tr><td>Real Estate</td><td>8</td><td>8%</td></tr>
    <tr><td>Criminal Law and Procedure</td><td>7</td><td>7%</td></tr>
    <tr><td>Estates and Probate</td><td>7</td><td>7%</td></tr>
    <tr><td>Debtor and Creditor</td><td>6</td><td>6%</td></tr>
  </tbody>
</table>
<p>Read as time, that means legal system and civil litigation together are worth more than the last four domains combined. Check the current <a href="https://nala.org/about-the-cp-exam/">NALA specifications</a> before you commit to the numbers, since they are revised periodically, but the shape of the imbalance is stable.</p>

<h2>Three anchors a week</h2>
<p>Seven days of good intentions collapses the first week something goes wrong at work. Three fixed blocks survive: two weekday blocks of about 30 minutes, and one weekend block of 90 minutes. That is three and a half hours a week, which over twelve weeks is around 40 hours. For most working candidates that is not enough on its own, so plan a fourth block for the last three weeks rather than pretending it will appear.</p>
<ul>
  <li><strong>Weekday block, 30 minutes</strong> — 25 questions in one domain, then five minutes writing down what you missed and why. No reading first.</li>
  <li><strong>Second weekday block, 30 minutes</strong> — the same domain or the one before it, questions only. Two exposures beat one long session.</li>
  <li><strong>Weekend block, 90 minutes</strong> — one domain done properly, then a 20-question re-test of earlier material with no notes. That re-test is the part people skip and the part that stops week two evaporating by week six.</li>
</ul>

<h2>The recovery rule for a lost week</h2>
<p>Every calendar meets a week that disappears. The wrong response is to shift the exam date, and the second wrong response is to double up the following week and fail at that too. Use one rule instead: <strong>a lost week costs you the reading, never the questions.</strong> Skip the new topic, keep the retrieval, and let the calendar go one domain short. You will meet that domain in the weekend re-tests anyway, and a domain learned from its own questions is not lost.</p>
<p>If the lost time is longer than a week, move one domain rather than all of them: the two smallest, debtor and creditor at 6 points and estates at 7, are the ones to compress.</p>

<h2>A ten-week calendar</h2>
<p>Ten weeks works if the four heaviest domains get a week each and the rest share the remaining weeks in pairs.</p>
<table>
  <thead><tr><th>Week</th><th>Weekday questions</th><th>Weekend block</th></tr></thead>
  <tbody>
    <tr><td>1</td><td>Legal system: sources of law, court structure</td><td>Legal system, plus 20 cumulative questions</td></tr>
    <tr><td>2</td><td>Civil litigation: pleadings and discovery</td><td>Civil litigation, timed 25-question set</td></tr>
    <tr><td>3</td><td>Civil litigation: trial, evidence, appeals</td><td>Re-test weeks 1&ndash;2, no notes</td></tr>
    <tr><td>4</td><td>Ethics: the Model Rules and unauthorised practice</td><td>Ethics, plus a written ethics scenario</td></tr>
    <tr><td>5</td><td>Contracts and torts, alternating days</td><td>Contracts, timed set</td></tr>
    <tr><td>6</td><td>Torts, then corporate law</td><td>Torts and corporate, 40 mixed questions</td></tr>
    <tr><td>7</td><td>Real estate and estates</td><td>Re-test weeks 1&ndash;6</td></tr>
    <tr><td>8</td><td>Criminal law and debtor&ndash;creditor</td><td>Full 50-question mixed set, timed</td></tr>
    <tr><td>9</td><td>Your miss log only</td><td>A full half-exam, timed, no notes</td></tr>
    <tr><td>10</td><td>Your miss log only</td><td>Second half-exam, then repair only what you miss</td></tr>
  </tbody>
</table>

<h2>Where the skills paper fits</h2>
<p>If your date allows it, give the skills paper two of these weeks rather than bolting it on. Its 30 points are two-thirds critical thinking and one-third legal writing, and inside legal writing, mechanics are worth 3 points against composition's 7. A candidate who spends the final fortnight polishing commas has spent the most expensive possible time on the cheapest possible marks. Practise spotting facts and issues in a fact pattern, and write two full answers under time so the shape is automatic.</p>

<h2>Questions people ask</h2>
<h3>Can I sit the skills exam first?</h3>
<p>No. You must pass the knowledge paper before the skills exam, and the skills paper is offered only in February, April, July and October.</p>
<h3>Should I study every domain for the same number of hours?</h3>
<p>No. Fifteen points is worth more than twice seven, so the calendar should reflect the specification rather than the order of the textbook.</p>
<h3>What if work gets busy for a whole month, not a week?</h3>
<p>Compress, do not extend. Move debtor and creditor and estates into the busy weeks, keep the weekend re-test, and protect the two 15-point domains.</p>
<p>The <a href="/practice-areas/">practice-area pages</a> each carry six questions with explanations if you want to see the format before you plan, and the <a href="/free-practice-questions/">free question guides</a> cover the topics that come up most. The staged, timed version across all eight areas is what <a href="/pricing/">Paralegal Quest</a> does for $20.</p>
""",
        "related": [("How to study for the NALA CP exam in eight weeks", "/blog/how-to-study-for-the-nala-cp-exam/"), ("What is actually on the CP exam, section by section", "/blog/what-is-on-the-cp-exam/"), ("The ethics questions hidden in every practice area", "/blog/ethics-questions-in-every-practice-area/"), ],
    },
    {
        "slug": "ethics-questions-in-every-practice-area",
        "title": "The Ethics Questions Hidden in Every Practice Area",
        "h1": "The ethics questions hidden in every practice area",
        "desc": "Ethics is 12 points of its own, and it also turns up inside civil litigation, family, estates and criminal questions. Six rules to spot wherever they appear.",
        "date": "2026-12-18",
        "lede": "The ethics section of the knowledge exam is 12 of the 100 points, which makes it easy to treat as one chapter to revise and forget. Half its questions will not be in that chapter at all. They will be inside a litigation scenario, a family matter, a probate question, with the ethics issue doing the work.",
        "body": """
<h2>Why the ethics questions do not stay in their section</h2>
<p>The knowledge exam splits into ten domains, and Professional and Ethical Responsibility carries 12 points — more than contracts, torts or real estate on its own. But the rules that govern a lawyer's conduct also govern the facts of every other domain. A discovery dispute is a civil litigation question and a confidentiality question at the same time. A will drafted for two siblings with opposite interests is an estates question and a conflict-of-interest question at the same time.</p>
<p>Questions written this way rarely say "under the Model Rules". They describe a situation and ask what the paralegal should do. The way to get them right is to know the six rules that generate most of them, and to recognise that the facts of the question are doing something a rule has an opinion about.</p>

<h2>The six rules that show up everywhere</h2>
<table>
  <thead><tr><th>Rule</th><th>What it forbids or requires</th><th>Where it hides</th></tr></thead>
  <tbody>
    <tr><td><strong>1.6 Confidentiality</strong></td><td>No disclosure of information relating to the representation without informed consent</td><td>Discovery, client interviews, social media, family matters</td></tr>
    <tr><td><strong>1.7 and 1.9 Conflicts</strong></td><td>No representing clients with directly adverse interests, or where the lawyer's own interest limits the representation</td><td>Estates, family, corporate, real estate closings</td></tr>
    <tr><td><strong>5.3 Supervision</strong></td><td>The lawyer must supervise nonlawyer assistance; the paralegal works under the lawyer's direction</td><td>Every domain — it is the rule that defines the role</td></tr>
    <tr><td><strong>5.5 Unauthorised practice</strong></td><td>A nonlawyer may not give legal advice, set fees, or represent a client in court</td><td>Contracts, landlord-tenant, family, intake</td></tr>
    <tr><td><strong>4.2 and 4.3 Contact</strong></td><td>No communicating about the subject of the representation with a represented person; be clear with unrepresented people that you do not represent them</td><td>Litigation, debtor and creditor, personal injury</td></tr>
    <tr><td><strong>1.15 Safekeeping property</strong></td><td>Client funds go in trust, kept separate, accounted for</td><td>Real estate closings, settlements, fees</td></tr>
  </tbody>
</table>

<h2>How they surface inside each area</h2>
<p><strong>Civil litigation.</strong> The favourite setting for a confidentiality or contact question. A paralegal calls the opposing party to confirm a deposition date, and the opposing party is represented — that is Rule 4.2, however routine the call. Or a witness offers information the client would rather not have disclosed. Ask whose information it is and who is allowed to receive it.</p>
<p><strong>Family law.</strong> Two spouses come in together to discuss a divorce. The conflict is immediate and cannot be cured by a consent form, because their interests are directly adverse. The same facts appear in estate matters with two siblings and in real estate matters with a buyer and seller.</p>
<p><strong>Estates and probate.</strong> The executor is also a beneficiary, or a child wants to change the will after the testator's death. The ethics issue is conflict and competence at once; a paralegal preparing the documents works under the lawyer's direction and cannot advise the client on what to put in them.</p>
<p><strong>Contracts and business.</strong> A small business owner asks the paralegal whether a clause is enforceable. Answering is Rule 5.5, not a customer-service skill. Drafting the clause without a lawyer's review is the same problem from the other end.</p>
<p><strong>Criminal law.</strong> The client wants to say something on the stand that the client has told the paralegal is untrue. The question is about candour to the tribunal and the lawyer's duties, and it almost always appears as a scenario rather than a vocabulary item.</p>
<p><strong>Real estate and debtor–creditor.</strong> Money in an escrow account, a settlement cheque that arrives before the fee is settled, a creditor who calls a debtor represented by counsel. These are Rule 1.15 and Rule 4.2 questions dressed as property or collections questions.</p>

<h2>How to spot the ethics question you were not expecting</h2>
<p>Read the facts for three signals. <strong>Money that is not the lawyer's.</strong> If the client's funds are somewhere, Rule 1.15 applies. <strong>Two people with different interests.</strong> If the question has two clients on opposite sides of the same matter, look for a conflict. <strong>A request for advice.</strong> If a nonlawyer in the scenario is asked what to do, the answer is almost always that the paralegal may explain the law and procedure but not advise the client, and must refer the question to the supervising lawyer.</p>
<p>If none of those is present, the question is probably checking the substantive area and not ethics. That matters, because candidates who see an ethics issue everywhere lose marks too.</p>

<h2>Questions people ask</h2>
<h3>How many points is ethics on the knowledge exam?</h3>
<p>Professional and Ethical Responsibility is worth 12 of the 100 scored points — more than contracts (10), torts (10) or real estate (8). Check the current <a href="https://nala.org/about-the-cp-exam/">NALA specifications</a> for the version you will sit.</p>
<h3>Can a paralegal take a client's money or set the fee?</h3>
<p>No. Fee setting and the lawyer's business relationship with the client belong to the lawyer, and client funds go into a trust account the lawyer controls.</p>
<h3>What if the client asks the paralegal for legal advice directly?</h3>
<p>The paralegal may take the question and pass it to the supervising lawyer. Answering it is unauthorised practice of law, however well the paralegal knows the answer.</p>
<p>The <a href="/practice-areas/">practice-area pages</a> each have questions where the ethics issue is part of the facts, and the <a href="/free-practice-questions/">free question guides</a> cover confidentiality and jurisdiction in more depth. The staged version across all eight areas is what <a href="/pricing/">Paralegal Quest</a> does for $20.</p>
""",
        "related": [("State rules that trip up CP exam candidates", "/blog/state-rules-that-trip-up-candidates/"), ("Hearsay exceptions, ranked by how often tested", "/blog/hearsay-exceptions-ranked/"), ("Contracts and torts vocabulary students confuse", "/blog/contracts-and-torts-vocabulary-students-confuse/"), ],
    },
    {
        "slug": "contracts-and-torts-vocabulary-students-confuse",
        "title": "Contracts and Torts Vocabulary Students Confuse",
        "h1": "Contracts and torts vocabulary that costs marks",
        "desc": "Fourteen pairs of contract and tort terms candidates mix up — void and voidable, assault and battery, actual and proximate cause — and how the exam flips them.",
        "date": "2026-12-22",
        "lede": "Contracts and torts are worth 10 points each on the knowledge exam and have almost no vocabulary in common with the rest of it. They are also the two areas where a single word swaps the answer: void against voidable, assault against battery, actual cause against proximate cause.",
        "body": """
<h2>Why these pairs get confused</h2>
<p>Two terms sit next to each other in the textbook, apply to the same set of facts, and differ on one element. That is exactly the shape the exam likes, because a candidate who half-learned the rule can still be pulled to the wrong option by a familiar word. The fix is to learn each pair as a contrast rather than as two definitions, and to know which element separates them.</p>
<p>The specification gives contracts 10 points (formation, rights and duties, enforcement and defences) and torts 10 points (negligence and strict liability). Both reward definitions that are precise enough to exclude the neighbouring term.</p>

<h2>The pairs, side by side</h2>
<table>
  <thead><tr><th>Terms</th><th>The difference</th></tr></thead>
  <tbody>
    <tr><td><strong>Void</strong> vs <strong>voidable</strong></td><td>A void contract has never had legal effect. A voidable one is valid unless one party elects to cancel it — a minor's contract, one induced by fraud.</td></tr>
    <tr><td><strong>Voidable</strong> vs <strong>unenforceable</strong></td><td>Voidable means a party may cancel. Unenforceable means the contract is valid but a defence, such as the statute of frauds, bars the court from enforcing it.</td></tr>
    <tr><td><strong>Rescission</strong> vs <strong>reformation</strong></td><td>Rescission unwinds the contract and returns the parties to their starting positions. Reformation rewrites the document to match what the parties actually agreed.</td></tr>
    <tr><td><strong>Implied-in-fact</strong> vs <strong>quasi-contract</strong></td><td>An implied-in-fact contract is a real contract built from conduct. A quasi-contract is not a contract at all — restitution to prevent unjust enrichment.</td></tr>
    <tr><td><strong>Consideration</strong> vs <strong>promissory estoppel</strong></td><td>Consideration is a bargained-for exchange. Promissory estoppel enforces a promise with no consideration where the promisee reasonably relied and injustice would follow.</td></tr>
    <tr><td><strong>Assignment</strong> vs <strong>delegation</strong></td><td>Assignment transfers rights under the contract. Delegation transfers duties, and it does not release the original party unless there is a novation.</td></tr>
    <tr><td><strong>Novation</strong> vs <strong>delegation</strong></td><td>A novation substitutes a new party with everyone's consent and extinguishes the original party's duty. A delegation alone leaves the original party liable.</td></tr>
    <tr><td><strong>Condition</strong> vs <strong>breach</strong></td><td>A condition is an event that triggers or ends a duty. A breach is failure to perform a duty. Missing a condition may mean no duty ever arose; a breach means the duty arose and was not met.</td></tr>
    <tr><td><strong>Liquidated damages</strong> vs <strong>penalty</strong></td><td>Liquidated damages are an agreed estimate, enforceable where actual damages are hard to estimate and the figure was reasonable when agreed. A penalty punishes and is not enforced.</td></tr>
    <tr><td><strong>Expectation</strong>, <strong>reliance</strong>, <strong>restitution</strong></td><td>Expectation puts the injured party where performance would have. Reliance puts them where they were before the promise. Restitution returns the benefit conferred.</td></tr>
    <tr><td><strong>Assault</strong> vs <strong>battery</strong></td><td>Assault is reasonable apprehension of imminent harmful or offensive contact. Battery is the contact itself. Assault needs awareness; battery does not.</td></tr>
    <tr><td><strong>False imprisonment</strong> vs <strong>malicious prosecution</strong></td><td>False imprisonment is intentional confinement without consent. Malicious prosecution is starting criminal proceedings without probable cause, ending in the defendant's favour.</td></tr>
    <tr><td><strong>Trespass to land</strong> vs <strong>nuisance</strong></td><td>Trespass is interference with a landowner's exclusive possession by entering or causing something to enter. Nuisance is substantial, unreasonable interference with use and enjoyment, often without any entry.</td></tr>
    <tr><td><strong>Actual cause</strong> vs <strong>proximate cause</strong></td><td>Actual cause asks whether the injury would have happened but for the act. Proximate cause asks whether the injury is within the scope of the risk the duty guarded against, including foreseeability.</td></tr>
    <tr><td><strong>Contributory</strong> vs <strong>comparative</strong> negligence</td><td>Contributory negligence was a total bar to recovery. Comparative negligence reduces the plaintiff's damages in proportion to fault.</td></tr>
    <tr><td><strong>Libel</strong> vs <strong>slander</strong></td><td>Libel is written or broadcast defamation; slander is spoken. Slander per se — statements about a crime, disease, profession or chastity — is actionable without proof of special damages.</td></tr>
  </tbody>
</table>

<h2>The four distinctions the exam leans on hardest</h2>
<p><strong>Void, voidable, unenforceable.</strong> These three are not a ladder of severity. A void contract is a nullity from the start, and a court can say so whenever it appears. A voidable contract is fully effective until the party with the option cancels it; if that party performs instead, the contract stands. An unenforceable contract exists but cannot be proved or brought before a court, usually because a statute requires writing. A question that gives you a minor's purchase and asks for the status of the contract is looking for voidable; one about an oral agreement for land is unenforceable.</p>
<p><strong>Assault and battery.</strong> The exam will describe a raised fist that stops short and ask what tort occurred. The answer is assault, because there was apprehension and no contact. Where the fist lands, the answer is battery, and assault too if the victim saw it coming. The element that separates them is contact, not anger.</p>
<p><strong>Actual and proximate cause.</strong> Actual cause is the but-for test; it is almost always answered in one step. Proximate cause is the step candidates skip, because the question gives a chain of events and asks whether it is too remote. An intervening act breaks the chain unless it was foreseeable. Negligence requires both, and a question that fails proximate cause fails there even where the but-for link is clear.</p>
<p><strong>Assignment, delegation and novation.</strong> Rights can be assigned without consent in most cases. Duties can be delegated, but delegation alone does not rid the delegator of liability. A novation needs the consent of all three parties and is the only one of the three that releases the original party. Questions often describe a contract taken over by a new party and ask whether the original party is still bound; the answer depends entirely on which of the three happened.</p>

<h2>How to study a pair</h2>
<p>Do not read the definitions again. Cover the right-hand column of the table and say out loud what separates each pair, then check. A pair you cannot separate in one sentence is one you will lose a mark on, because the exam will give you a fact that depends on exactly that difference. Ten minutes a day for a week beats an hour the night before.</p>

<h2>Questions people ask</h2>
<h3>Is an oral contract unenforceable?</h3>
<p>Not automatically. Some contracts must be in writing under the statute of frauds, such as agreements for the sale of land or for a term longer than a year. Without a writing, those are unenforceable, not void.</p>
<h3>Does comparative negligence mean the plaintiff always recovers something?</h3>
<p>It usually reduces damages by the plaintiff's share of fault, and many jurisdictions bar recovery where the plaintiff is more at fault than the defendant. Read the rule the question states before applying it.</p>
<h3>Is res ipsa loquitur a separate tort?</h3>
<p>No. It is an inference of negligence, available where the instrument was under the defendant's exclusive control and the accident would not normally happen without negligence.</p>
<p>The <a href="/practice-areas/">practice-area pages</a> carry worked questions on the areas the exam blends with these, and the <a href="/blog/what-is-on-the-cp-exam/">section-by-section breakdown</a> shows where contracts and torts sit on the paper. The staged bank across all eight areas is what <a href="/pricing/">Paralegal Quest</a> does for $20.</p>
""",
        "related": [("What is actually on the CP exam, section by section", "/blog/what-is-on-the-cp-exam/"), ("The ethics questions hidden in every practice area", "/blog/ethics-questions-in-every-practice-area/"), ("Building a study calendar around a full-time job", "/blog/study-calendar-around-a-full-time-job/"), ],
    },
    {
        "slug": "hearsay-exceptions-ranked",
        "title": "Hearsay Exceptions, Ranked by How Often Tested",
        "h1": "Hearsay exceptions, ranked by how often they are tested",
        "desc": "A study order for the hearsay exceptions: which carry most questions, the two that get confused, and the 804 group that needs an unavailable declarant.",
        "date": "2026-12-25",
        "lede": "No one publishes a frequency table for hearsay exceptions — NALA does not, and any list that claims to is guessing. What can be ranked is how the questions are written: a small number of exceptions carry most of the scenarios, because they are the ones with a clean distinction to test.",
        "body": """
<h2>How this ranking was built</h2>
<p>The ranking below is not a count from NALA. It is the order I would study them in, based on the structure of the rules and the way a multiple-choice question has to be written to have one defensible answer. The top group are the exceptions that can be tested in one paragraph without extra facts. The middle group needs a second condition, such as unavailability. The bottom group is real but rare, and costs more study time than it earns.</p>
<p>The full definition and the 801(d) exclusions are covered in the <a href="/free-practice-questions/hearsay/">hearsay guide</a>, so this piece is only the order and the traps.</p>

<h2>Tier 1 — the two that answer most questions</h2>
<p><strong>Excited utterance, Rule 803(2).</strong> A statement about a startling event, made while the declarant was still under the stress of it. The exam test is almost always the same: a statement made to a 911 operator or a police officer moments after an event, with no time to reflect. The phrase to look for is stress, not urgency.</p>
<p><strong>Present sense impression, Rule 803(1).</strong> A statement describing or explaining an event or condition, made while the declarant was perceiving it or immediately after. The bare statement "the light was red" said as the crash happens is the classic. The difference from excited utterance is that a present sense impression needs no startling event — the event can be entirely ordinary — but it needs closer timing.</p>
<p>Questions in this tier usually put both options in the answer choices, so the element that separates them decides the mark: a startling event and stress for excited utterance, timing and description for present sense impression.</p>

<h2>Tier 2 — the records that carry a business or a hospital</h2>
<p><strong>Statements for medical diagnosis or treatment, Rule 803(4).</strong> Statements made for, and reasonably pertinent to, medical diagnosis or treatment — history, symptoms, and the general cause of the injury. Patients are presumed to tell the truth to get care, which is the reasoning behind the exception.</p>
<p><strong>Business records, Rule 803(6).</strong> A record of a regularly conducted activity, made at or near the time by someone with knowledge, kept in the course of a regularly conducted activity, and made as a regular practice. The exam adds a twist: a record kept for litigation is not made in the regular course of business, and a record full of gossip inside a properly kept file is hearsay within hearsay under Rule 805.</p>
<p><strong>Public records, Rule 803(8).</strong> Records of an office's activities and matters observed under a legal duty. In a criminal case, the prosecution cannot use law enforcement observations under this rule. That exclusion is a favourite correct answer.</p>

<h2>The 801(d) pair that is not an exception at all</h2>
<p><strong>Opposing party statements, Rule 801(d)(2),</strong> and <strong>prior inconsistent statements under oath, Rule 801(d)(1)(A).</strong> These never reach the hearsay question, because Rule 801(d) defines them as not hearsay. A question asking whether a defendant's own admission is "hearsay but admissible under an exception" is offering the wrong path.</p>
<p>The detail worth memorising on 801(d)(2): the statement need not be against the party's interest when made, and it must be offered against that party.</p>

<h2>Tier 3 — the 803 series that needs a condition</h2>
<p><strong>Then-existing condition, Rule 803(3).</strong> State of mind, emotion, sensation or physical condition, stated at the time. It does not admit a statement about a past fact, and courts differ on statements of future intention offered to prove future conduct — a classic distractor.</p>
<p><strong>Recorded recollection, Rule 803(5).</strong> A record the witness once had knowledge of, made when the matter was fresh, and now not remembered well enough to testify. Note the remedy: the record may be read into evidence, but it is not admitted as an exhibit unless the adverse party offers it.</p>

<h2>Tier 4 — the 804 group, which needs the declarant unavailable</h2>
<p>These only apply where the declarant is unavailable as Rule 804(a) defines it: dead, ill, privileged, refusing, lacking memory, or absent after reasonable efforts. A question naming a live, present witness and then an 804 exception is a trap.</p>
<ul>
  <li><strong>Former testimony, 804(b)(1).</strong> Testimony given at another hearing where the party against whom it is offered had an opportunity and similar motive to develop it.</li>
  <li><strong>A statement against interest, 804(b)(3).</strong> So contrary to the declarant's interest that a reasonable person would only have made it believing it true. It needs no corroboration in civil cases; in a criminal case where it is offered to exculpate the defendant, corroborating circumstances are required.</li>
  <li><strong>Dying declaration, 804(b)(2).</strong> A statement about the cause or circumstances of the declarant's impending death, in a homicide prosecution or a civil case.</li>
  <li><strong>Forfeiture by wrongdoing, 804(b)(6)</strong> — rarely tested, but recognisable: the party who procured the unavailability cannot object to the statement.</li>
</ul>

<h2>Tier 5 — real but rare</h2>
<p>Ancient documents, market reports, learned treatises and the residual exception in Rule 807 appear in occasional questions and should be recognisable rather than studied in depth. The residual exception is the one to know a sentence about: a statement not covered by a listed exception but with equivalent guarantees of trustworthiness.</p>

<h2>What this order is for</h2>
<p>If you have an hour before a practice session, spend it on Tier 1 and the 801(d) pair. If a full practice exam keeps missing hearsay questions, your error is probably in Tier 1 or Tier 4, and Tier 4 errors are usually about forgetting that unavailability is a required condition.</p>
<p>The <a href="/practice-areas/">practice areas</a> carry worked questions on the substantive rules these exceptions sit inside, and the <a href="/free-practice-questions/">free question guides</a> cover the surrounding topics. The staged version with explanations is what <a href="/pricing/">Paralegal Quest</a> does for $20.</p>
""",
        "related": [("Hearsay rule explained, with practice questions", "/free-practice-questions/hearsay/"), ("Burden of proof standards, with practice questions", "/free-practice-questions/burden-of-proof/"), ("The ethics questions hidden in every practice area", "/blog/ethics-questions-in-every-practice-area/"), ],
    },
    {
        "slug": "skills-exam-no-research-section",
        "title": "What the CP Skills Exam Actually Grades",
        "h1": "What the CP skills exam actually grades, and why there is no research section",
        "desc": "The CP skills exam is a two-hour written essay worth 30 points, 10 for legal writing and 20 for critical thinking. What is graded and where marks go.",
        "date": "2026-12-29",
        "lede": "Candidates preparing for the skills exam often start by practising legal research and citation form. The published specification does not contain a research section at all. All 30 points are in one two-hour written essay, and they split into legal writing and critical thinking.",
        "body": """
<h2>What the specification lists</h2>
<p>NALA's published <a href="https://nala.org/wp-content/uploads/2023/01/Certified-Paralegal-Exam-Specifications-2024.pdf">Certified Paralegal Exam Specifications</a> give the skills exam 30 points in two blocks. The wording of each block is the syllabus for what to practise.</p>
<table>
  <thead><tr><th>Block</th><th>Subitem</th><th>Points</th></tr></thead>
  <tbody>
    <tr><td rowspan="2"><strong>Legal Writing — 10</strong></td><td>Composition</td><td>7</td></tr>
    <tr><td>Mechanics</td><td>3</td></tr>
    <tr><td rowspan="4"><strong>Critical Thinking — 20</strong></td><td>Identification of relevant facts</td><td>4</td></tr>
    <tr><td>Issue spotting</td><td>7</td></tr>
    <tr><td>Analysis of facts and rules</td><td>7</td></tr>
    <tr><td>Drawing conclusions</td><td>2</td></tr>
  </tbody>
</table>
<p>The exam is administered in February, April, July and October, runs two hours, and you must pass the knowledge exam before you can sit it. Candidates have up to three attempts within 365 days of the authorization to test.</p>

<h2>Where "legal authority" fits</h2>
<p>NALA's page on the exam describes the graded abilities in four lines: identify which facts are relevant and state them concisely; identify the main issue and any secondary issues; identify the relevant legal authority and apply it to the facts; and draw persuasive logical conclusions. Those four lines map onto the critical thinking block, point for point.</p>
<p>None of them says to find the authority. The specification lists no research subitem, and the two hours are writing time, not library time. The skill being measured is using the rule on the facts in front of you, which is a different exercise from knowing where a rule lives.</p>

<h2>Where the marks actually go</h2>
<p><strong>Composition is worth more than mechanics, seven to three.</strong> That single line should decide how the last two weeks go. Organisation — facts, issue, rule, analysis, conclusion, in the reader's order — earns far more than polish. Mechanics is three points of thirty, and a candidate who spends an evening on commas has traded the expensive marks for the cheap ones.</p>
<p><strong>Critical thinking is two-thirds of the paper, and half of it is reading.</strong> Facts (4) and issue spotting (7) together come to eleven points before you write an argument. The candidates who lose those points skip straight to the writing, producing a general essay about the area of law instead of an answer to the question asked.</p>
<p><strong>Analysis is worth seven, and it is where the rule has to meet the facts.</strong> Reciting a rule and then concluding is not analysis. The marker looks for the rule applied to this fact, then to that fact, and the counter-argument considered.</p>
<p><strong>The conclusion is worth two.</strong> Small, but it must exist and must not sit on the fence. A firm answer that loses on analysis still earns the two; no answer earns nothing.</p>

<h2>A workable order for the two hours</h2>
<ol>
  <li><strong>Read the fact pattern twice, with a pen.</strong> List the facts that bear on the question and cross out the ones that are background. Those lists are the four points for facts and the raw material for issues.</li>
  <li><strong>Write the issues out before drafting.</strong> One sentence each, main issue first. Look for the secondary issue the facts are quietly setting up — a deadline, a conflict, a party who is not who they seem.</li>
  <li><strong>Draft in the structure you would use at work</strong> — heading, facts, issue, rule, analysis, conclusion. Use the reader's order, not the order in which you thought of it.</li>
  <li><strong>Leave ten minutes to check for the mechanics you can fix.</strong> Sentences, paragraph breaks, the spelling of the parties' names.</li>
</ol>

<h2>What to practise instead of research drills</h2>
<p>Three exercises, in this order, and each takes twenty minutes:</p>
<ul>
  <li><strong>Facts only.</strong> Take a two-page fact pattern and write the facts statement. Then compare against the pattern to see which facts you left out.</li>
  <li><strong>Issues only.</strong> From the same pattern, list every question you would answer, then mark the one you think is the main issue. This is the 7-point skill.</li>
  <li><strong>A full answer under time.</strong> Ninety minutes for drafting, twenty for reading, ten for checking. Ask someone to read it, or read it a day later with fresh eyes.</li>
</ul>
<p>If you have an hour, do the issues exercise. It is the largest single block of the paper, at seven points, and the one candidates practise least.</p>

<h2>Questions people ask</h2>
<h3>Does the CP skills exam test legal research?</h3>
<p>Not in the published 2024 specification, which contains no research subitem. If a future revision adds one, NALA revises the specifications and the revised document is the one that matters.</p>
<h3>Is the skills exam separate from the knowledge exam?</h3>
<p>Yes. You pass the knowledge exam first, then take the skills exam, which is offered four times a year.</p>
<h3>How many attempts do I get?</h3>
<p>Three attempts within 365 days of the authorization to test date.</p>
<p>The <a href="/blog/skills-exam-legal-writing/">legal writing prompt guide</a> walks through one full answer at this length, and the <a href="/practice-areas/">practice-area pages</a> cover the substantive rules the essay will rely on. The staged version across all eight areas is what <a href="/pricing/">Paralegal Quest</a> does for $20.</p>
""",
        "related": [("How to answer the skills exam's legal writing prompt", "/blog/skills-exam-legal-writing/"), ("How to study for the NALA CP exam in eight weeks", "/blog/how-to-study-for-the-nala-cp-exam/"), ("What is actually on the CP exam, section by section", "/blog/what-is-on-the-cp-exam/"), ],
    },
    {
        "slug": "standards-of-proof-preponderance-clear-and-convincing",
        "title": "Clear and Convincing vs Beyond a Reasonable Doubt",
        "h1": "Preponderance, clear and convincing, beyond a reasonable doubt: which one applies",
        "desc": "The three standards of proof, what separates them, which kinds of case carry each, and how exam questions use them in a scenario rather than a definition.",
        "date": "2027-01-01",
        "lede": "The three standards of proof are easy to recite and easy to mix up in a question, because exam questions rarely ask you to define them. They give you a proceeding and ask whether the evidence is enough, and the answer depends on which standard attaches to that kind of claim.",
        "body": """
<h2>The ladder</h2>
<p>Three standards sit in order. The higher the stake, the more certainty the law asks of the party carrying the burden. The <a href="/free-practice-questions/burden-of-proof/">burden of proof guide</a> has the definitions; this piece is about which one applies where.</p>
<table>
  <thead><tr><th>Standard</th><th>What it asks</th><th>Where it applies</th></tr></thead>
  <tbody>
    <tr><td><strong>Preponderance of the evidence</strong></td><td>More likely true than not — a feather on the scale</td><td>Most civil claims: negligence, breach of contract, most property and debt disputes</td></tr>
    <tr><td><strong>Clear and convincing evidence</strong></td><td>Highly probable; a firm belief that the claim is true</td><td>Fraud, termination of parental rights, punitive damages, some will contests, civil commitment</td></tr>
    <tr><td><strong>Beyond a reasonable doubt</strong></td><td>No reasonable doubt remains on each element</td><td>Criminal convictions, element by element; also some quasi-criminal matters</td></tr>
  </tbody>
</table>
<p>No percentage is fixed to any of them. Questions that offer "51%", "75%" or "95%" are testing whether you know the standards are qualitative, and clear and convincing has no exact figure attached to it.</p>

<h2>Which standard applies to which case</h2>
<p><strong>The default in a civil case is preponderance.</strong> A negligence claim, a contract dispute, a collection action — all preponderance. That is what "the balance of probabilities" means, and it is why a civil plaintiff can win on evidence that would not convict anyone.</p>
<p><strong>Clear and convincing is attached to particular issues, not to whole areas of law.</strong> Fraud in a civil case is the clearest example: the case itself is civil, but the fraud allegation carries a higher standard. The same is true of punitive damages, termination of parental rights, a will contest turning on undue influence, and civil commitment. A question will often describe a civil suit and mention one of those issues in the facts — that mention is the signal that the standard changes for that issue.</p>
<p><strong>Beyond a reasonable doubt belongs to the criminal case.</strong> It applies to every element the prosecution must prove. Two consequences the exam tests: a defendant who is acquitted can still be sued civilly for the same conduct on preponderance, and a civil jury is never told to apply reasonable doubt to a negligence claim.</p>

<h2>The two burdens, and why they get mixed up</h2>
<p>Every standard comes with two burdens. The <strong>burden of persuasion</strong> is the duty to convince the factfinder at the end, and it stays with the party who brought the claim. The <strong>burden of production</strong> is the duty to come forward with enough evidence to keep the issue alive, and it can shift during the case — once the plaintiff produces enough, the defendant must answer or the judge takes the issue from the jury.</p>
<p>Questions mix these two on purpose. A question asking who bears the burden of proof at the close of trial is asking about persuasion. One asking who must now present evidence after the plaintiff's case is asking about production.</p>

<h2>How the questions are actually written</h2>
<p>Expect a short scenario, then one of these shapes:</p>
<ul>
  <li><strong>What standard applies?</strong> Read the proceeding first. Criminal case — reasonable doubt. Civil case — preponderance, unless one of the higher-standard issues is named in the facts.</li>
  <li><strong>Is the evidence sufficient?</strong> This is rarely asking you to weigh it. It is asking whether the stated evidence meets the standard for that kind of case.</li>
  <li><strong>What happens if the plaintiff does not meet the standard?</strong> The claim fails, and that is the judgment for the defendant. If a defendant is acquitted on reasonable doubt, a later civil suit is still possible because the standard there is preponderance.</li>
  <li><strong>Who must prove what?</strong> The party bringing the claim carries persuasion. For an affirmative defence, the defendant usually carries the burden on that defence.</li>
</ul>

<h2>Answering one in order</h2>
<ol>
  <li>Identify the proceeding: criminal or civil.</li>
  <li>If civil, scan the facts for the higher-standard issues — fraud, punitive damages, parental rights, undue influence, commitment.</li>
  <li>Name the standard and its test in a phrase.</li>
  <li>Check whether the question is asking about persuasion or production.</li>
</ol>
<p>That order takes ten seconds and removes the two most common errors: applying reasonable doubt to a civil claim, and applying plain preponderance to an allegation of fraud inside one.</p>

<h2>Questions people ask</h2>
<h3>Can the same facts give two different results in criminal and civil court?</h3>
<p>Yes. An acquittal means the prosecution did not prove guilt beyond a reasonable doubt. A civil plaintiff suing over the same events only needs a preponderance, so a civil judgment is possible after a criminal acquittal.</p>
<h3>Is clear and convincing higher or lower than reasonable doubt?</h3>
<p>Lower. It is higher than preponderance and lower than beyond a reasonable doubt, and it is reserved for particular issues rather than whole categories of case.</p>
<h3>Who carries the burden of proof in a criminal trial?</h3>
<p>The prosecution, on every element. Defence counsel does not have to prove innocence.</p>
<p>The <a href="/blog/what-is-on-the-cp-exam/">section-by-section breakdown of the CP exam</a> shows where these questions sit on the paper, and the <a href="/practice-areas/">practice-area pages</a> carry worked questions where a standard decides the answer. The staged bank across all eight areas is what <a href="/pricing/">Paralegal Quest</a> does for $20.</p>
""",
        "related": [("Burden of proof standards, with practice questions", "/free-practice-questions/burden-of-proof/"), ("What is actually on the CP exam, section by section", "/blog/what-is-on-the-cp-exam/"), ("Contracts and torts vocabulary students confuse", "/blog/contracts-and-torts-vocabulary-students-confuse/")],
    },
]


def blog_index():
    items = "".join(
        f'<div class="card"><h3><a href="/blog/{p["slug"]}/">{p["title"]}</a></h3>'
        f'<p>{p["desc"]}</p><p class="more">→ Read</p></div>'
        for p in POSTS
    )
    body = f"""{crumbs([("Home", "/"), ("Blog", None)])}
<section class="wrap">
  <p class="eyebrow">Study guides</p>
  <h1>Paralegal exam study guides</h1>
  <p class="lede">Longer pieces on how to actually prepare — study plans, exam structure, and the topics students lose the most points on.</p>
</section>
<section class="wrap"><div class="grid">{items}</div></section>"""
    return doc("blog/", "Paralegal Exam Study Guides | Paralegal Quest",
               "Study guides for the paralegal certification exam: week-by-week plans, exam structure and the topics that cost the most points.",
               body, schema=[breadcrumb_schema([("Home", "/"), ("Blog", "/blog/")])])


def blog_post(p):
    faqs = []
    schema = [
        {"@context": "https://schema.org", "@type": "Article",
         "headline": p["title"], "datePublished": p["date"], "dateModified": p["date"],
         "author": {"@type": "Organization", "name": "Paralegal Quest"},
         "publisher": {"@type": "Organization", "name": "Paralegal Quest",
                       "logo": {"@type": "ImageObject", "url": f"{SITE}/icons/Icon-512.png"}},
         "mainEntityOfPage": f"{SITE}/blog/{p['slug']}/"},
        breadcrumb_schema([("Home", "/"), ("Blog", "/blog/"), (p["title"], f"/blog/{p['slug']}/")]),
    ]
    related_html = ""
    if p.get("related"):
        _items = "".join(f'<li><a href="{href}">{label}</a></li>' for label, href in p["related"])
        related_html = f'<section class="wrap"><div class="prose"><h2>Read next</h2><ul>{_items}</ul></div></section>'
    body = f"""{crumbs([("Home", "/"), ("Blog", "/blog/"), (p["title"], None)])}
<section class="wrap">
  <p class="eyebrow">Study guide</p>
  <h1>{p["h1"]}</h1>
  <p class="lede">{p["lede"]}</p>
</section>
<section class="wrap"><div class="prose">{p["body"]}</div></section>
{related_html}
<section class="wrap">
  <div class="cta-band">
    <h2>Practise, don't just read</h2>
    <p>Six free questions with full explanations, or the staged game across all eight practice areas for $20 — one time, no subscription.</p>
    <div class="hero-actions" style="justify-content:center">
      <a class="btn btn-primary" href="/pricing/">Start the $20 pilot</a>
      <a class="btn btn-ghost" href="/free-practice-questions/">Try six free questions</a>
    </div>
  </div>
</section>"""
    return doc(f"blog/{p['slug']}/", f"{p['title']} | Paralegal Quest", p["desc"], body, schema=schema, og_type="article")


# ---------------------------------------------------------------- output

def write(path, content):
    dest = OUT / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding="utf-8")
    return dest


def main():
    pages = [
        ("", home_page()),
        ("404.html", notfound_page()),
        ("practice-areas/", areas_hub()),
        ("free-practice-questions/", questions_hub()),
        ("pricing/", pricing_page()),
        ("how-it-works/", how_page()),
        ("faq/", faq_page()),
        ("blog/", blog_index()),
    ]
    for a in AREAS:
        pages.append((f"practice-areas/{a['slug']}/", area_page(a)))
    for g in GUIDES:
        pages.append((f"free-practice-questions/{g['slug']}/", guide_page(g)))
    for post in POSTS:
        pages.append((f"blog/{post['slug']}/", blog_post(post)))

    (OUT / "assets").mkdir(parents=True, exist_ok=True)
    (OUT / "assets" / "site.css").write_text(
        (ROOT / "scripts" / "site.css").read_text(encoding="utf-8"), encoding="utf-8")

    for path, content in pages:
        write(slug_to_path(path), content)

    # copy the pages that already exist at the domain root
    for name in ("privacy-policy.html", "success.html"):
        src = ROOT / "web" / name
        if src.exists():
            write(name, src.read_text(encoding="utf-8").replace(
                '<meta name="viewport"', '<meta name="robots" content="noindex,follow"><meta name="viewport"', 1))

    urls = [
        ("", "1.0"), ("practice-areas/", "0.9"), ("free-practice-questions/", "0.9"),
        ("pricing/", "0.8"), ("how-it-works/", "0.7"), ("faq/", "0.7"), ("blog/", "0.7"),
    ]
    urls += [(f"practice-areas/{a['slug']}/", "0.8") for a in AREAS]
    urls += [(f"free-practice-questions/{g['slug']}/", "0.8") for g in GUIDES]
    urls += [(f"blog/{p['slug']}/", "0.7") for p in POSTS]
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, prio in urls:
        sitemap.append(f"  <url><loc>{SITE}/{path}</loc><lastmod>{TODAY}</lastmod><priority>{prio}</priority></url>")
    sitemap.append("</urlset>")
    write("sitemap.xml", "\n".join(sitemap) + "\n")

    write("robots.txt", f"""# https://playparalegalquest.com
User-agent: *
Allow: /
Disallow: /app/

Sitemap: {SITE}/sitemap.xml
""")

    print(f"Wrote {len(pages)} pages to {OUT}")


if __name__ == "__main__":
    main()
