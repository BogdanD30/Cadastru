"""Builds docs/Cadastru_Presentation.pptx from the PNG diagrams in docs/diagrams.
Pure Python standard library: a .pptx is a zip of XML files, so nothing needs to be installed.
Run:  python3 build_pptx.py"""
import os, struct, zipfile
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "Cadastru_Presentation.pptx"))

E = 914400
def emu(v): return int(round(v * E))

# palette: deep survey green, teal, amber marker, soft tints
DEEP, TEAL, AMBER = "0E3B3C", "1F7A74", "E8A317"
INK, MUTED, TINT, MINT, WHITE = "1F2937", "5B6670", "F2F6F5", "DCEEEA", "FFFFFF"
HEAD, BODY = "Cambria", "Calibri"
W, H = 13.333, 7.5

def png_size(path):
    with open(path, "rb") as f: d = f.read(24)
    return struct.unpack(">II", d[16:24])

def P(text, size=16, color=INK, bold=False, italic=False, font=BODY, align="l", after=0, bullet=False, bcolor=None):
    runs = text if isinstance(text, list) else [(text, {})]
    return dict(runs=runs, size=size, color=color, bold=bold, italic=italic, font=font, align=align, after=after, bullet=bullet, bcolor=bcolor or TEAL)

def run_xml(t, d):
    return (f'<a:r><a:rPr lang="en-US" sz="{int(d["size"]*100)}" b="{1 if d["bold"] else 0}" i="{1 if d["italic"] else 0}" dirty="0">'
            f'<a:solidFill><a:srgbClr val="{d["color"]}"/></a:solidFill><a:latin typeface="{d["font"]}"/><a:cs typeface="{d["font"]}"/></a:rPr>'
            f'<a:t>{escape(t)}</a:t></a:r>')

def para_xml(p):
    algn = {"l": "l", "c": "ctr", "r": "r"}[p["align"]]
    bu = (f'<a:buClr><a:srgbClr val="{p["bcolor"]}"/></a:buClr><a:buFont typeface="Arial"/><a:buChar char="&#8226;"/>' if p["bullet"] else '<a:buNone/>')
    ind = ' marL="228600" indent="-228600"' if p["bullet"] else ' marL="0" indent="0"'
    rs = ""
    for t, ov in p["runs"]:
        d = dict(p); d.update(ov); rs += run_xml(t, d)
    return (f'<a:p><a:pPr algn="{algn}"{ind}><a:lnSpc><a:spcPct val="100000"/></a:lnSpc><a:spcBef><a:spcPts val="0"/></a:spcBef>'
            f'<a:spcAft><a:spcPts val="{int(p["after"]*100)}"/></a:spcAft>{bu}</a:pPr>{rs}</a:p>')

class Slide:
    def __init__(s, bg=WHITE, dark=False):
        s.bg, s.dark, s.sh, s.rels, s.nid = bg, dark, [], [], 2
    def _id(s): s.nid += 1; return s.nid
    def _xf(s, x, y, w, h): return f'<a:xfrm><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm>'
    def shape(s, x, y, w, h, fill=None, line=None, lw=1.0, r=0, shadow=False, oval=False, name="Shape"):
        if oval: geom = '<a:prstGeom prst="ellipse"><a:avLst/></a:prstGeom>'
        elif r: geom = f'<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val {int(min(50000, r / min(w, h) * 100000))}"/></a:avLst></a:prstGeom>'
        else: geom = '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f = f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill else '<a:noFill/>'
        l = f'<a:ln w="{int(lw*12700)}"><a:solidFill><a:srgbClr val="{line}"/></a:solidFill></a:ln>' if line else '<a:ln><a:noFill/></a:ln>'
        sh = ('<a:effectLst><a:outerShdw blurRad="76200" dist="25400" dir="5400000" algn="t" rotWithShape="0"><a:srgbClr val="000000"><a:alpha val="16000"/></a:srgbClr></a:outerShdw></a:effectLst>' if shadow else '')
        s.sh.append(f'<p:sp><p:nvSpPr><p:cNvPr id="{s._id()}" name="{name}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr>{s._xf(x,y,w,h)}{geom}{f}{l}{sh}</p:spPr>'
                    f'<p:txBody><a:bodyPr rtlCol="0" anchor="ctr"/><a:lstStyle/><a:p><a:endParaRPr lang="en-US"/></a:p></p:txBody></p:sp>')
    def text(s, x, y, w, h, paras, anchor="t", title=False, name="Text", inset=0.0):
        ph = '<p:nvPr><p:ph type="title"/></p:nvPr>' if title else '<p:nvPr/>'
        cnv = '<p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>' if title else '<p:cNvSpPr txBox="1"/>'
        body = "".join(para_xml(p) for p in paras)
        i = emu(inset)
        s.sh.append(f'<p:sp><p:nvSpPr><p:cNvPr id="{s._id()}" name="{name}"/>{cnv}{ph}</p:nvSpPr><p:spPr>{s._xf(x,y,w,h)}'
                    f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr><p:txBody><a:bodyPr wrap="square" lIns="{i}" tIns="{i}" rIns="{i}" bIns="{i}" anchor="{anchor}" rtlCol="0"><a:noAutofit/></a:bodyPr><a:lstStyle/>{body}</p:txBody></p:sp>')
    def title(s, t, color=DEEP):
        s.text(0.6, 0.42, 12.13, 0.85, [P(t, 32, color, True, font=HEAD)], anchor="ctr", title=True, name="Title")
    def pic(s, path, x, y, w, h, alt):
        rid = f"rId{len(s.rels) + 2}"; s.rels.append((rid, path))
        s.sh.append(f'<p:pic><p:nvPicPr><p:cNvPr id="{s._id()}" name="Picture {s.nid}" descr="{escape(alt, {chr(34): "&quot;"})}"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
                    f'<p:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr>{s._xf(x,y,w,h)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')
    def fit(s, name, bx, by, bw, bh, alt, align="c"):
        path = os.path.join(IMG, name + ".png"); pw, ph = png_size(path); ar = pw / ph
        w, h = (bw, bw / ar) if bw / bh < ar else (bh * ar, bh)
        x = bx + (bw - w) / 2 if align == "c" else bx
        s.pic(path, x, by + (bh - h) / 2, w, h, alt); return x, by + (bh - h) / 2, w, h
    def footer(s, _unused=None):
        n = len(slides) + 1  # the slide is appended right after its footer
        c = "9FB8B4" if s.dark else MUTED
        s.text(0.6, 7.08, 4, 0.26, [P("Cadastru", 11, c)], anchor="ctr", name="Footer")
        s.text(11.73, 7.08, 1.0, 0.26, [P(str(n), 11, c, align="r")], anchor="ctr", name="Slide number")
    def xml(s):
        return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                f'<p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="{s.bg}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
                '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
                + "".join(s.sh) + '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>')

