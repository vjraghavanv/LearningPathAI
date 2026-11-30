"""
BRIEF: Before/after architecture diagrams for the LearningPath AI
Well-Architected quick-win fixes. One shared layout so both images align
box-for-box. Neutral = unchanged, green = added/strengthened, red dashed =
removed. Vector SVG (source of truth) + PNG export via rsvg-convert.
Run:  python3 make_diagrams.py   (writes architecture-before.svg/.png and
architecture-after.svg/.png next to this file)
"""
from __future__ import annotations

import os
import shutil
import subprocess
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1600, 1000

C = {
    "bg": "#f7f9fc", "ink": "#16202c", "muted": "#5b6878",
    "box": "#ffffff", "edge": "#9aa7b6",
    "aws_orange": "#ff9900", "zone": "#eef2f7",
    "new": "#1a7f37", "new_fill": "#e7f6ec",
    "gone": "#c62828", "gone_fill": "#fdecec",
    "warn": "#b26a00", "warn_fill": "#fff4e0",
}


def box(x, y, w, h, title, sub="", kind="same", ident=""):
    stroke = {"same": C["edge"], "new": C["new"], "gone": C["gone"], "warn": C["warn"]}[kind]
    fill = {"same": C["box"], "new": C["new_fill"], "gone": C["gone_fill"], "warn": C["warn_fill"]}[kind]
    dash = ' stroke-dasharray="7 5"' if kind == "gone" else ""
    sw = 2.4 if kind in ("new", "gone", "warn") else 1.4
    out = [f'<g id="{ident}">',
           f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash} filter="url(#sh)"/>',
           f'<text x="{x + w / 2}" y="{y + (h / 2 if not sub else h / 2 - 8)}" text-anchor="middle" dominant-baseline="middle" font-size="16" font-weight="600" fill="{C["ink"]}">{escape(title)}</text>']
    for i, line in enumerate(sub.split("\n") if sub else []):
        out.append(f'<text x="{x + w / 2}" y="{y + h / 2 + 12 + i * 16}" text-anchor="middle" font-size="12.5" fill="{C["muted"]}">{escape(line)}</text>')
    if kind == "gone":
        out.append(f'<line x1="{x + 8}" y1="{y + 8}" x2="{x + w - 8}" y2="{y + h - 8}" stroke="{C["gone"]}" stroke-width="1.2" opacity=".35"/>')
    out.append("</g>")
    return "\n".join(out)


