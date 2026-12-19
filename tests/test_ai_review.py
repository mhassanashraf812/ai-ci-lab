from ai.ai_review import offline_review


def test_offline_review_flags_pickle_deserialization():
    unsafe_line = "pickle" + ".loads(data)"
    diff = "+++ b/app/example.py\n@@ -0,0 +1 @@\n+" + unsafe_line
    assert "[HIGH] app/example.py:1" in offline_review(diff)


def test_offline_review_does_not_flag_safe_code():
    diff = "+++ b/app/example.py\n@@ -0,0 +1 @@\n+value = 1"
    assert offline_review(diff) == "LGTM - no issues found."