# ----------------------------------------------------------------- reusable blocks
def badge(s, x, y, n, d=0.5, fill=AMBER, color=DEEP, size=16):
    s.shape(x, y, d, d, fill=fill, oval=True, name=f"Badge {n}")
    s.text(x, y, d, d, [P(str(n), size, color, True, align="c")], anchor="ctr", name=f"Badge number {n}")

def callout(s, x, y, w, head, body, hsize=17, bsize=14, hcolor=DEEP, bcolor=MUTED):
    s.text(x, y, w, 1.3, [P(head, hsize, hcolor, True, after=3), P(body, bsize, bcolor)], name=head)

def picture_slide(title, img, caption, alt):
    s = Slide(); s.title(title)
    s.fit(img, 0.6, 1.4, 12.13, 4.95, alt)
    s.text(0.6, 6.5, 12.13, 0.45, [P(caption, 14, MUTED, align="c")], name="Caption")
    s.footer(); slides.append(s)

slides = []

# 1 ------------------------------------------------------------------ title
s = Slide(DEEP, dark=True)
s.text(0.8, 1.55, 6.2, 0.4, [P("SOFTWARE DESIGN PROJECT", 14, AMBER, True)], name="Label")
s.text(0.8, 2.0, 6.2, 1.3, [P("Cadastru", 66, WHITE, True, font=HEAD)], anchor="ctr", title=True, name="Title")
s.text(0.8, 3.45, 5.8, 1.2, [P("A web register of land parcels, buildings and their owners", 22, "C9E3DF")], name="Subtitle")
s.text(0.8, 5.15, 6.0, 0.4, [P("Java 21  ·  Javalin  ·  Angular  ·  PostgreSQL 17", 16, AMBER)], name="Stack")
s.shape(7.2, 1.2, 5.5, 4.6, fill=WHITE, r=0.18, shadow=True, name="Card")
s.fit("ui_public_search", 7.4, 1.4, 5.1, 4.2, "Mock-up of the public search screen")
s.text(7.2, 5.95, 5.5, 0.35, [P("Public search screen (mock-up)", 13, "9FB8B4", align="c")], name="Caption")
slides.append(s)

# 2 ------------------------------------------------------------------ what it does
s = Slide(); s.title("What Cadastru does")
rows = [("Parcels", "Land plots with a unique cadastral number, an address, an area and a land use."),
        ("Buildings", "Each building sits on exactly one parcel and has its own type, area and floors."),
        ("Owners and history", "Persons or companies, with the share, the price paid and the period of every ownership.")]
for i, (h, b) in enumerate(rows):
    y = 1.65 + i * 1.5
    badge(s, 0.6, y + 0.05, i + 1)
    s.text(1.35, y, 5.5, 1.3, [P(h, 21, DEEP, True, after=3), P(b, 15, MUTED)], name=h)
