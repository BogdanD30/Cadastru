"""Diagrams and mock-ups for the requests feature (docs/sql/03_requests.sql):
the owner sends the data of a parcel or a building, the clerk approves or rejects it.
Run:  python3 gen_requests.py"""
import os
from lib import *
from gen_diagrams import M
from gen_extra import window, navbar, field, button, table, state_box

BUILD = os.environ.get("BUILD", os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")))
import gen_extra; gen_extra.BUILD = BUILD

def requests_er():
    S = Svg(1140, 760)
    common_a = [("PK", "id", "integer"), ("FK", "account_id", "integer"), ("", "request_type", "new, update"), ("", "status", "4 values")]
    common_z = [("", "note", "varchar, NULL"), ("", "submitted_at", "timestamptz"), ("FK", "reviewed_by", "integer, NULL"), ("", "reviewed_at", "timestamptz, NULL"), ("", "review_note", "varchar, NULL")]
    pr = tablebox(S, 360, 20, 330, "parcel_request", common_a + [("FK", "parcel_id", "integer, NULL"), ("", "cadastral_number", "varchar, NULL"), ("", "address", "varchar(50)"), ("", "size_sqm", "numeric(10,2)"), ("FK", "land_use_id", "integer")] + common_z, "purple")
    br = tablebox(S, 360, 375, 330, "building_request", common_a + [("FK", "building_id", "integer, NULL"), ("FK", "parcel_id", "integer, NULL"), ("", "cadastral_number", "varchar, NULL"), ("FK", "building_type_id", "integer"), ("", "size_sqm", "numeric(10,2)"), ("", "usable_area_sqm", "numeric(10,2)"), ("", "floors", "smallint"), ("", "year_built", "smallint")] + common_z, "purple")
    acc = tablebox(S, 20, 300, 220, "account", [("PK", "id", "integer"), ("", "email", "varchar"), ("", "role", "user, clerk")], "green")
    par = tablebox(S, 880, 120, 246, "parcel", [("PK", "id", "integer"), ("UQ", "cadastral_number", "")], "blue")
    lu = tablebox(S, 880, 250, 246, "land_use", [("PK", "id", "integer"), ("UQ", "name", "")], "grey")
    bld = tablebox(S, 880, 470, 246, "building", [("PK", "id", "integer"), ("FK", "parcel_id", "")], "blue")
    bt = tablebox(S, 880, 600, 246, "building_type", [("PK", "id", "integer"), ("UQ", "name", "")], "grey")
    # account: sends and reviews both kinds of request
    for tgt, f, ya, x, label in [(pr, .25, .2, 290, "sends"), (pr, .75, .4, 320, "reviews"), (br, .15, .65, 320, "sends"), (br, .8, .85, 290, "reviews")]:
        a = acc.a("r", ya); b = tgt.a("l", f)
        S.poly([a, (x, a[1]), (x, b[1]), b]); S.label(352, b[1]-6, label, 11, "end", MUTED, False, True)
    def link(src, f, dst, x, g=.5, label=None):
        a = src.a("r", f); b = dst.a("l", g)
        S.poly([a, (x, a[1]), (x, b[1]), b], end="arrow")
        if label: S.label(src.x+src.w+6, a[1]-5, label, 10.5, "start", MUTED, False, True)
    link(pr, .30, par, 800, .5, "parcel_id")
    link(pr, .62, lu, 840, .5, "land_use_id")
    link(br, .15, par, 760, .8, "parcel_id")
    link(br, .45, bld, 800, .5, "building_id")
    link(br, .72, bt, 840, .5, "building_type_id")
    S.rect(20, 500, 250, 200, "#FFFBEB", "#B7791F", 1.2, 6, dash="5 3")
    S.text(32, 523, "Rules in the database", 12.5, "start", True, INK)
    for i, t in enumerate(["update: names the parcel or building,", "   never a new cadastral number", "new: the target is set only when approved", "approved / rejected: reviewer and time", "rejected: a reason is required", "one pending update per account", "   and property"]):
        S.text(32, 548+i*20, t, 11.5, "start", False, INK, maxw=232)
    return export(S, "d3e_requests_er", BUILD)

def request_state():
    S = Svg(900, 400)
    S.add(f'<circle cx="70" cy="190" r="10" fill="{INK}"/>')
    pen = state_box(S, 220, 158, 200, 64, "Pending", "waiting for the clerk", "#FFF4D6", C["dec_s"])
    ok = state_box(S, 620, 40, 220, 64, "Approved", "register is changed", "#E7F5EC", C["ok_s"])
    no = state_box(S, 620, 158, 220, 64, "Rejected", "reason given, no change", "#FDECEC", C["err_s"])
    can = state_box(S, 620, 280, 220, 64, "Cancelled", "no change", "#F3F4F6", C["grey_s"])
    S.poly([(80, 190), pen.a("l")], end="arrow"); S.label(150, 180, "send", 12, "middle", INK, False, True)
    S.poly([pen.a("t"), (320, 72), ok.a("l")], end="arrow"); S.label(470, 63, "clerk approves", 12, "middle", INK, False, True)
    S.poly([pen.a("r"), no.a("l")], end="arrow"); S.label(520, 180, "clerk rejects", 12, "middle", INK, False, True)
    S.poly([pen.a("b"), (320, 312), can.a("l")], end="arrow"); S.label(470, 303, "sender cancels", 12, "middle", INK, False, True)
    S.text(450, 385, "Only a pending request can change state. The other three are final and are kept as history.", 12, "middle", False, MUTED, True)
    return export(S, "state_request", BUILD)

def request_sequence():
    parts = [("Owner\n/ Clerk", "actor"), ("Angular UI", "ui"), ("RequestHandler", "handler"), ("RequestService", "service"), ("Request\nRepository", "repo"), ("PostgreSQL", "db")]
    m = [M(1,0,1,"owner: fill in and send"), M(2,1,2,"POST /api/requests"), M(3,2,3,"submit(dto, account)"), M(4,3,3,"may this account send it?","self"), M(5,3,4,"insert(request)"), M(6,4,5,"INSERT pending"), M(7,2,1,"201 Created","ret"),
         M(8,0,1,"clerk: decide on a request"), M(9,1,2,"POST .../{id}/review"), M(10,3,3,"check role = clerk","self"),
         M(11,3,4,"apply to register"), M(12,4,5,"INSERT or UPDATE"), M(13,3,4,"markApproved(id)"), M(14,4,5,"UPDATE, COMMIT"),
         M(15,3,4,"markRejected(id, reason)"), M(16,4,5,"UPDATE request only")]
    fr = [dict(kind="alt", start=10, end=15, cond="clerk approves (one transaction)", else_at=14, else_cond="clerk rejects", x1=0, x2=5)]
    return export(sequence(parts, m, fr), "d5e_seq_request", BUILD)

def request_form():
    S = Svg(600, 470); window(S, "", "https://cadastru.example/my-properties/100234/request")
    navbar(S, ["Search", "My properties", "My requests", "Log out"], "My properties", "Ion Popescu")
    S.text(30, 106, "Send an update: parcel 100234", 16, "start", True, INK)
    S.text(30, 123, "The register changes only after a clerk approves your request.", 11.5, "start", False, MUTED)
    field(S, 30, 144, 240, "Cadastral number (cannot change)", "100234"); field(S, 290, 144, 270, "Address *", "Str. Florilor 5A")
    field(S, 30, 196, 240, "Size (m2) *", "462.00"); field(S, 290, 196, 270, "Land use *", "Residential", True)
    field(S, 30, 248, 530, "Note for the clerk", "New measurement from the surveyor, October 2026.")
    button(S, 30, 292, 130, "Send request"); button(S, 172, 292, 100, "Cancel", False)
    S.text(30, 346, "My requests for this parcel", 13, "start", True, INK)
    table(S, 30, 356, ["Sent", "Type", "Status", "Clerk's note"], [["2026-09-02", "Update", "Rejected", "Plan is missing a signature"], ["2026-03-14", "Update", "Approved", ""]], [100, 80, 90, 260])
    return export(S, "ui_owner_request", BUILD)

def review_screen():
    S = Svg(600, 470); window(S, "", "https://cadastru.example/clerk/requests"); navbar(S, ["Parcels", "Buildings", "Owners", "Ownership", "Requests", "Log out"], "Requests")
    S.text(30, 112, "Pending requests", 16, "start", True, INK)
    table(S, 30, 124, ["Sent", "From", "About", "Type"], [["2026-11-26", "ion@example.com", "Parcel 100234", "Update"], ["2026-11-25", "ana@example.com", "New building on 100301", "New"]], [90, 160, 190, 90])
    S.text(30, 224, "Parcel 100234: compare before you decide", 13, "start", True, INK)
    table(S, 30, 234, ["Field", "In the register", "Requested"], [["Address", "Str. Florilor 5", "Str. Florilor 5A"], ["Size (m2)", "450.00", "462.00"], ["Land use", "Residential", "Residential"]], [120, 205, 205])
    for row in (0, 1): S.rect(355, 260+row*26, 205, 26, "none", "#B7791F", 2, 0)
    S.text(30, 356, "Note: New measurement from the surveyor, October 2026.", 11.5, "start", False, MUTED, True)
    field(S, 30, 374, 530, "Your note (required to reject)", "")
    button(S, 30, 414, 110, "Approve"); button(S, 150, 414, 110, "Reject", False)
    return export(S, "ui_clerk_requests", BUILD)

if __name__ == "__main__":
    for f in (requests_er, request_state, request_sequence, request_form, review_screen):
        f(); print(f.__name__, "ok")
