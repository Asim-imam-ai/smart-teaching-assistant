from app.agents.routing import assessment_after_verify

def test_bounded_retry_routing():
    assert assessment_after_verify({"status":"invalid", "retries":0}) == "repair"
    assert assessment_after_verify({"status":"invalid", "retries":2}) == "failed"
    assert assessment_after_verify({"status":"valid", "retries":2}) == "finalize"