stats = [("12", "database tables"), ("4", "access levels"), ("23", "use cases"), (str(len([f for f in os.listdir(IMG) if f.endswith(".png")])), "diagrams and mock-ups")]
for i, (n, l) in enumerate(stats):
    x, y = 7.4 + (i % 2) * 2.7, 1.6 + (i // 2) * 2.6
    s.shape(x, y, 2.5, 2.3, fill=TINT, r=0.15, name=f"Stat card {l}")
    s.text(x, y + 0.3, 2.5, 1.1, [P(n, 54, TEAL, True, font=HEAD, align="c")], anchor="ctr", name=f"Stat {l}")
    s.text(x + 0.15, y + 1.45, 2.2, 0.7, [P(l, 15, INK, align="c")], name=f"Stat label {l}")
s.text(0.6, 6.35, 12.1, 0.4, [P("Java 21  ·  Javalin  ·  JDBC  ·  Angular  ·  PostgreSQL 17  ·  Docker", 14, MUTED)], name="Stack")
s.footer(2); slides.append(s)

# 3 ------------------------------------------------------------------ access levels
s = Slide(); s.title("Four levels of access")
lv = [("Visitor", "No login", ["Public search", "Parcels and buildings shown only as owned or not owned", "No names, no prices", "Can register an account"]),
      ("User", "Registered account", ["Everything a visitor can do", "Logs in and out", "Can send a request for a new parcel", "Not yet linked to an owner record"]),
      ("Owner", "Account linked to an owner", ["Own properties in detail", "Ownership history", "Sends requests to register or update", "Cannot change the register itself"]),
      ("Clerk", "Maintains the register", ["Edits parcels and buildings", "Approves or rejects requests", "Manages owners and links accounts", "Assigns and changes ownership", "Created in the database only"])]
for i, (h, sub, bl) in enumerate(lv):
    x = 0.6 + i * 3.1
    s.shape(x, 1.55, 2.8, 4.25, fill=TINT, r=0.15, name=f"{h} card")
    badge(s, x + 0.2, 1.75, i + 1, 0.5)
    s.text(x + 0.85, 1.72, 1.85, 0.56, [P(h, 22, DEEP, True, font=HEAD)], anchor="ctr", name=f"{h} heading")
    s.text(x + 0.2, 2.45, 2.4, 0.4, [P(sub, 13, TEAL, True)], name=f"{h} subtitle")
    s.text(x + 0.2, 2.95, 2.45, 2.8, [P(b, 14, INK, bullet=True, after=5) for b in bl], name=f"{h} list")
s.shape(0.6, 6.0, 12.13, 0.85, fill=MINT, r=0.12, name="Note band")
s.text(0.85, 6.0, 11.6, 0.85, [P([("Roles are only user and clerk. ", {"bold": True}), ("“Owner” is a fact, not a role: the account is linked to an owner record. The role never comes from the registration request.", {})], 15, DEEP)], anchor="ctr", name="Note")
s.footer(3); slides.append(s)

# ------------------------------------------------------------------ use cases
s = Slide(); s.title("Use cases: visitor and owner")
for x, name, img, text in [(0.6, "Visitor", "uc_visitor", "No login: public search, register and log in."),
                           (6.8, "Owner", "uc_owner", "An account linked to an owner: own properties, history and requests.")]:
    s.shape(x, 1.5, 5.93, 5.35, fill=TINT, r=0.15, name=f"{name} card")
    s.text(x + 0.25, 1.65, 5.4, 0.45, [P(name, 20, DEEP, True, font=HEAD)], anchor="ctr", name=f"{name} heading")
    s.fit(img, x + 0.2, 2.2, 5.53, 3.8, f"Use case diagram: {name}")
    s.text(x + 0.25, 6.15, 5.45, 0.6, [P(text, 14, MUTED)], name=f"{name} caption")
s.footer(); slides.append(s)

s = Slide(); s.title("Use cases: clerk")
s.fit("uc_clerk", 0.6, 1.4, 5.6, 5.5, "Use case diagram: Clerk", align="l")
for i, (h, b) in enumerate([("Register", "Registers and edits parcels and buildings, and reviews requests."),
                            ("Owners and accounts", "Manages persons and companies, and links an account to an owner record."),
                            ("Ownership", "Assigns and changes ownership. The previous period is closed, so the history stays.")]):
    callout(s, 7.0, 1.7 + i * 1.65, 5.7, h, b, hsize=19, bsize=16)
s.footer(); slides.append(s)

s = Slide(); s.title("How a visitor becomes an owner")
s.fit("act_become_owner", 0.6, 1.4, 7.4, 5.5, "Activity diagram with swimlanes: a visitor becomes an owner", align="l")
for i, t in enumerate(["Register an account with an email and a password.", "Take the identity and property documents to the clerk.",
                       "The clerk verifies them and links the account to the owner record.", "After the next login, My properties shows what they own."]):
    y = 1.7 + i * 1.3
    badge(s, 8.5, y + 0.02, i + 1, 0.46, size=15)
    s.text(9.15, y, 3.6, 1.2, [P(t, 16, INK)], name=f"Step {i+1}")
s.footer(); slides.append(s)

# 4 ------------------------------------------------------------------ architecture
s = Slide(); s.title("Three tiers, one REST API")
s.fit("d1_architecture", 0.6, 1.5, 8.7, 4.5, "Architecture: users, Angular frontend, Java backend with handler, service and repository layers, PostgreSQL")
for i, (h, b) in enumerate([("Frontend", "Angular and TypeScript, running in the browser"), ("Backend", "Plain Java 21 with Javalin, no Spring"), ("Database", "PostgreSQL 17 in a Docker container")]):
    y = 1.6 + i * 1.5
    s.text(9.7, y, 3.0, 1.3, [P(h.upper(), 12, TEAL, True, after=3), P(b, 17, INK)], name=h)
s.text(0.6, 6.2, 8.7, 0.6, [P("The frontend talks to the handlers over HTTP and JSON; the repository layer reaches PostgreSQL through JDBC.", 14, MUTED)], name="Caption")
s.footer(4); slides.append(s)

# 5 ------------------------------------------------------------------ domain model
s = Slide(); s.title("Domain model: who owns what, and when")
s.fit("d3a_class_domain", 0.6, 1.4, 8.6, 5.3, "Class diagram of the domain: account, owner, parcel, building and ownership classes")
for i, (h, b) in enumerate([("Owner", "One concept for a person or a company: exactly one of the two."),
                            ("Ownership", "One row per owner and property, with the share, the price paid and the period."),
                            ("Building", "Belongs to one parcel. Its owner can differ from the owner of the parcel.")]):
    callout(s, 9.55, 1.6 + i * 1.65, 3.2, h, b)
s.footer(5); slides.append(s)

picture_slide("States: an account and an ownership period", "state_account_ownership",
              "An account goes from registered to linked to an owner; an ownership period is open until it gets an end date.", "State machine diagrams for an account and an ownership period")

# 6 ------------------------------------------------------------------ database
s = Slide(); s.title("The register: 10 tables in PostgreSQL 17")
s.fit("d3c_database_er", 0.6, 1.5, 8.7, 5.1, "Entity-relationship diagram of the 10 database tables")
for i, (h, b) in enumerate([("No overlaps", "An exclusion constraint stops two periods of one owner on one property from overlapping."),
                            ("History is safe", "Foreign keys use RESTRICT, so a property with history cannot be deleted."),
                            ("Ids from the database", "Every id is generated by the database, and every foreign key has an index.")]):
    callout(s, 9.6, 1.6 + i * 1.65, 3.15, h, b)
s.footer(6); slides.append(s)

# 7 ------------------------------------------------------------------ rules
s = Slide(); s.title("Rules that keep the register honest")
rules = [("Person or company", "An owner is exactly one of the two, never both.", "Database"),
         ("Shares up to 100%", "Each share is above 0 and at most 100. The current shares of one property add up to at most 100.", "Database and Java"),
         ("No overlapping periods", "One owner cannot hold the same property twice at the same time.", "Database"),
         ("Close, then open", "A change sets the old row's end date to the day before, then inserts the new row, in one transaction.", "Java"),
         ("Buildings need an owned parcel", "A building can only be registered on a parcel that already has an owner.", "Java"),
         ("History stays", "Foreign keys refuse deletes where ownership history exists.", "Database")]
for i, (h, b, where) in enumerate(rules):
    x, y = 0.6 + (i % 3) * 4.15, 1.55 + (i // 3) * 2.7
    s.shape(x, y, 3.9, 2.5, fill=TINT, r=0.15, name=f"Rule {i+1}")
    badge(s, x + 0.2, y + 0.2, i + 1, 0.46, size=15)
    s.text(x + 0.85, y + 0.14, 2.9, 0.6, [P(h, 17, DEEP, True)], anchor="ctr", name=f"Rule {i+1} heading")
    s.text(x + 0.25, y + 0.85, 3.45, 1.2, [P(b, 14, INK)], name=f"Rule {i+1} text")
    s.text(x + 0.25, y + 2.08, 3.4, 0.3, [P("Enforced in: " + where, 12, TEAL, True)], name=f"Rule {i+1} where")
s.footer(7); slides.append(s)

# 8 ------------------------------------------------------------------ backend layers
s = Slide(); s.title("Backend: layers and repository contracts")
s.fit("d3b_class_patterns", 0.6, 1.35, 12.13, 5.0, "Class diagram of the backend: handler, service, repository interfaces, JDBC implementation, exceptions and ConnectionFactory")
s.text(0.6, 6.45, 12.13, 0.5, [P("Repository<T> holds the operations every entity shares; ParcelRepository adds the parcel lookups. Grey boxes are exceptions, and “planned” marks what is not coded yet.", 13, MUTED)], name="Caption")
s.footer(8); slides.append(s)

# 9 ------------------------------------------------------------------ patterns
s = Slide(); s.title("Design patterns in the project")
pats = [("Repository", True, "Hides how the data is stored behind an interface.", "Repository<T>, ParcelRepository"),
        ("Singleton", True, "One shared way to get a database connection.", "ConnectionFactory (holder class)"),
        ("Factory", False, "One place that creates and wires the repositories.", "RepositoryFactory"),
        ("Builder", False, "Builds a Parcel step by step when there are many fields.", "ParcelBuilder"),
        ("DTO", False, "Carries data between the API and the service, not the entity itself.", "ParcelDto")]
for i, (h, done, b, where) in enumerate(pats):
    x = 0.6 + i * 2.46
    s.shape(x, 1.55, 2.28, 4.2, fill=TINT, r=0.15, name=f"{h} card")
    s.text(x + 0.2, 1.75, 1.9, 0.5, [P(h, 20, DEEP, True, font=HEAD)], anchor="ctr", name=f"{h} heading")
    s.shape(x + 0.2, 2.4, 1.1, 0.34, fill=(TEAL if done else AMBER), r=0.17, name=f"{h} status")
    s.text(x + 0.2, 2.4, 1.1, 0.34, [P("In code" if done else "Planned", 12, WHITE if done else DEEP, True, align="c")], anchor="ctr", name=f"{h} status text")
    s.text(x + 0.2, 2.95, 1.9, 1.7, [P(b, 15, INK)], name=f"{h} text")
    s.text(x + 0.2, 4.7, 1.9, 0.95, [P(where, 12, MUTED, italic=True)], name=f"{h} where")
s.shape(0.6, 6.0, 12.13, 0.8, fill=MINT, r=0.12, name="Note band")
s.text(0.85, 6.0, 11.6, 0.8, [P([("Also in code: ", {"bold": True}), ("NotFoundException and RepositoryException, both unchecked, so the service layer never sees a SQLException.", {})], 15, DEEP)], anchor="ctr", name="Note")
s.footer(9); slides.append(s)

# 10 ----------------------------------------------------------------- register parcel flow
s = Slide(); s.title("Registering a parcel: the flow")
s.fit("d2b_register_parcel", 0.6, 1.4, 6.9, 5.3, "Flow chart for registering a parcel", align="l")
steps = ["The clerk fills in the parcel form.", "The service checks the role and validates the input.", "The repository looks up the cadastral number.",
         "New number: the parcel is inserted and returned with its id. Existing number: 409 Conflict."]
for i, t in enumerate(steps):
    y = 1.6 + i * 1.3
    badge(s, 8.0, y + 0.02, i + 1, 0.46, size=15)
    s.text(8.65, y, 4.1, 1.2, [P(t, 16, INK)], name=f"Step {i+1}")
s.footer(10); slides.append(s)

# 11 ----------------------------------------------------------------- register parcel sequence
s = Slide(); s.title("Registering a parcel: who talks to whom")
s.fit("d5b_seq_register_parcel", 0.6, 1.4, 8.6, 5.3, "Sequence diagram for registering a parcel")
for i, (h, b) in enumerate([("findByCadastralNumber", "Returns an Optional, so “not found” is a normal answer: the number is free."),
                            ("insert", "Returns a new Parcel with the generated id. The object you passed in still has none."),
                            ("Errors", "A duplicate number becomes 409 Conflict. A database failure becomes a RepositoryException.")]):
    callout(s, 9.55, 1.6 + i * 1.65, 3.2, h, b, hsize=16)
s.footer(11); slides.append(s)

# 12 ----------------------------------------------------------------- change ownership
s = Slide(); s.title("Changing an owner or a share")
s.fit("d2d_change_ownership", 0.6, 1.4, 4.9, 5.3, "Flow chart for changing ownership", align="l")
s.fit("d5d_seq_change_ownership", 5.8, 1.5, 6.95, 4.5, "Sequence diagram for changing ownership")
s.text(5.8, 6.1, 6.95, 0.8, [P("UPDATE closes the current row (end date = new start − 1 day), then INSERT opens the new one. Both run in one transaction, UPDATE first.", 14, MUTED)], name="Caption")
s.footer(12); slides.append(s)

# 13 ----------------------------------------------------------------- object diagram
s = Slide(); s.title("An example: one parcel, two owners")
s.fit("d4_object", 0.6, 1.4, 8.4, 5.3, "Object diagram: Ion Popescu and Delta Build SRL as co-owners of parcel 100234")
for i, (h, b) in enumerate([("Until 2024-02-29", "Ion Popescu owns 100% of parcel 100234."),
                            ("From 2024-03-01", "Delta Build SRL holds 60% and Ion keeps 40%: two co-owners, 100% in total."),
                            ("Buildings", "Delta Build SRL also owns the house 100234-C1, with its own ownership row.")]):
    callout(s, 9.4, 1.6 + i * 1.65, 3.35, h, b, hsize=16)
s.footer(13); slides.append(s)

# ------------------------------------------------------------------ requests
s = Slide(); s.title("Requests: the owner sends, the clerk decides")
s.fit("state_request", 0.6, 1.5, 8.4, 4.6, "State diagram of a request: pending, then approved, rejected or cancelled", align="l")
for i, (h, b) in enumerate([("Send", "The owner sends the data to register or update a parcel or a building."),
                            ("Review", "A clerk compares it with the register, then approves or rejects it. A rejection needs a reason."),
                            ("Apply", "Only an approval changes the register.")]):
    badge(s, 9.3, 1.72 + i * 1.65, i + 1, 0.46, size=15)
    callout(s, 9.95, 1.65 + i * 1.65, 2.8, h, b, hsize=17, bsize=14)
s.text(0.6, 6.4, 12.1, 0.45, [P("The request tables are in the database. The application code for requests is not written yet.", 14, MUTED)], name="Caption")
s.footer(); slides.append(s)

s = Slide(); s.title("Requests: two more tables")
s.fit("d3e_requests_er", 0.6, 1.4, 8.4, 5.5, "ER diagram of parcel_request and building_request", align="l")
for i, (h, b) in enumerate([("Kept apart", "Proposed values wait in parcel_request and building_request, not in the register."),
                            ("Checked by the database", "Valid sizes and floors, a reviewer for every decision, and a reason for every rejection."),
                            ("History", "Decided requests are kept: who sent what, and who decided.")]):
    callout(s, 9.35, 1.65 + i * 1.65, 3.4, h, b, hsize=17, bsize=14)
s.footer(); slides.append(s)

picture_slide("Requests: who talks to whom", "d5e_seq_request", "On approval, the register and the request status change in one transaction.", "Sequence diagram for sending and reviewing a request")

s = Slide(); s.title("Requests: screens (mock-ups)")
for x, h, img, b in [(0.6, "Owner: send an update", "ui_owner_request", "The cadastral number is fixed. Earlier requests show the clerk\u2019s note."),
                     (6.8, "Clerk: review", "ui_clerk_requests", "The register and the requested values side by side, with the changes marked.")]:
    s.shape(x, 1.5, 5.93, 5.4, fill=TINT, r=0.15, name=f"{h} card")
    s.text(x + 0.25, 1.62, 5.4, 0.45, [P(h, 18, DEEP, True)], anchor="ctr", name=f"{h} heading")
    s.fit(img, x + 0.2, 2.15, 5.53, 3.95, f"Mock-up: {h}")
    s.text(x + 0.25, 6.2, 5.45, 0.6, [P(b, 13, MUTED)], name=f"{h} caption")
s.footer(); slides.append(s)

# 14 ----------------------------------------------------------------- screens
s = Slide(); s.title("Screens (mock-ups)")
screens = [("ui_public_search", "Public search", "Visitors search parcels and buildings. Results show only owned or not owned."),
           ("ui_login", "Log in", "Email and password. The role comes from the account."),
           ("ui_clerk_parcel", "Clerk: parcel form", "Register or edit a parcel together with its land use."),
           ("ui_owner", "Owner: my properties", "Own properties with details and the ownership history.")]
for i, (img, h, b) in enumerate(screens):
    x, y = 0.6 + (i % 2) * 6.15, 1.5 + (i // 2) * 2.75
    s.shape(x, y, 5.98, 2.55, fill=TINT, r=0.15, name=f"{h} card")
    s.fit(img, x + 0.12, y + 0.1, 3.35, 2.35, f"Mock-up: {h}")
    s.text(x + 3.65, y + 0.25, 2.15, 2.1, [P(h, 16, DEEP, True, after=4), P(b, 13, MUTED)], name=f"{h} caption")
s.footer(14); slides.append(s)

# ------------------------------------------------------------------ account screens
s = Slide(); s.title("Log in, register and menus (mock-ups)")
for i, (img, h, b) in enumerate([("ui_register", "Register", "Anyone can create an account. It starts as a user."),
                                 ("ui_login_error", "Failed log in", "One message for a wrong email or a wrong password."),
                                 ("ui_menus", "Menu by user", "Each kind of user sees its own menu. The server still checks every request.")]):
    x = 0.6 + i * 4.1
    s.shape(x, 1.55, 3.93, 5.05, fill=TINT, r=0.15, name=f"{h} card")
    s.fit(img, x + 0.1, 1.75, 3.73, 3.2, f"Mock-up: {h}")
    s.text(x + 0.25, 5.15, 3.45, 1.3, [P(h, 18, DEEP, True, after=4), P(b, 14, MUTED)], name=f"{h} caption")
s.footer(); slides.append(s)

# 14b ---------------------------------------------------------------- planned: parcel plan view
s = Slide(); s.title("Planned: a graphical view of the parcel")
s.fit("ui_parcel_plan", 0.6, 1.4, 7.0, 5.3, "Mock-up of the planned plan view: one parcel drawn with the buildings on it", align="l")
s.shape(8.1, 1.55, 1.1, 0.34, fill=AMBER, r=0.17, name="Planned chip")
s.text(8.1, 1.55, 1.1, 0.34, [P("Planned", 12, DEEP, True, align="c")], anchor="ctr", name="Planned chip text")
for i, (h, b) in enumerate([("What it shows", "One parcel drawn as a shape, with its buildings on it. Colours tell owned from not owned, and a click opens the building."),
                            ("Same access levels", "Visitors see only owned or not owned, never names or prices. Owners and clerks see more, as on the other screens."),
                            ("To decide", "Parcel boundaries and building positions must be stored. How to store them is still open.")]):
    callout(s, 8.1, 2.2 + i * 1.6, 4.6, h, b, hsize=17, bsize=14)
s.footer(15); slides.append(s)

# 14c ---------------------------------------------------------------- planned: bird's-eye map
s = Slide(); s.title("Planned: a bird's-eye view of the register")
s.fit("ui_parcel_map", 0.6, 1.4, 7.0, 5.3, "Mock-up of the planned map: street map with parcel boundaries drawn on top, coloured owned or not owned", align="l")
s.shape(8.1, 1.55, 1.1, 0.34, fill=AMBER, r=0.17, name="Planned chip")
s.text(8.1, 1.55, 1.1, 0.34, [P("Planned", 12, DEEP, True, align="c")], anchor="ctr", name="Planned chip text")
for i, (h, b) in enumerate([("Many parcels at once", "Each parcel is a shape, coloured owned or not owned. Search and the status filter narrow what is shown."),
                            ("From the map to the plan", "A click selects a parcel and shows its details. From there the plan view opens, with the buildings on it."),
                            ("To decide", "A real map: a map library such as Leaflet with street tiles underneath, and each parcel's boundary stored as coordinates and drawn on top.")]):
    callout(s, 8.1, 2.2 + i * 1.6, 4.6, h, b, hsize=17, bsize=14)
s.footer(16); slides.append(s)

# ----------------------------------------------------------------- future features (dark)
s = Slide(DEEP, dark=True); s.title("Features that might come later", WHITE)
future = [("Map views", "The plan view of a parcel and the bird\u2019s-eye map, on stored boundary coordinates."),
          ("Document uploads", "Deeds and survey plans attached to a request."),
          ("Meters and readings", "Meters attached to buildings, with their readings over time."),
          ("Audit log", "A record of who changed what, and when."),
          ("Account emails", "Email confirmation at registration and password reset."),
          ("Extracts and reports", "Printable extracts for a property, and reports on the register.")]
for i, (h, body) in enumerate(future):
    x, y = 0.6 + (i % 3) * 4.15, 1.6 + (i // 3) * 2.65
    s.shape(x, y, 3.9, 2.4, fill="164B4B", r=0.15, name=f"{h} card")
    badge(s, x + 0.25, y + 0.25, i + 1, 0.46, size=15)
    s.text(x + 0.9, y + 0.2, 2.85, 0.56, [P(h, 18, WHITE, True)], anchor="ctr", name=f"{h} heading")
    s.text(x + 0.25, y + 1.0, 3.4, 1.2, [P(body, 16, "C9E3DF")], name=f"{h} text")
s.footer(); slides.append(s)

# ----------------------------------------------------------------- appendix
s = Slide(DEEP, dark=True)
s.text(0.8, 2.6, 11.7, 1.1, [P("Appendix", 54, WHITE, True, font=HEAD)], anchor="ctr", title=True, name="Title")
s.text(0.8, 3.9, 11.7, 0.8, [P("More flows, sequences and structure diagrams", 22, "C9E3DF")], name="Subtitle")
s.footer(); slides.append(s)
picture_slide("Flow: log in", "d2a_login", "The password is checked against its stored BCrypt hash.", "Flow chart for logging in")
picture_slide("Flow: search the register", "d2c_search", "What the result shows depends on who is searching.", "Flow chart for searching the register")
picture_slide("Sequence: log in", "d5a_seq_login", "Success returns a token and the role; failure returns 401 Unauthorized.", "Sequence diagram for logging in")
picture_slide("Sequence: view the ownership history", "d5c_seq_ownership_history", "The service checks that the parcel belongs to the logged-in owner; otherwise 403 Forbidden.", "Sequence diagram for viewing the ownership history")
picture_slide("Package diagram", "pkg_packages", "Java packages of the backend, Angular modules of the frontend and their dependencies.", "Package diagram")
picture_slide("Component diagram", "cmp_components", "Deployable components, connected by REST and JSON, and by JDBC.", "Component diagram")
picture_slide("Communication diagram: register a parcel", "com_register_parcel", "The register-a-parcel scenario as numbered messages between objects.", "Communication diagram for registering a parcel")

# ----------------------------------------------------------------- package parts
NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"')
HDR = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

def theme():
    fills = '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>' * 3
    lns = '<a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln>' * 3
    eff = '<a:effectStyle><a:effectLst/></a:effectStyle>' * 3
    return (f'{HDR}<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="Cadastru"><a:themeElements>'
            f'<a:clrScheme name="Cadastru"><a:dk1><a:srgbClr val="{INK}"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1><a:dk2><a:srgbClr val="{DEEP}"/></a:dk2><a:lt2><a:srgbClr val="{TINT}"/></a:lt2>'
            f'<a:accent1><a:srgbClr val="{TEAL}"/></a:accent1><a:accent2><a:srgbClr val="{AMBER}"/></a:accent2><a:accent3><a:srgbClr val="2F5C99"/></a:accent3><a:accent4><a:srgbClr val="6B3FA0"/></a:accent4>'
            f'<a:accent5><a:srgbClr val="1E7B4B"/></a:accent5><a:accent6><a:srgbClr val="B42318"/></a:accent6><a:hlink><a:srgbClr val="2F5C99"/></a:hlink><a:folHlink><a:srgbClr val="6B3FA0"/></a:folHlink></a:clrScheme>'
            f'<a:fontScheme name="Cadastru"><a:majorFont><a:latin typeface="{HEAD}"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont><a:minorFont><a:latin typeface="{BODY}"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont></a:fontScheme>'
            f'<a:fmtScheme name="Cadastru"><a:fillStyleLst>{fills}</a:fillStyleLst><a:lnStyleLst>{lns}</a:lnStyleLst><a:effectStyleLst>{eff}</a:effectStyleLst><a:bgFillStyleLst>{fills}</a:bgFillStyleLst></a:fmtScheme>'
            '</a:themeElements></a:theme>')

TITLE_SP = ('<p:sp><p:nvSpPr><p:cNvPr id="2" name="Title"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="title"/></p:nvPr></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{emu(0.6)}" y="{emu(0.42)}"/><a:ext cx="{emu(12.13)}" cy="{emu(0.85)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
            '<p:txBody><a:bodyPr anchor="ctr"/><a:lstStyle/><a:p><a:r><a:rPr lang="en-US"/><a:t>Click to edit the title</a:t></a:r></a:p></p:txBody></p:sp>')
GRP = '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'

master = (f'{HDR}<p:sldMaster {NS}><p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill><a:effectLst/></p:bgPr></p:bg><p:spTree>{GRP}{TITLE_SP}</p:spTree></p:cSld>'
          '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
          '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
          f'<p:txStyles><p:titleStyle><a:lvl1pPr algn="l"><a:defRPr sz="3200" b="1"><a:solidFill><a:srgbClr val="{DEEP}"/></a:solidFill><a:latin typeface="{HEAD}"/></a:defRPr></a:lvl1pPr></p:titleStyle>'
          f'<p:bodyStyle><a:lvl1pPr><a:defRPr sz="1800"><a:solidFill><a:srgbClr val="{INK}"/></a:solidFill><a:latin typeface="{BODY}"/></a:defRPr></a:lvl1pPr></p:bodyStyle>'
          '<p:otherStyle><a:defPPr><a:defRPr lang="en-US"/></a:defPPr></p:otherStyle></p:txStyles></p:sldMaster>')
layout = (f'{HDR}<p:sldLayout {NS} type="titleOnly" preserve="1"><p:cSld name="Title Only"><p:spTree>{GRP}'
          '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Title"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="title"/></p:nvPr></p:nvSpPr><p:spPr/>'
          '<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:rPr lang="en-US"/><a:t>Click to edit the title</a:t></a:r></a:p></p:txBody></p:sp>'
          '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>')

def rels(items):
    return HDR + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + "".join(
        f'<Relationship Id="{i}" Type="{REL}/{t}" Target="{tg}"/>' for i, t, tg in items) + '</Relationships>'

def build():
    media, parts = {}, {}
    for n, sl in enumerate(slides, 1):
        items = [("rId1", "slideLayout", "../slideLayouts/slideLayout1.xml")]
        for rid, path in sl.rels:
            name = media.setdefault(path, f"image{len(media)+1}.png")
            items.append((rid, "image", f"../media/{name}"))
        parts[f"ppt/slides/slide{n}.xml"] = sl.xml()
        parts[f"ppt/slides/_rels/slide{n}.xml.rels"] = rels(items)
    ct = (f'{HDR}<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'
          '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>'
          '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>'
          '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>'
          '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>'
          '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
          '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
          + "".join(f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>' for i in range(1, len(slides)+1)) + '</Types>')
    sldids = "".join(f'<p:sldId id="{255+i}" r:id="rId{i+2}"/>' for i in range(1, len(slides)+1))
    pres = (f'{HDR}<p:presentation {NS}><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst><p:sldIdLst>{sldids}</p:sldIdLst>'
            f'<p:sldSz cx="{emu(W)}" cy="{emu(H)}"/><p:notesSz cx="6858000" cy="9144000"/></p:presentation>')
    pres_rels = rels([("rId1", "slideMaster", "slideMasters/slideMaster1.xml")] + [(f"rId{i+2}", "slide", f"slides/slide{i}.xml") for i in range(1, len(slides)+1)]
                     + [(f"rId{len(slides)+3}", "theme", "theme/theme1.xml")])
    root_rels = rels([("rId1", "officeDocument", "ppt/presentation.xml")]).replace("</Relationships>",
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
        f'<Relationship Id="rId3" Type="{REL}/extended-properties" Target="docProps/app.xml"/></Relationships>')
    core = (f'{HDR}<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
            'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>Cadastru</dc:title><dc:subject>Land, buildings and ownership register</dc:subject></cp:coreProperties>')
    app = f'{HDR}<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>Microsoft Office PowerPoint</Application><Slides>{len(slides)}</Slides></Properties>'
    if os.path.exists(OUT): os.remove(OUT)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct); z.writestr("_rels/.rels", root_rels); z.writestr("docProps/core.xml", core); z.writestr("docProps/app.xml", app)
        z.writestr("ppt/presentation.xml", pres); z.writestr("ppt/_rels/presentation.xml.rels", pres_rels)
        z.writestr("ppt/slideMasters/slideMaster1.xml", master); z.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels", rels([("rId1", "slideLayout", "../slideLayouts/slideLayout1.xml"), ("rId2", "theme", "../theme/theme1.xml")]))
        z.writestr("ppt/slideLayouts/slideLayout1.xml", layout); z.writestr("ppt/slideLayouts/_rels/slideLayout1.xml.rels", rels([("rId1", "slideMaster", "../slideMasters/slideMaster1.xml")]))
        z.writestr("ppt/theme/theme1.xml", theme())
        for name, xml in parts.items(): z.writestr(name, xml)
        for path, name in media.items(): z.write(path, f"ppt/media/{name}")
    print(OUT, f"{os.path.getsize(OUT)/1e6:.1f} MB", len(slides), "slides")

if __name__ == "__main__":
    build()