def arrow(x1, y1, x2, y2, label="", kind="same", dashed=False):
    col = {"same": C["edge"], "new": C["new"], "gone": C["gone"], "warn": C["warn"]}[kind]
    mk = {"same": "a", "new": "an", "gone": "ag", "warn": "aw"}[kind]
    d = ' stroke-dasharray="6 5"' if dashed or kind == "gone" else ""
    s = [f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{2 if kind != "same" else 1.6}"{d} marker-end="url(#{mk})"/>']
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        s.append(f'<rect x="{mx - len(label) * 3.6 - 6}" y="{my - 11}" width="{len(label) * 7.2 + 12}" height="20" rx="5" fill="{C["bg"]}" opacity=".92"/>')
        s.append(f'<text x="{mx}" y="{my + 4}" text-anchor="middle" font-size="12" fill="{col if kind != "same" else C["muted"]}">{escape(label)}</text>')
    return "\n".join(s)


def zone(x, y, w, h, label):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{C["zone"]}" stroke="{C["aws_orange"]}" stroke-width="1.2" stroke-dasharray="3 4"/>'
            f'<text x="{x + 14}" y="{y + 22}" font-size="13" font-weight="600" fill="{C["warn"]}">{escape(label)}</text>')


def legend(after: bool):
    items = [("same", "Unchanged")]
    items += [("new", "Added or strengthened by the fixes"), ("warn", "Still open (next phase)")] if after else [("warn", "Risk found by the review"), ("gone", "Missing in this version")]
    out, x = [], 40
    for kind, text in items:
        out.append(box(x, 945, 26, 22, "", kind=kind))
        out.append(f'<text x="{x + 34}" y="{961}" font-size="13" fill="{C["ink"]}">{escape(text)}</text>')
        x += 60 + len(text) * 7
    return "\n".join(out)


def diagram(after: bool) -> str:
    k = (lambda before, aft: aft if after else before)
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Inter, Segoe UI, Helvetica, Arial, sans-serif">',
         "<defs>",
         '<filter id="sh" x="-5%" y="-5%" width="110%" height="120%"><feDropShadow dx="0" dy="1.5" stdDeviation="1.5" flood-opacity=".12"/></filter>']
    for mk, col in (("a", C["edge"]), ("an", C["new"]), ("ag", C["gone"]), ("aw", C["warn"])):
        p.append(f'<marker id="{mk}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>')
    p.append("</defs>")
    p.append(f'<rect id="background" width="{W}" height="{H}" fill="{C["bg"]}"/>')
    title = "LearningPath AI: architecture AFTER the Well-Architected quick wins" if after else "LearningPath AI: architecture BEFORE (as reviewed, main @ 217629c)"
    p.append(f'<text x="40" y="48" font-size="26" font-weight="700" fill="{C["ink"]}">{escape(title)}</text>')
    p.append(f'<text x="40" y="74" font-size="14" fill="{C["muted"]}">{escape("Derived from infrastructure/learningpath_ai/learningpath_ai_stack.py and the synthesized CloudFormation template")}</text>')

    # --- zones
    p.append(zone(300, 100, 1000, 820, "AWS account  (us-east-1)"))

    # --- left: users + delivery
    p.append(box(40, 130, 220, 70, "Learner (browser)", "React + Vite SPA", ident="user"))
    p.append(box(40, 240, 220, 92, "GitHub repository",
                 k("6,344 tracked files\n.env + dev token committed", "131 tracked files\n.gitignore, no .env"),
                 kind=k("warn", "new"), ident="repo"))
    p.append(box(40, 372, 220, 92, "GitHub Pages",
                 k("publishes WHOLE repo\non every push", "manual, frontend/dist\nonly (mock API)"),
                 kind=k("warn", "new"), ident="pages"))
    p.append(box(40, 504, 220, 104, "CI quality gate",
                 k("none: tests never run,\nmanual cdk deploy", "pytest, vitest, cdk synth\n+ assertions, pip/npm audit,\ngitleaks, Dependabot"),
                 kind=k("warn", "new"), ident="ci"))
    p.append(arrow(150, 332, 150, 372, k("path: '.'", "dist only"), kind=k("warn", "new")))

    # --- edge
    p.append(box(330, 130, 230, 70, "AWS Amplify", "React hosting (main branch)", ident="amplify"))
    p.append(arrow(260, 165, 330, 165))
    p.append(box(330, 240, 230, 120, "AWS WAF web ACL",
                 k("1 rule: CommonRuleSet\nno rate limit, no logs", "3 rules: Common,\nKnownBadInputs,\nper-IP rate limit (300/5 min)"),
                 kind=k("warn", "new"), ident="waf"))
    p.append(box(600, 240, 250, 120, "API Gateway (REST, prod)",
                 k("CORS: * (any origin)\nno access logs, no tracing", "CORS: Amplify origin only\nJSON access logs\nX-Ray tracing on"),
                 kind=k("warn", "new"), ident="apigw"))
    p.append(box(600, 130, 250, 70, "Lambda TOKEN authorizer",
                 "accepts any Bearer token\n(F01: next phase, Cognito)", kind="warn", ident="authz"))
    p.append(arrow(260, 180, 330, 290, "HTTPS + Bearer"))
    p.append(arrow(560, 300, 600, 300))
    p.append(arrow(725, 240, 725, 200, ""))

    # --- compute
    p.append(box(330, 410, 520, 150,
                 k("Lambda functions: 15 defined", "Lambda functions: 8 defined"),
                 k("7 inline placeholders + 7 real with the SAME names\n(CloudFormation E3019 x14) + authorizer\nbundler crashed on synth: real code never packaged",
                   "7 domain handlers + authorizer, unique names\nX-Ray active on all 8 · real code bundled (jsii fix)\nALLOWED_ORIGIN env · Bedrock client timeouts"),
                 kind=k("warn", "new"), ident="lambdas"))
    p.append(arrow(725, 360, 725, 410, "proxy integration"))

    # --- async
    p.append(box(330, 610, 250, 92, "Async invokes",
                 k("analyzer + planner invoked async\nno failure destination", "on_failure → SQS, max age 1 h,\n2 retries"),
                 kind=k("warn", "new"), ident="async"))
    p.append(box(330, 750, 250, 92, "SQS failure queue", k("not defined", "LearningPathAI-AsyncFailures\nSSE, TLS-only, 14 d retention"),
                 kind="new" if after else "gone", ident="dlq"))
    if not after:
        p.append(f'<text x="455" y="860" text-anchor="middle" font-size="12" fill="{C["gone"]}">did not exist: failed events dropped</text>')
    p.append(arrow(455, 560, 455, 610))
    p.append(arrow(455, 702, 455, 750, k("lost", "failed events"), kind=k("gone", "new")))
    p.append(box(620, 610, 230, 92, "EventBridge", "midnight UTC → progress-tracker", ident="events"))
    p.append(arrow(735, 610, 735, 560))

    # --- data + AI
    p.append(box(900, 410, 230, 90, "Amazon DynamoDB", k("single table, PITR\nqueries read page 1 only", "single table, PITR\nqueries follow LastEvaluatedKey"),
                 kind=k("warn", "new"), ident="ddb"))
    p.append(box(900, 540, 230, 92, "Amazon Bedrock", k("Nova Lite (Converse)\nno client timeouts", "Nova Lite (Converse)\nsync 3 s/20 s ×1 · async 3 s/10 s ×2"),
                 kind=k("warn", "new"), ident="bedrock"))
    p.append(arrow(850, 455, 900, 455, "read/write"))
    p.append(arrow(850, 530, 900, 580, "Converse"))

    # --- observability
    p.append(box(1160, 130, 140, 70, "AWS X-Ray", "service map", kind="new" if after else "gone", ident="xray"))
    p.append(box(1160, 240, 140, 92, "CloudWatch", k("Logs: Lambda only", "Logs: Lambda,\nAPI access, WAF"), kind=k("same", "new"), ident="logs"))
    p.append(box(900, 670, 230, 120, "CloudWatch alarms",
                 k("7 × Lambda error rate\n1 of 1 datapoint", "7 × Lambda error rate (3 of 5)\n+ API 5XX, API p95 > 3 s,\n+ async failure queue = 10"),
                 kind=k("warn", "new"), ident="alarms"))
    p.append(box(1160, 670, 140, 120, "SNS topic", k("0 subscribers:\nalerts reach\nno one", "1 email\nsubscriber via\nAlertEmail param"),
                 kind=k("warn", "new"), ident="sns"))
    p.append(arrow(1130, 730, 1160, 730))
    p.append(box(1160, 830, 140, 60, "On-call email", "", kind="new" if after else "gone", ident="email"))
    p.append(arrow(1230, 790, 1230, 830, "", kind=k("gone", "new")))
    p.append(arrow(850, 280, 1160, 280, k("Lambda logs only", "access + WAF + Lambda logs"), kind=k("same", "new")))
    p.append(arrow(850, 165, 1160, 165, k("no traces", "traces: API + 8 functions"), kind=k("gone", "new")))

    # --- scorecard strip
    rows = [("Lambda functions", "15", "8"), ("Duplicate names (E3019)", "14 warnings", "0"),
            ("Functions traced", "0 / 15", "8 / 8"), ("WAF rules / logging", "1 / off", "3 / on"),
            ("Alarms / SNS subscribers", "7 / 0", "10 / 1"), ("Async failure destinations", "0", "3"),
            ("Tracked files in git", "6,344", "131"), ("Tests, all suites", "511 pass · 7 fail", "525 pass · 0 fail")]
    p.append(f'<rect x="1320" y="100" width="250" height="{60 + len(rows) * 52}" rx="12" fill="{C["box"]}" stroke="{C["edge"]}"/>')
    p.append(f'<text x="1340" y="130" font-size="15" font-weight="700" fill="{C["ink"]}">{"Measured " + ("after" if after else "before")}</text>')
    for i, (name, b, a) in enumerate(rows):
        y = 160 + i * 52
        p.append(f'<text x="1340" y="{y}" font-size="12.5" fill="{C["muted"]}">{escape(name)}</text>')
        p.append(f'<text x="1340" y="{y + 22}" font-size="17" font-weight="700" fill="{C["new"] if after else C["warn"]}">{escape(a if after else b)}</text>')
    p.append(legend(after))
    p.append("</svg>")
    return "\n".join(p)


def main() -> None:
    for name, after in (("architecture-before", False), ("architecture-after", True)):
        svg = os.path.join(HERE, name + ".svg")
        with open(svg, "w", encoding="utf-8") as f:
            f.write(diagram(after))
        if shutil.which("rsvg-convert"):
            subprocess.run(["rsvg-convert", "-z", "1.25", "-o", os.path.join(HERE, name + ".png"), svg], check=True)
        print("wrote", svg)


if __name__ == "__main__":
    main()
