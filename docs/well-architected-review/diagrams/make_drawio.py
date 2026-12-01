"""
BRIEF: Before/after AWS architecture diagrams for the LearningPath AI
Well-Architected article, as draw.io files using the official AWS
Architecture Icons stencils (shape=mxgraph.aws4.resourceIcon / resIcon=...).
One shared layout; callouts state what each fix changed. C4 container level.
Run: python3 make_drawio.py  -> architecture-before.drawio, architecture-after.drawio
"""
from __future__ import annotations

import os
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))

# AWS category colours (AWS Architecture Icons, flat style)
CAT = {
    "frontend": "#DD344C", "security": "#DD344C", "network": "#8C4FFF",
    "compute": "#ED7100", "database": "#C925D1", "devtools": "#C925D1",
    "integration": "#E7157B", "management": "#E7157B", "ml": "#01A88D",
}
GREEN, RED, AMBER, INK = "#1D8102", "#D13212", "#B26A00", "#232F3E"


class D:
    def __init__(self):
        self.cells: list[str] = []
        self.n = 2

    def _id(self):
        self.n += 1
        return f"c{self.n}"

    def icon(self, x, y, res, cat, label, size=60):
        i = self._id()
        style = (f"sketch=0;points=[[0,0,0],[0.25,0,0],[0.5,0,0],[0.75,0,0],[1,0,0],[0,1,0],[0.25,1,0],[0.5,1,0],[0.75,1,0],[1,1,0],"
                 f"[0,0.25,0],[0,0.5,0],[0,0.75,0],[1,0.25,0],[1,0.5,0],[1,0.75,0]];outlineConnect=0;fontColor={INK};"
                 f"fillColor={CAT[cat]};strokeColor=#ffffff;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;"
                 f"html=1;fontSize=12;fontStyle=1;aspect=fixed;labelBackgroundColor=#FFFFFF;shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.{res};")
        self.cells.append(f'<mxCell id="{i}" value="{escape(label.replace(chr(10), "<br>"))}" style="{style}" vertex="1" parent="1">'
                          f'<mxGeometry x="{x}" y="{y}" width="{size}" height="{size}" as="geometry"/></mxCell>')
        return i

    def users(self, x, y, label):
        i = self._id()
        style = ("sketch=0;outlineConnect=0;fontColor=#232F3E;gradientColor=none;fillColor=#232F3D;strokeColor=none;dashed=0;"
                 "verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;fontSize=12;fontStyle=1;aspect=fixed;labelBackgroundColor=#FFFFFF;"
                 "pointerEvents=1;shape=mxgraph.aws4.users;")
        self.cells.append(f'<mxCell id="{i}" value="{escape(label.replace(chr(10), "<br>"))}" style="{style}" vertex="1" parent="1">'
                          f'<mxGeometry x="{x}" y="{y}" width="60" height="60" as="geometry"/></mxCell>')
        return i

    def group(self, x, y, w, h, label, kind="cloud"):
        i = self._id()
        gr = {"cloud": "group_aws_cloud_alt", "region": "group_region"}[kind]
        stroke = INK if kind == "cloud" else "#00A4A6"
        dash = "0" if kind == "cloud" else "1"
        style = (f"points=[];outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;fontSize=13;fontStyle=1;container=0;"
                 f"pointerEvents=0;collapsible=0;recursiveResize=0;shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.{gr};"
                 f"strokeColor={stroke};fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor={stroke};dashed={dash};")
        self.cells.append(f'<mxCell id="{i}" value="{escape(label.replace(chr(10), "<br>"))}" style="{style}" vertex="1" parent="1">'
                          f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return i

    def box(self, x, y, w, h, html, color, fill="#FFFFFF", dashed=False, bold=False):
        i = self._id()
        style = (f"rounded=1;whiteSpace=wrap;html=1;arcSize=8;fontSize=11;align=left;verticalAlign=top;spacingLeft=6;spacingTop=2;"
                 f"strokeColor={color};fillColor={fill};fontColor={INK};strokeWidth=1.5;dashed={1 if dashed else 0};"
                 f"{'fontStyle=1;' if bold else ''}")
        self.cells.append(f'<mxCell id="{i}" value="{escape(html)}" style="{style}" vertex="1" parent="1">'
                          f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return i

    def text(self, x, y, w, h, html, size=12, color=INK, bold=False, align="left"):
        i = self._id()
        style = (f"text;html=1;whiteSpace=wrap;fontSize={size};fontColor={color};align={align};verticalAlign=top;"
                 f"{'fontStyle=1;' if bold else ''}")
        self.cells.append(f'<mxCell id="{i}" value="{escape(html)}" style="{style}" vertex="1" parent="1">'
                          f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return i

    def edge(self, s, t, label="", color="#545B64", dashed=False, width=1.5, exit=None, entry=None):
        i = self._id()
        ex = f"exitX={exit[0]};exitY={exit[1]};exitDx=0;exitDy=0;" if exit else ""
        en = f"entryX={entry[0]};entryY={entry[1]};entryDx=0;entryDy=0;" if entry else ""
        style = (f"edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;endFill=1;strokeColor={color};"
                 f"strokeWidth={width};fontSize=11;fontColor={color};labelBackgroundColor=#FFFFFF;dashed={1 if dashed else 0};{ex}{en}")
        self.cells.append(f'<mxCell id="{i}" value="{escape(label)}" style="{style}" edge="1" parent="1" source="{s}" target="{t}">'
                          f'<mxGeometry relative="1" as="geometry"/></mxCell>')
        return i

    def xml(self, name):
        edges = [c for c in self.cells if ' edge="1"' in c]
        verts = [c for c in self.cells if ' edge="1"' not in c]
        body = "".join(edges + verts)
        return ('<mxfile host="drawio" type="device"><diagram id="lp" name="' + name + '">'
                '<mxGraphModel dx="1600" dy="1000" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
                'fold="1" page="0" pageScale="1" pageWidth="1700" pageHeight="1000" math="0" shadow="0"><root>'
                '<mxCell id="0"/><mxCell id="1" parent="0"/>' + body + "</root></mxGraphModel></diagram></mxfile>")


def badge(d, x, y, num, color):
    i = d._id()
    style = (f"ellipse;whiteSpace=wrap;html=1;aspect=fixed;fillColor={color};strokeColor=#FFFFFF;strokeWidth=2;"
             f"fontColor=#FFFFFF;fontStyle=1;fontSize=12;")
    d.cells.append(f'<mxCell id="{i}" value="{num}" style="{style}" vertex="1" parent="1">'
                   f'<mxGeometry x="{x}" y="{y}" width="24" height="24" as="geometry"/></mxCell>')


def build(after: bool) -> str:
    d = D()
    k = lambda before, aft: aft if after else before  # noqa: E731
    title = ("LearningPath AI: after the Well-Architected quick wins" if after
             else "LearningPath AI: before the review")
    d.text(20, 10, 1300, 30, title, size=22, bold=True)
    d.text(20, 42, 1650, 22, "Container view of the AWS CDK stack (infrastructure/learningpath_ai/learningpath_ai_stack.py). "
           + k("Numbered red badges mark the risks listed on the right.",
               "Green badges mark what changed (all verified after deploying to us-east-1)."), size=12, color="#545B64")

    # Outside AWS
    u = d.users(40, 150, "Learner")
    gh = d.box(20, 600, 170, 84, k("<b>GitHub repository</b><br>6,344 tracked files<br>.env + dev token committed<br>no CI",
                                   "<b>GitHub repository</b><br>131 tracked files, .gitignore<br>CI on every pull request<br>+ Dependabot"),
               k(RED, GREEN), k("#FDEDEC", "#EAF5E6"))
    pages = d.box(20, 730, 170, 66, k("<b>GitHub Pages</b><br>publishes the whole repo<br>on every push",
                                      "<b>GitHub Pages</b><br>manual run; built frontend<br>only (mock-API demo)"),
                  k(RED, GREEN), k("#FDEDEC", "#EAF5E6"))
    d.edge(gh, pages, "", color=k(RED, GREEN))

    d.group(220, 80, 1080, 960, "AWS Cloud")
    d.group(240, 110, 1040, 910, "Region us-east-1", kind="region")

    amp = d.icon(300, 150, "amplify", "frontend", "AWS Amplify<br>React + Vite frontend")
    authz = (d.icon(500, 150, "cognito", "security", "Amazon Cognito<br>user pool + managed login") if after
             else d.icon(500, 150, "lambda_function", "compute", "Lambda authorizer<br>(TOKEN)"))
    evb = d.icon(760, 150, "eventbridge", "integration", "Amazon EventBridge<br>midnight rule")
    waf = d.icon(300, 330, "waf", "security", "AWS WAF")
    api = d.icon(500, 330, "api_gateway", "network", "Amazon API Gateway<br>REST API, stage prod")
    lam = d.icon(760, 330, "lambda", "compute", k("AWS Lambda<br>15 functions defined", "AWS Lambda<br>8 functions"))
    ddb = d.icon(1060, 200, "dynamodb", "database", "Amazon DynamoDB<br>single table, PITR")
    bed = d.icon(1060, 460, "bedrock", "ml", "Amazon Bedrock<br>Nova Lite (Converse)")
    cw = d.icon(620, 700, "cloudwatch_2", "management", k("Amazon CloudWatch<br>7 alarms, Lambda logs", "Amazon CloudWatch<br>10 alarms; Lambda, API, WAF logs"))
    sns = d.icon(620, 900, "sns", "integration", k("Amazon SNS<br>0 subscribers", "Amazon SNS<br>1 email subscriber"))

    d.edge(u, amp, "HTTPS", exit=(1, 0.5), entry=(0, 0.5))
    d.edge(u, waf, "API calls with Bearer token", exit=(0.5, 1), entry=(0, 0.5))
    d.edge(waf, api)
    d.edge(api, authz, "", exit=(0.5, 0), entry=(0.5, 1))
    d.edge(api, lam, "proxy integration")
    d.edge(evb, lam, "", exit=(0.5, 1), entry=(0.5, 0))
    d.edge(lam, ddb, "read / write", exit=(1, 0.25), entry=(0, 0.5))
    d.edge(lam, bed, "analyse and plan", exit=(1, 0.75), entry=(0, 0.5))
    d.edge(lam, cw, "logs and metrics", exit=(0.25, 1), entry=(1, 0.5))
    d.edge(cw, sns, "alarm actions", color=k("#545B64", GREEN), exit=(0.5, 1), entry=(0.5, 0))

    if after:
        sqs = d.icon(1060, 700, "sqs", "integration", "Amazon SQS<br>async failure queue")
        d.edge(lam, sqs, "on_failure (3 functions)", color=GREEN, width=2, exit=(0.75, 1), entry=(0, 0.5))
        xr = d.icon(500, 580, "xray", "devtools", "AWS X-Ray")
        d.edge(api, xr, "traces: API + 8 functions", color=GREEN, width=2, exit=(0.5, 1), entry=(0.5, 0))
        d.edge(waf, cw, "WAF logs", color=GREEN, width=2, exit=(0.5, 1), entry=(0, 0.5))
        mail = d.users(1060, 900, "On-call email")
        d.edge(sns, mail, "", color=GREEN, width=2, exit=(1, 0.5), entry=(0, 0.5))
    else:
        d.box(1000, 700, 190, 50, "No failure destination:<br>failed async events are dropped", RED, "#FFFFFF", dashed=True)
        d.box(460, 590, 150, 50, "No tracing anywhere", RED, "#FFFFFF", dashed=True)

    # Badges: (x, y, number, colour) and the matching note
    if not after:
        items = [
            ((548, 142), "Authorizer allows any non-empty Bearer token, and the token text becomes the userId (F01, Critical)."),
            ((166, 722), "Dev token and .env files committed; Pages publishes the whole repository (F02, Critical)."),
            ((808, 322), "7 placeholder functions share names with the 7 real ones (14 CloudFormation warnings). "
                         "The bundler crashed, so real code was never packaged (F06)."),
            ((348, 322), "WAF has one managed rule set, no rate limit and no logs; API allows any CORS origin and has no access logs (F08)."),
            ((1108, 192), "Queries return only the first 1 MB page (F13)."),
            ((1108, 452), "No client timeouts; the planner can run 60 s behind a 29 s API limit (F11)."),
            ((1178, 692), "Async invokes to the analyzer and planner have no failure destination (F10)."),
            ((668, 892), "Alarms publish to a topic with no subscribers (F04)."),
            ((166, 592), "No CI: tests never run; 7 backend tests already failing (F03)."),
        ]
        cols = [RED] * len(items)
    else:
        items = [
            ((548, 142), "Amazon Cognito authorizer + managed login with PKCE; forged tokens now get 401 (F01, verified live)."),
            ((166, 722), ".gitignore; secrets and generated files untracked; Pages publishes only the built frontend (F02)."),
            ((808, 322), "8 uniquely named functions (incl. the quiz), 0 warnings; real code bundled; X-Ray on all 8 (F06, F09)."),
            ((348, 322), "WAF: + KnownBadInputs + per-IP rate rule, WAF logs. API: Amplify-only CORS, access logs (F08)."),
            ((1108, 192), "Queries follow LastEvaluatedKey, so every page is returned (F13)."),
            ((1108, 452), "Explicit timeouts: API path 20 s and 1 attempt; async path 10 s and 2 attempts (F11)."),
            ((1108, 692), "Failed async events kept 14 days (encrypted, TLS-only); max event age 1 h; alarmed (F10)."),
            ((668, 892), "Email subscriber; + API 5XX, p95 latency and failure-queue alarms; 3 of 5 datapoints (F04)."),
            ((166, 592), "CI: pytest, CDK synth + assertions, vitest, audits, secret scan (F03, F07)."),
        ]
        cols = [GREEN] * len(items)
    lines = []
    for n, (((bx, by), note), col) in enumerate(zip(items, cols), 1):
        badge(d, bx, by, n, col)
        lines.append(f"<b><font color='{col}'>{n}</font></b>&nbsp; {note}")
    d.box(1330, 80, 360, 470, "<b>" + k("Risks found by the review", "What changed") + "</b><br><br>" + "<br><br>".join(lines),
          "#879196")

    rows = [("Lambda functions", "15", "8"), ("CloudFormation name warnings", "14", "0"),
            ("Functions traced", "0", "8"), ("WAF rules / logging", "1 / off", "3 / on"),
            ("Alarms / SNS subscribers", "7 / 0", "10 / 1"), ("Async failure destinations", "0", "3"),
            ("Files tracked in git", "6,344", "131"), ("Forged token on the API", "allowed", "401"),
            ("Tests, all suites", "511 pass, 7 fail", "531 pass")]
    html = "<b>" + k("Measured before", "Measured after") + "</b><br><br>" + "<br>".join(
        f"{n}: <b><font color='{k(RED, GREEN)}'>{k(b, a)}</font></b>" for n, b, a in rows)
    rows = rows  # noqa
    d.box(1330, 570, 360, 190, html, "#879196")
    return d.xml(k("Before", "After"))


if __name__ == "__main__":
    for name, after in (("architecture-before", False), ("architecture-after", True)):
        with open(os.path.join(HERE, name + ".drawio"), "w", encoding="utf-8") as f:
            f.write(build(after))
        print("wrote", name + ".drawio")
