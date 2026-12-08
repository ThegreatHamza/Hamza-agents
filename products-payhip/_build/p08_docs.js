// P08 - ATS-friendly resume, cover letter and references templates (docx-js). Fictional sample person: Alex Morgan.
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, AlignmentType, TabStopType, BorderStyle, LevelFormat, ShadingType, Footer, PageNumber,
} = require("docx");

const OUT = process.argv[2];
const SIZES = { Letter: { width: 12240, height: 15840 }, A4: { width: 11906, height: 16838 } };

const DESIGNS = {
  Classic:   { font: "Cambria", head: "Cambria", accent: "1F3A3D", nameSize: 40, center: true,  rule: true,  caps: true },
  Modern:    { font: "Calibri", head: "Calibri", accent: "2F6F8F", nameSize: 48, center: false, rule: false, caps: false, colorHead: true },
  Executive: { font: "Calibri", head: "Cambria", accent: "6D4C6F", nameSize: 44, center: false, rule: true,  caps: true, band: true },
  Compact:   { font: "Arial",   head: "Arial",   accent: "C8693F", nameSize: 36, center: true,  rule: true,  caps: true, small: true },
};

const CONTACT = "Chicago, IL  |  (555) 010-0123  |  alex.morgan@example.com  |  linkedin.com/in/alexmorgan-example";

