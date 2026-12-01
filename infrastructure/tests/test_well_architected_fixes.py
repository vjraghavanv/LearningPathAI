"""
Assertions for the Well-Architected quick-win fixes.

Synthesizes the stack in-process (no Docker, inline placeholder code via
CDK_BUNDLING_STACKS="") so the checks always run against the current
stack code, not a committed template. Each test names the finding it
guards (see docs/well-architected-review/recommendations.md).
"""

from __future__ import annotations

import collections
import os

import aws_cdk as cdk
import pytest
from aws_cdk.assertions import Match, Template

os.environ.setdefault("CDK_BUNDLING_STACKS", "")

from learningpath_ai.learningpath_ai_stack import LearningPathAiStack  # noqa: E402


@pytest.fixture(scope="module")
def template() -> Template:
    app = cdk.App()
    stack = LearningPathAiStack(
        app, "WaTestStack", env=cdk.Environment(account="123456789012", region="us-east-1")
    )
    return Template.from_stack(stack)


def _resources(template: Template, cfn_type: str) -> dict:
    return template.find_resources(cfn_type)


# F06 — no duplicate Lambda definitions (REL08-BP05); the stub authorizer
# function is gone too (F01); 8 domain handlers incl. quiz-generator
def test_eight_uniquely_named_functions(template):
    fns = {k: v for k, v in _resources(template, "AWS::Lambda::Function").items()
           if str(v["Properties"].get("FunctionName", "")).startswith("learningpath-ai-")}
    names = collections.Counter(f["Properties"]["FunctionName"] for f in fns.values())
    assert len(fns) == 8
    assert "learningpath-ai-auth-authorizer" not in names
    assert all(c == 1 for c in names.values()), names


# F09 — active tracing on every function and on the API stage (OPS01-BP04)
def test_tracing_everywhere(template):
    fns = {k: v for k, v in _resources(template, "AWS::Lambda::Function").items()
           if str(v["Properties"].get("FunctionName", "")).startswith("learningpath-ai-")}
    assert all(f["Properties"].get("TracingConfig", {}).get("Mode") == "Active" for f in fns.values())
    template.has_resource_properties("AWS::ApiGateway::Stage", {"TracingEnabled": True})


# F10 — async-invoked functions send failures to an encrypted SQS queue (REL11-BP03)
def test_async_failure_destinations(template):
    configs = _resources(template, "AWS::Lambda::EventInvokeConfig")
    assert len(configs) == 3
    for c in configs.values():
        p = c["Properties"]
        assert "OnFailure" in p["DestinationConfig"]
        assert p["MaximumEventAgeInSeconds"] == 3600
        assert p["MaximumRetryAttempts"] == 2
    template.has_resource_properties("AWS::SQS::Queue", {"SqsManagedSseEnabled": True})


# F04 — alarms reach a person; API and DLQ alarms exist (OPS06-BP03, REL11-BP06)
def test_alerts_have_a_subscriber(template):
    template.has_resource_properties("AWS::SNS::Subscription", {"Protocol": "email"})
    template.has_parameter("AlertEmail", {"Type": "String"})
    names = {a["Properties"]["AlarmName"] for a in _resources(template, "AWS::CloudWatch::Alarm").values()}
    assert {"LearningPathAI-API-5XX", "LearningPathAI-API-Latency-p95", "LearningPathAI-AsyncFailures"} <= names


# F08 — WAF rate rule + known-bad-inputs, WAF and API access logging, CORS not '*'
def test_edge_protection_and_logging(template):
    acl = next(iter(_resources(template, "AWS::WAFv2::WebACL").values()))
    rules = {r["Name"] for r in acl["Properties"]["Rules"]}
    assert {"AWSManagedRulesCommonRuleSet", "AWSManagedRulesKnownBadInputsRuleSet", "PerIpRateLimit"} == rules
    assert len(_resources(template, "AWS::WAFv2::LoggingConfiguration")) == 1
    template.has_resource_properties(
        "AWS::ApiGateway::Stage", {"AccessLogSetting": Match.object_like({"DestinationArn": Match.any_value()})}
    )
    for fn in _resources(template, "AWS::Lambda::Function").values():
        env = fn["Properties"].get("Environment", {}).get("Variables", {})
        if "DYNAMODB_TABLE_NAME" in env:
            assert env.get("ALLOWED_ORIGIN") not in (None, "*")


# F01 — every method uses the Cognito authorizer; no CUSTOM/NONE auth left
def test_all_methods_use_cognito(template):
    template.has_resource_properties("AWS::ApiGateway::Authorizer", {"Type": "COGNITO_USER_POOLS"})
    for m in _resources(template, "AWS::ApiGateway::Method").values():
        p = m["Properties"]
        if p["HttpMethod"] == "OPTIONS":
            continue  # CORS preflight is unauthenticated by design
        assert p["AuthorizationType"] == "COGNITO_USER_POOLS", p
    client = next(iter(_resources(template, "AWS::Cognito::UserPoolClient").values()))["Properties"]
    assert client["GenerateSecret"] is False
    assert client["AllowedOAuthFlows"] == ["code"]


# Bedrock access is Amazon Nova Lite only
def test_bedrock_limited_to_nova_lite(template):
    for pol in _resources(template, "AWS::IAM::Policy").values():
        for st in pol["Properties"]["PolicyDocument"]["Statement"]:
            actions = st["Action"] if isinstance(st["Action"], list) else [st["Action"]]
            if any(a.startswith("bedrock:") for a in actions):
                assert st["Resource"] == "arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-lite-v1:0"


# Deploy-order fix: the WAF association must depend on the API stage
def test_waf_association_targets_the_stage_resource(template):
    assoc = next(iter(_resources(template, "AWS::WAFv2::WebACLAssociation").values()))
    arn = str(assoc["Properties"]["ResourceArn"])
    stages = _resources(template, "AWS::ApiGateway::Stage")
    assert any(sid in arn for sid in stages) or any(sid in assoc.get("DependsOn", []) for sid in stages), arn


# Every route the frontend calls exists (they only worked against the mock API)
def test_frontend_routes_exist(template):
    resources = {k: v["Properties"].get("PathPart") for k, v in _resources(template, "AWS::ApiGateway::Resource").items()}
    seen = set()
    for m in _resources(template, "AWS::ApiGateway::Method").values():
        p = m["Properties"]
        rid = p["ResourceId"].get("Ref") if isinstance(p["ResourceId"], dict) else None
        if rid in resources:
            seen.add((p["HttpMethod"], resources[rid]))
    for need in [("GET", "learning-plan"), ("POST", "learning-plan"), ("GET", "career-goal"),
                 ("GET", "quiz"), ("POST", "quiz")]:
        assert need in seen, need
