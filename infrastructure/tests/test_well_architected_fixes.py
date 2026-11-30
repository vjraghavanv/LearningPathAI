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


# F06 — no duplicate Lambda definitions (REL08-BP05)
def test_eight_uniquely_named_functions(template):
    fns = _resources(template, "AWS::Lambda::Function")
    names = collections.Counter(f["Properties"]["FunctionName"] for f in fns.values())
    assert len(fns) == 8
    assert all(c == 1 for c in names.values()), names


# F09 — active tracing on every function and on the API stage (OPS01-BP04)
def test_tracing_everywhere(template):
    fns = _resources(template, "AWS::Lambda::Function")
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