const RESUMES = {
  Classic: {
    title: "Operations Manager",
    summary: "Operations manager with 8 years of experience running warehouse and fulfilment teams of up to 40 people. Known for building simple processes that cut errors, training new leads, and keeping customers informed when things go wrong.",
    skills: ["Process improvement", "Team leadership and training", "Inventory control", "Vendor management", "Budgeting", "Excel and Google Sheets", "WMS software", "Health and safety"],
    jobs: [
      ["Operations Manager", "Northfield Supply Co.", "Chicago, IL", "2021 - Present", [
        "Lead a team of 32 across picking, packing and returns for a regional distributor shipping 2,500 orders a week.",
        "Redesigned the returns process with a three-step checklist, reducing processing time from 6 days to 2 days.",
        "Reduced order errors by 38% in 12 months by introducing barcode checks and weekly error reviews.",
        "Manage a $1.4M annual operating budget and negotiate contracts with 3 carriers."]],
      ["Warehouse Supervisor", "Lakeshore Home Goods", "Evanston, IL", "2017 - 2021", [
        "Supervised 18 associates on two shifts; created the onboarding plan used for all new hires.",
        "Improved on-time dispatch from 91% to 98% by re-planning shift start times around carrier pick-ups.",
        "Ran monthly cycle counts that kept inventory accuracy above 99%."]],
      ["Shift Lead", "Lakeshore Home Goods", "Evanston, IL", "2015 - 2017", [
        "Coordinated daily pick lists and trained 10 seasonal staff each peak season.",
        "Suggested a new bin-labelling system that was rolled out to the whole warehouse."]],
    ],
    edu: [["B.S. Business Administration", "University of Illinois", "2016", "Concentration in supply chain management"]],
    extra: ["Certifications", ["Certified Supply Chain Professional (sample credential)", "OSHA 30-Hour General Industry"]],
  },
  Modern: {
    title: "Marketing Coordinator",
    summary: "Marketing coordinator with 4 years of experience in social media, email and event marketing for consumer brands. I turn campaign ideas into calendars, content and reports, and I like numbers as much as words.",
    skills: ["Social media planning", "Email marketing", "Copywriting", "Canva and Adobe Express", "Google Analytics", "Event coordination", "Project management", "A/B testing"],
    jobs: [
      ["Marketing Coordinator", "Brightleaf Tea Company", "Remote", "2022 - Present", [
        "Plan and publish 20+ posts a month across Instagram, TikTok and Pinterest using a shared content calendar.",
        "Grew the email list from 6,000 to 14,500 subscribers in 18 months with a welcome series and seasonal giveaways.",
        "Coordinated 6 pop-up events with local cafes, from vendor booking to the post-event report.",
        "Produce a monthly performance report that leadership uses to set the next month's priorities."]],
      ["Marketing Assistant", "Harbor & Pine Outfitters", "Milwaukee, WI", "2020 - 2022", [
        "Wrote product descriptions and email copy for 300+ products.",
        "Ran A/B tests on subject lines that raised average open rate from 21% to 27%.",
        "Kept the brand asset library organised for a team of 9."]],
      ["Social Media Intern", "City Arts Festival", "Milwaukee, WI", "Summer 2019", [
        "Created daily festival stories and posts; helped grow followers by 2,300 during the event."]],
    ],
    edu: [["B.A. Communications", "Marquette University", "2020", "Minor in Digital Media"]],
    extra2: ["Languages", ["English (native), Spanish (professional working proficiency)"]],
    extra: ["Tools", ["Meta Business Suite, Klaviyo, Mailchimp, Canva, Google Workspace, Asana, Notion"]],
  },
  Executive: {
    title: "Senior Project Manager",
    summary: "Senior project manager with 12 years of experience delivering technology and facilities projects worth up to $25M. I bring structure to complex programmes, keep stakeholders aligned, and deliver on schedule without losing sight of people.",
    skills: ["Programme and portfolio management", "Stakeholder management", "Budget and risk control", "Agile and Waterfall delivery", "Vendor negotiation", "Change management", "PMP-certified", "Executive reporting"],
    jobs: [
      ["Senior Project Manager", "Meridian Health Partners", "Chicago, IL", "2019 - Present", [
        "Direct a portfolio of 9 projects with a combined budget of $25M, reporting monthly to the executive team.",
        "Delivered a 14-site systems migration 3 weeks ahead of schedule and 4% under budget.",
        "Introduced a single risk register and status template now used by 6 project teams.",
        "Mentor 5 project managers; 2 have since been promoted to programme lead roles."]],
      ["Project Manager", "Crestview Engineering Group", "Oak Brook, IL", "2014 - 2019", [
        "Managed 20+ facilities projects from $500K to $6M, from scoping to handover.",
        "Built a supplier scorecard that reduced late deliveries by 30% over two years.",
        "Led weekly coordination meetings with contractors, clients and internal engineers."]],
      ["Project Coordinator", "Crestview Engineering Group", "Oak Brook, IL", "2012 - 2014", [
        "Maintained schedules, budgets and document control for a team of 12."]],
    ],
    edu: [["MBA", "Loyola University Chicago", "2014", ""], ["B.S. Industrial Engineering", "Purdue University", "2011", ""]],
    extra: ["Certifications", ["Project Management Professional (PMP)", "Certified ScrumMaster (CSM)"]],
  },
  Compact: {
    title: "Data Analyst (Entry Level)",
    summary: "Recent statistics graduate with hands-on experience in SQL, Python and dashboards from two internships and a capstone project. Curious, careful with data, and comfortable explaining results to non-technical teams.",
    skills: ["SQL", "Python (pandas)", "Excel (pivot tables, lookups)", "Tableau", "Data cleaning", "Statistics", "Presentation skills", "Teamwork"],
    edu: [["B.S. Statistics", "University of Wisconsin-Madison", "2026", "GPA 3.7 / 4.0  |  Dean's List (6 semesters)"]],
    jobs: [
      ["Data Analyst Intern", "Greenway Transit Authority", "Madison, WI", "Summer 2025", [
        "Cleaned 2 years of ridership data (1.2M rows) and built a weekly Tableau dashboard for planning staff.",
        "Found a recurring data-entry issue that affected 4% of records and documented a fix."]],
      ["Research Assistant", "UW Department of Statistics", "Madison, WI", "2024 - 2026", [
        "Prepared survey data and summary tables for a faculty study with 3,000 respondents.",
        "Wrote Python scripts that cut monthly report preparation from 2 days to 3 hours."]],
    ],
    extra: ["Projects", ["Capstone: predicted late library returns with logistic regression; presented results to library management.",
                         "Personal: built a public dashboard of local weather trends (Tableau Public)."]],
    extra2: ["Leadership & Activities", ["Treasurer, Undergraduate Statistics Club (2024 - 2026): managed a $6,000 budget and organised 8 events.",
                                       "Volunteer tutor, Madison Public Library (2023 - 2026): weekly maths tutoring for high-school students."]],
    eduFirst: true,
  },
};

function build(design, size) {
  const d = DESIGNS[design], r = RESUMES[design], S = SIZES[size];
  const margin = d.small ? 1000 : 1080;
  const textW = S.width - 2 * margin;
  const body = d.small ? 21 : 22;
  const H = [];
  const run = (t, o = {}) => new TextRun({ text: t, font: o.font || d.font, size: o.size || body, bold: o.bold, italics: o.italics, color: o.color });
  // header
  H.push(new Paragraph({ alignment: d.center ? AlignmentType.CENTER : AlignmentType.LEFT, spacing: { after: 40 },
    shading: d.band ? { type: ShadingType.CLEAR, color: "auto", fill: "F3EEF3" } : undefined,
    children: [run(design === "Modern" ? "Alex Morgan" : "ALEX MORGAN", { font: d.head, size: d.nameSize, bold: true, color: d.colorHead ? d.accent : "1F2A2C" })] }));
  H.push(new Paragraph({ alignment: d.center ? AlignmentType.CENTER : AlignmentType.LEFT, spacing: { after: 40 },
    children: [run(r.title, { size: body + 4, color: d.accent, bold: true })] }));
  H.push(new Paragraph({ alignment: d.center ? AlignmentType.CENTER : AlignmentType.LEFT, spacing: { after: 160 },
    border: d.rule ? { bottom: { style: BorderStyle.SINGLE, size: 8, color: d.accent, space: 6 } } : undefined,
    children: [run(CONTACT, { size: body - 2 })] }));
  const heading = (t) => new Paragraph({ spacing: { before: 280, after: 100 }, keepNext: true,
    border: d.rule ? { bottom: { style: BorderStyle.SINGLE, size: 4, color: "BBBBBB", space: 2 } } : undefined,
    children: [run(d.caps ? t.toUpperCase() : t, { font: d.head, size: body + 3, bold: true, color: d.colorHead || d.band ? d.accent : "1F2A2C" })] });
  const bullet = (t) => new Paragraph({ numbering: { reference: "bul", level: 0 }, spacing: { after: 70 }, children: [run(t)] });
  const line = (left, right, o = {}) => new Paragraph({ tabStops: [{ type: TabStopType.RIGHT, position: textW }], spacing: { after: o.after ?? 20 }, keepNext: true,
    children: [run(left, { bold: o.bold }), ...(right ? [run("\t" + right, { bold: o.rbold, color: o.rcolor })] : [])] });
  const blocks = [];
  blocks.push(heading(design === "Modern" ? "Profile" : "Professional Summary"), new Paragraph({ spacing: { after: 60 }, children: [run(r.summary)] }));
  const exp = () => { blocks.push(heading("Experience")); for (const [role, co, loc, dates, bs] of r.jobs) {
    blocks.push(line(role, dates, { bold: true, rcolor: "555555" }), line(`${co}  |  ${loc}`, null, { after: 40 }));
    bs.forEach((b) => blocks.push(bullet(b))); blocks.push(new Paragraph({ spacing: { after: 60 }, children: [] })); } };
  const edu = () => { blocks.push(heading("Education")); for (const [deg, sch, yr, note] of r.edu) {
    blocks.push(line(deg, yr, { bold: true, rcolor: "555555" }), line(sch, null, { after: note ? 20 : 60 }));
    if (note) blocks.push(new Paragraph({ spacing: { after: 60 }, children: [run(note, { italics: true })] })); } };
  if (r.eduFirst) { edu(); exp(); } else exp();
  blocks.push(heading("Skills"), new Paragraph({ spacing: { after: 60 }, children: [run(r.skills.join("  |  "))] }));
  if (!r.eduFirst) edu();
  for (const ex of [r.extra, r.extra2]) { if (!ex) continue; blocks.push(heading(ex[0])); ex[1].forEach((x) => blocks.push(bullet(x))); }
  return doc([...H, ...blocks], S, margin, d);
}

function doc(children, S, margin, d) {
  return new Document({
    creator: "The Thinking Shelf", title: "Resume template",
    styles: { default: { document: { run: { font: d.font, size: 21 } } } },
    numbering: { config: [{ reference: "bul", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 360, hanging: 240 } } } }] }] },
    sections: [{ properties: { page: { size: S, margin: { top: margin, bottom: margin, left: margin, right: margin } } }, children }],
  });
}

function letter(design, size) {
  const d = DESIGNS[design], S = SIZES[size], margin = 1260, body = 22;
  const run = (t, o = {}) => new TextRun({ text: t, font: o.font || d.font, size: o.size || body, bold: o.bold, italics: o.italics, color: o.color });
  const p = (t, after = 200, o = {}) => new Paragraph({ spacing: { after }, children: [run(t, o)] });
  const ch = [
    new Paragraph({ alignment: d.center ? AlignmentType.CENTER : AlignmentType.LEFT, spacing: { after: 40 },
      children: [run(design === "Modern" ? "Alex Morgan" : "ALEX MORGAN", { font: d.head, size: d.nameSize, bold: true, color: d.colorHead ? d.accent : "1F2A2C" })] }),
    new Paragraph({ alignment: d.center ? AlignmentType.CENTER : AlignmentType.LEFT, spacing: { after: 360 },
      border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: d.accent, space: 6 } }, children: [run(CONTACT, { size: 19 })] }),
    p("[Date]", 240), p("[Hiring Manager's Name]", 0), p("[Job Title]", 0), p("[Company Name]", 0), p("[City, State]", 300),
  ];
  const paras = design === "Classic" ? [
    "Dear [Hiring Manager's Name],",
    "I am writing to apply for the [Job Title] role at [Company Name]. With [8] years of experience leading [warehouse and fulfilment] teams, I have learned how to keep work moving, people supported and customers informed - and I would like to bring that experience to your team.",
    "In my current role at [Current Company], I [lead a team of 32 and manage a $1.4M budget]. Last year I [redesigned our returns process, cutting processing time from 6 days to 2]. I enjoy finding the small changes that make a big difference, and I make sure the people doing the work are part of the solution.",
    "I was drawn to [Company Name] because [specific reason: a recent project, your values, your growth, a product you admire]. I believe my experience in [skill 1] and [skill 2] would help your team [goal from the job description].",
    "Thank you for your time and consideration. I would welcome the chance to discuss how I can contribute, and I am available at (555) 010-0123 or alex.morgan@example.com.",
  ] : [
    "Hi [Hiring Manager's Name],",
    "When I saw that [Company Name] is looking for a [Job Title], I recognised the job I want to do next. I'm a [marketing coordinator] with [4] years of experience planning content, writing emails and running events - and I love seeing the numbers move.",
    "Here is what I would bring:",
  ];
  paras.forEach((t, i) => ch.push(p(t, 200)));
  if (design !== "Classic") {
    ["[Result 1]: grew an email list from 6,000 to 14,500 subscribers in 18 months.", "[Result 2]: planned and published 20+ social posts a month across three platforms.",
     "[Result 3]: coordinated 6 pop-up events from booking to post-event report."].forEach((t) =>
      ch.push(new Paragraph({ numbering: { reference: "bul", level: 0 }, spacing: { after: 80 }, children: [run(t)] })));
    ch.push(p("", 80));
    ["I'd love to help [Company Name] [goal from the job post, e.g. 'reach new customers on TikTok']. I've attached my resume and would be happy to share examples of my work.",
     "Thanks for reading - I hope we can talk soon."].forEach((t) => ch.push(p(t, 200)));
  }
  ch.push(p(design === "Classic" ? "Sincerely," : "Best regards,", 480), p("Alex Morgan", 0, { bold: true }));
  return doc(ch, S, margin, d);
}

function refs(size) {
  const d = DESIGNS.Classic, S = SIZES[size], margin = 1260;
  const run = (t, o = {}) => new TextRun({ text: t, font: d.font, size: o.size || 22, bold: o.bold, italics: o.italics, color: o.color });
  const ch = [
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 40 }, children: [run("ALEX MORGAN", { size: 40, bold: true })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 360 }, border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: d.accent, space: 6 } },
      children: [run(CONTACT, { size: 19 })] }),
    new Paragraph({ spacing: { after: 240 }, children: [run("PROFESSIONAL REFERENCES", { size: 26, bold: true, color: d.accent })] }),
  ];
  const R = [["Jordan Lee", "Director of Operations", "Northfield Supply Co.", "Former manager (2021 - present)"],
             ["Priya Shah", "General Manager", "Lakeshore Home Goods", "Former manager (2017 - 2021)"],
             ["Sam Rivera", "Account Manager", "Carrier partner, Swift Freight Lines", "Worked together on carrier contracts (2021 - present)"]];
  for (const [n, t, c, rel] of R) {
    ch.push(new Paragraph({ spacing: { after: 20 }, keepNext: true, children: [run(n, { bold: true })] }),
            new Paragraph({ spacing: { after: 20 }, keepNext: true, children: [run(`${t}, ${c}`)] }),
            new Paragraph({ spacing: { after: 20 }, keepNext: true, children: [run("(555) 010-01XX  |  name@example.com", { color: "555555" })] }),
            new Paragraph({ spacing: { after: 280 }, children: [run("Relationship: " + rel, { italics: true })] }));
  }
  ch.push(new Paragraph({ spacing: { before: 200 }, children: [run("Always ask permission before listing someone as a reference, and tell them which roles you have applied for.", { italics: true, size: 18, color: "777777" })] }));
  return doc(ch, S, margin, d);
}

(async () => {
  const made = [];
  for (const size of ["Letter", "A4"]) {
    const jobs = [];
    Object.keys(DESIGNS).forEach((ds, i) => jobs.push([`Resume-${i + 1}-${ds}-${size}.docx`, build(ds, size)]));
    jobs.push([`Cover-Letter-1-Classic-${size}.docx`, letter("Classic", size)], [`Cover-Letter-2-Modern-${size}.docx`, letter("Modern", size)],
              [`References-Page-${size}.docx`, refs(size)]);
    for (const [fn, dc] of jobs) { fs.writeFileSync(path.join(OUT, fn), await Packer.toBuffer(dc)); made.push(fn); }
  }
  console.log(JSON.stringify(made));
})();
